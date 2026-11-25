import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

try:
    import numpy
except ImportError:  # the embeddings extra is optional
    numpy = None

from legal_ai.retrieval.embeddings import DenseIndex, RouterEmbedder


class FakeRouter:
    """Stand-in for RouterEmbeddings: counts calls and returns (len, 1) vectors, unit-normalized."""

    def __init__(self):
        self.calls, self.seen = 0, []

    def embed(self, texts):
        self.calls += 1
        self.seen.append(list(texts))
        out = []
        for text in texts:
            norm = (len(text) ** 2 + 1) ** 0.5
            out.append([len(text) / norm, 1 / norm])
        return out


@unittest.skipIf(numpy is None, "numpy (embeddings extra) not installed")
class RouterEmbedderTests(unittest.TestCase):
    def test_texts_are_cut_cached_and_never_sent_twice(self):
        with tempfile.TemporaryDirectory() as temp:
            cache = Path(temp) / "v.sqlite"
            router = FakeRouter()
            embedder = RouterEmbedder(router, "gemini/x", 768, cache=cache, max_chars=4)
            index = DenseIndex(embedder, ["abcdefgh", "ab"])
            self.assertEqual(router.seen, [["abcd", "ab"]], "long texts are cut to max_chars before the call")
            index.rank("q")
            again = RouterEmbedder(FakeRouter(), "gemini/x", 768, cache=cache, max_chars=4)
            DenseIndex(again, ["abcdefgh", "ab"]).rank("q")
            self.assertEqual(again.provider.calls, 0, "records and the query come from the cache")
            other = RouterEmbedder(FakeRouter(), "gemini/x", 1536, cache=cache, max_chars=4)
            DenseIndex(other, ["ab"])
            self.assertEqual(other.provider.calls, 1, "another dimension never reuses vectors")

    def test_manifest_names_the_api_model_and_settings(self):
        embedder = RouterEmbedder(FakeRouter(), "gemini/x", 768, max_chars=6000)
        described = embedder.describe()
        self.assertEqual((described["model"], described["provider"], described["dimensions"], described["max_chars"]),
                         ("gemini/x", "9router", 768, 6000))


if __name__ == "__main__":
    unittest.main()
