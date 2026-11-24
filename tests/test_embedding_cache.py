"""The local embedder's vector cache: only texts not seen before are encoded. Stand-in encoder, needs numpy."""

from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

try:
    import numpy
except ImportError:  # The embeddings extra is optional.
    numpy = None

from legal_ai.retrieval.embeddings import LocalEmbedder


@unittest.skipIf(numpy is None, "numpy (embeddings extra) not installed")
class EmbeddingCacheTests(unittest.TestCase):
    def embedder(self, cache, key="k"):
        # Skip loading a real model: set what __init__ would set, with a counting stand-in encoder.
        embedder = LocalEmbedder.__new__(LocalEmbedder)
        embedder.cache, embedder.cache_key, embedder.seen = Path(cache), key, []
        embedder._encode = lambda texts: (embedder.seen.append(list(texts)) or numpy.asarray([[float(len(t)), 1.0] for t in texts], dtype="float32"))
        import sqlite3
        from contextlib import closing
        with closing(sqlite3.connect(cache)) as db, db:
            db.execute("CREATE TABLE IF NOT EXISTS vectors (model_key TEXT NOT NULL, text_sha TEXT NOT NULL, vector BLOB NOT NULL, PRIMARY KEY (model_key, text_sha))")
        return embedder

    def test_only_new_texts_are_encoded_and_order_is_kept(self):
        with tempfile.TemporaryDirectory() as temp:
            cache = Path(temp) / "vectors.sqlite"
            first = self.embedder(cache)
            self.assertEqual(first.encode(["ab", "abcd"]).tolist(), [[2.0, 1.0], [4.0, 1.0]])
            second = self.embedder(cache)
            vectors = second.encode(["abcd", "x", "ab", "x"])
            self.assertEqual(vectors[:, 0].tolist(), [4.0, 1.0, 2.0, 1.0])
            self.assertEqual(second.seen, [["x"]], "cached texts are not encoded again, a repeated new text once")
            other_model = self.embedder(cache, key="other")
            other_model.encode(["ab"])
            self.assertEqual(other_model.seen, [["ab"]], "vectors of another model, revision or length are never reused")

    def test_query_prompt_goes_only_on_the_query_and_never_shares_its_cached_vector(self):
        from legal_ai.retrieval.embeddings import DenseIndex
        with tempfile.TemporaryDirectory() as temp:
            cache = Path(temp) / "vectors.sqlite"
            plain = self.embedder(cache)
            plain.query_prompt = None
            DenseIndex(plain, ["aa", "bbbb"]).rank("q")
            self.assertEqual(plain.seen, [["aa", "bbbb"], ["q"]])
            prompted = self.embedder(cache)
            prompted.query_prompt = "Instruct: t\nQuery:"
            index = DenseIndex(prompted, ["aa", "bbbb"])
            index.rank("q")
            self.assertEqual(prompted.seen, [["Instruct: t\nQuery:q"]], "records come from the cache; the prompted query is a new text")
            self.assertEqual(prompted.query_text("x"), "Instruct: t\nQuery:x")

    def test_long_encode_is_stored_per_chunk_and_reports_progress(self):
        import contextlib
        import io
        from legal_ai.retrieval import embeddings
        with tempfile.TemporaryDirectory() as temp:
            cache = Path(temp) / "vectors.sqlite"
            first = self.embedder(cache)
            texts = ["t" * n for n in range(1, 8)]
            old, embeddings.ENCODE_CHUNK = embeddings.ENCODE_CHUNK, 3
            stderr = io.StringIO()
            try:
                calls = {"n": 0}
                encode = first._encode

                def failing(batch):  # The third chunk fails: the first two must already be stored.
                    calls["n"] += 1
                    if calls["n"] == 3:
                        raise RuntimeError("interrupted")
                    return encode(batch)

                first._encode = failing
                with contextlib.redirect_stderr(stderr), self.assertRaises(RuntimeError):
                    first.encode(texts)
                self.assertEqual(stderr.getvalue().split(), ["PROGRESS", "3/7", "encode", "PROGRESS", "6/7", "encode"])
                again = self.embedder(cache)
                with contextlib.redirect_stderr(io.StringIO()):
                    vectors = again.encode(texts)
                self.assertEqual(again.seen, [["t" * 7]], "only the chunk lost to the interruption is encoded again")
                self.assertEqual(vectors[:, 0].tolist(), [float(n) for n in range(1, 8)])
            finally:
                embeddings.ENCODE_CHUNK = old


if __name__ == "__main__":
    unittest.main()
