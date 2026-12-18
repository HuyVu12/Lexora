#!/usr/bin/env python3
"""Defense demo videos v2: the original narrated videos plus title and end cards, burned-in subtitles, background
music that ducks under the narration, and light sound effects at scene changes. The originals are never modified.

Inputs: docs/defense/video/<name>.mp4 and .srt, docs/defense/video/v2/music/clean-soul.ogg ("Clean Soul" by Kevin
MacLeod, CC BY 3.0, credited on the end card), slide fonts and logo. Outputs: docs/defense/video/v2/<name>.mp4.
Needs ffmpeg (winget Gyan.FFmpeg) and Chrome or Edge for the cards. Offline.

    python scripts/build_demo_videos_v2.py [name ...]
"""

import glob
import html
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VID = ROOT / "docs/defense/video"
OUT = VID / "v2"
WORK = OUT / "work"
SLIDES = ROOT / "docs/defense/slides/assets"
MUSIC = OUT / "music/clean-soul.ogg"
BIN = next(iter(glob.glob(str(Path.home() / "AppData/Local/Microsoft/WinGet/Packages/Gyan.FFmpeg*/ffmpeg-*/bin"))), None)
FFMPEG, FFPROBE = (str(Path(BIN) / x) if BIN else x for x in ("ffmpeg.exe", "ffprobe.exe"))
CHROME = next(p for p in ("C:/Program Files/Google/Chrome/Application/chrome.exe",
                          "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe") if Path(p).exists())
FPS = 25
CREDIT = "Music: “Clean Soul” by Kevin MacLeod (incompetech.com), CC BY 3.0"

TEXT = {
    "en": {"kicker": "VKU · Graduation thesis · December 2026", "tag": "Legal answers you can check",
           "sub": "A RAG system for Vietnamese labor law on a structured, verifiable knowledge base",
           "demo_kicker": "Lexora · Demo", "demo_title": "Import → Review → Publish → Ask",
           "demo_sub": "Recorded on the real app with a fresh demo store",
           "team": "Nguyen Thanh Kha · Nguyen Tran Huy Vu", "sup": "Supervisor: Dr. Ho Phan Hieu",
           "end_tag": "Every claim points to the exact source sentence."},
    "vi": {"kicker": "VKU · Đồ án tốt nghiệp · Tháng 12/2026", "tag": "Câu trả lời pháp lý kiểm chứng được",
           "sub": "Hệ thống hỏi đáp luật lao động Việt Nam dựa trên RAG và cơ sở tri thức có cấu trúc, kiểm chứng được",
           "demo_kicker": "Lexora · Demo", "demo_title": "Nhập → Duyệt → Công bố → Hỏi",
           "demo_sub": "Quay trên ứng dụng thật với một kho demo mới",
           "team": "Nguyễn Thanh Kha · Nguyễn Trần Huy Vũ", "sup": "GVHD: TS. Hồ Phan Hiếu",
           "end_tag": "Mọi khẳng định đều dẫn tới đúng câu trong văn bản gốc."},
}
VIDEOS = {"lexora-demo-en": ("en", "full"), "lexora-demo-vi": ("vi", "full"),
          "lexora-demo-only-en": ("en", "demo"), "lexora-demo-only-vi": ("vi", "demo")}
TITLE_S = {"full": 4.5, "demo": 3.0}
END_S = {"full": 6.0, "demo": 4.5}


def run(args, **kw):
    return subprocess.run(args, check=True, capture_output=True, text=True, encoding="utf-8", errors="replace", **kw)


def duration(path):
    return float(json.loads(run([FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "json", str(path)]).stdout)["format"]["duration"])


CSS = f"""
@font-face {{ font-family: Sans; font-weight: 400; src: url('{(SLIDES / 'fonts/be-vietnam-pro-vietnamese-400-normal.woff2').as_uri()}'); unicode-range: U+0102-0103, U+0110-0111, U+0128-0129, U+0168-0169, U+01A0-01A1, U+01AF-01B0, U+0300-0301, U+0303-0304, U+0308-0309, U+0323, U+0329, U+1EA0-1EF9; }}
@font-face {{ font-family: Sans; font-weight: 400; src: url('{(SLIDES / 'fonts/be-vietnam-pro-latin-400-normal.woff2').as_uri()}'); }}
@font-face {{ font-family: Sans; font-weight: 600; src: url('{(SLIDES / 'fonts/be-vietnam-pro-vietnamese-600-normal.woff2').as_uri()}'); unicode-range: U+0102-0103, U+0110-0111, U+0128-0129, U+0168-0169, U+01A0-01A1, U+01AF-01B0, U+0300-0301, U+0303-0304, U+0308-0309, U+0323, U+0329, U+1EA0-1EF9; }}
@font-face {{ font-family: Sans; font-weight: 600; src: url('{(SLIDES / 'fonts/be-vietnam-pro-latin-600-normal.woff2').as_uri()}'); }}
@font-face {{ font-family: Serif; font-weight: 200 900; src: url('{(SLIDES / 'fonts/source-serif-4-vietnamese-wght-normal.woff2').as_uri()}'); unicode-range: U+0102-0103, U+0110-0111, U+0128-0129, U+0168-0169, U+01A0-01A1, U+01AF-01B0, U+0300-0301, U+0303-0304, U+0308-0309, U+0323, U+0329, U+1EA0-1EF9; }}
@font-face {{ font-family: Serif; font-weight: 200 900; src: url('{(SLIDES / 'fonts/source-serif-4-latin-wght-normal.woff2').as_uri()}'); }}
html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #f7f7f5; color: #222426; font-family: Sans, sans-serif; }}
.wrap {{ position: absolute; inset: 0; padding: 0 160px; display: flex; flex-direction: column; justify-content: center; }}
.kicker {{ font-weight: 600; font-size: 30px; letter-spacing: .12em; text-transform: uppercase; color: #595e63; }}
h1 {{ font-family: Serif; font-weight: 650; font-size: 190px; line-height: 1; margin: 28px 0 18px; letter-spacing: -.01em; }}
h1.small {{ font-size: 110px; }}
.tag {{ font-family: Serif; font-size: 64px; color: #2f5fc4; margin: 0 0 30px; }}
.sub {{ font-size: 34px; color: #3f4347; max-width: 1400px; line-height: 1.45; }}
.foot {{ position: absolute; left: 160px; right: 160px; bottom: 92px; display: flex; align-items: center; gap: 28px; font-size: 28px; color: #3f4347; }}
.foot img {{ height: 84px; }}
.foot .credit {{ margin-left: auto; font-size: 22px; color: #595e63; text-align: right; }}
.bar {{ position: absolute; left: 0; right: 0; bottom: 0; height: 10px; background: linear-gradient(90deg, #ffe36e, #b4ecbe, #cfe0ff, #ffc6da, #ffd8a3); }}
.url {{ font-size: 40px; font-weight: 600; color: #1f7342; margin-top: 8px; }}
"""


def card_html(lang, kind, which):
    t = {k: html.escape(v) for k, v in TEXT[lang].items()}
    logo = (SLIDES / "img/vku-logo.png").as_uri()
    if which == "title" and kind == "full":
        body = f'<div class="kicker">{t["kicker"]}</div><h1>Lexora</h1><div class="tag">{t["tag"]}</div><div class="sub">{t["sub"]}</div>'
        foot = f'<img src="{logo}"><div>{t["team"]}<br>{t["sup"]}</div>'
    elif which == "title":
        body = f'<div class="kicker">{t["demo_kicker"]}</div><h1 class="small">{t["demo_title"]}</h1><div class="sub">{t["demo_sub"]}</div>'
        foot = f'<img src="{logo}"><div>{t["team"]}</div>'
    else:
        body = f'<div class="kicker">{t["kicker"]}</div><h1>Lexora</h1><div class="tag">{t["end_tag"]}</div><div class="url">vlexora.duckdns.org</div>'
        foot = f'<img src="{logo}"><div>{t["team"]}<br>{t["sup"]}</div><div class="credit">{html.escape(CREDIT)}</div>'
    return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="wrap">{body}</div><div class="foot">{foot}</div><div class="bar"></div></body></html>'


def render_card(lang, kind, which):
    page, png = WORK / f"card-{lang}-{kind}-{which}.html", WORK / f"card-{lang}-{kind}-{which}.png"
    page.write_text(card_html(lang, kind, which), encoding="utf-8")
    run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--window-size=1920,1080", "--virtual-time-budget=3000",
         f"--user-data-dir={WORK / 'chrome'}", f"--screenshot={png}", page.as_uri()])
    assert png.exists(), png
    return png


def scenes(path):
    """Scene-change times with scores, from ffmpeg's scene detector on a downscaled copy."""
    err = run([FFMPEG, "-hide_banner", "-i", str(path), "-an", "-vf", "scale=320:-1,select='gt(scene,0.08)',metadata=print:key=lavfi.scene_score",
               "-f", "null", "-"]).stderr
    times = [float(x) for x in re.findall(r"pts_time:([0-9.]+)", err)]
    scores = [float(x) for x in re.findall(r"scene_score=([0-9.]+)", err)]
    return list(zip(times, scores))


def events(path, length):
    """Whoosh at clear cuts (score >= 0.11), click at small UI changes; at most one event per second."""
    out, last = [], -9.0
    for t, s in scenes(path):
        if t < 0.8 or t > length - 0.5 or t - last < 1.0:
            continue
        out.append((t, "whoosh" if s >= 0.11 else "click"))
        last = t
    return out


def make_sfx():
    whoosh, click = WORK / "whoosh.wav", WORK / "click.wav"
    run([FFMPEG, "-y", "-v", "error", "-f", "lavfi", "-i", "anoisesrc=color=pink:duration=0.8:amplitude=0.9:seed=7",
         "-af", "highpass=f=300,lowpass=f=5000,afade=t=in:d=0.45:curve=qsin,afade=t=out:st=0.45:d=0.35:curve=qsin,volume=0.35,aformat=channel_layouts=stereo:sample_rates=48000",
         str(whoosh)])
    run([FFMPEG, "-y", "-v", "error", "-f", "lavfi", "-i", "aevalsrc=0.5*sin(2*PI*1800*t)*exp(-t*120)+0.25*sin(2*PI*3600*t)*exp(-t*200):d=0.07:s=48000",
         "-af", "aformat=channel_layouts=stereo,volume=0.6", str(click)])
    return {"whoosh": whoosh, "click": click}


def srt_cues(path):
    cues = []
    for block in re.split(r"\n\s*\n", path.read_text(encoding="utf-8-sig").strip()):
        lines = block.strip().splitlines()
        m = re.match(r"(\d+):(\d+):(\d+),(\d+) --> (\d+):(\d+):(\d+),(\d+)", lines[1])
        a = [int(x) for x in m.groups()]
        start, end = a[0] * 3600 + a[1] * 60 + a[2] + a[3] / 1000, a[4] * 3600 + a[5] * 60 + a[6] + a[7] / 1000
        cues.append((start, end, " ".join(lines[2:])))
    return cues


def chunks(text, limit=125):
    """Split a cue into pieces of at most about two subtitle lines, at sentence, then clause, then word boundaries."""
    out = []
    for sentence in re.split(r"(?<=[.!?:])\s+", text):
        while len(sentence) > limit:  # cut near an even share of the length, preferring a comma within 18 characters
            goal = len(sentence) // -(-len(sentence) // limit)
            commas = [i + 1 for i in range(len(sentence)) if sentence[i] in ",;" and abs(i - goal) <= 18 and i < limit]
            spaces = [i for i in range(len(sentence)) if sentence[i] == " " and i < limit]
            cut = min(commas, key=lambda i: abs(i - goal)) if commas else min(spaces, key=lambda i: abs(i - goal))
            out.append(sentence[:cut].strip()); sentence = sentence[cut:].strip()
        if sentence:
            out.append(sentence)
    merged = []
    for piece in out:  # rejoin short neighbours so no subtitle flashes by
        if merged and len(merged[-1]) + len(piece) + 1 <= limit:
            merged[-1] += " " + piece
        else:
            merged.append(piece)
    return merged


def stamp(s):
    return f"{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}"


def write_ass(cues, offset, path):
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Segoe UI Semibold,44,&H00FFFFFF,&H00FFFFFF,&H261E1E1E,&H261E1E1E,0,0,0,0,100,100,0,0,3,14,0,2,200,200,56,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    rows = []
    for start, end, text in cues:
        parts = chunks(text)
        total = sum(len(p) for p in parts)
        t = start
        for p in parts:
            d = (end - start) * len(p) / total
            rows.append(f"Dialogue: 0,{stamp(t + offset)},{stamp(t + d + offset - 0.04)},Sub,,0,0,0,,{p}")
            t += d
    path.write_text(head + "\n".join(rows) + "\n", encoding="utf-8")
    return path


def build(name):
    lang, kind = VIDEOS[name]
    src, srt = VID / f"{name}.mp4", VID / f"{name}.srt"
    length, ts, te = duration(src), TITLE_S[kind], END_S[kind]
    total = ts + length + te
    title, end = render_card(lang, kind, "title"), render_card(lang, kind, "end")
    ass = write_ass(srt_cues(srt), 0.0, WORK / f"{name}.ass")
    sfx = make_sfx()
    ev = [(ts - 0.35, "whoosh"), (ts + length - 0.35, "whoosh")] + [(ts + t, k) for t, k in events(src, length)]
    inputs = ["-loop", "1", "-t", f"{ts}", "-i", str(title), "-i", str(src), "-loop", "1", "-t", f"{te}", "-i", str(end),
              "-stream_loop", "-1", "-i", str(MUSIC), "-i", str(sfx["whoosh"]), "-i", str(sfx["click"])]
    card = "scale=3840:-1,zoompan=z='1+0.025*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps={fps},fade=t=in:st=0:d=0.6,fade=t=out:st={fo}:d=0.5,format=yuv420p,setsar=1"
    sub_path = str(ass).replace("\\", "/").replace(":", "\\:")
    fl = [f"[0:v]{card.format(n=int(ts * FPS), fps=FPS, fo=ts - 0.5)}[t]",
          f"[1:v]fps={FPS},ass='{sub_path}':fontsdir='C\\:/Windows/Fonts',format=yuv420p,setsar=1[m]",
          f"[2:v]{card.format(n=int(te * FPS), fps=FPS, fo=te - 0.8)}[e]",
          "[t][m][e]concat=n=3:v=1:a=0[v]",
          f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay={int(ts * 1000)}:all=1,apad=whole_dur={total:.3f},asplit=2[nar][key]",
          f"[3:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{total:.3f},asetpts=N/SR/TB,loudnorm=I=-22:LRA=6:TP=-4,aresample=48000,afade=t=in:d=1.5,afade=t=out:st={total - 3.5:.3f}:d=3.5[mus]",
          "[mus][key]sidechaincompress=threshold=0.02:ratio=3:attack=60:release=900:makeup=1[duck]"]
    labels = []
    counts = {"whoosh": sum(k == "whoosh" for _, k in ev), "click": sum(k == "click" for _, k in ev)}
    if counts["whoosh"]:
        fl.append(f"[4:a]asplit={counts['whoosh']}" + "".join(f"[w{i}]" for i in range(counts["whoosh"])) if counts["whoosh"] > 1 else "[4:a]anull[w0]")
    if counts["click"]:
        fl.append(f"[5:a]asplit={counts['click']}" + "".join(f"[c{i}]" for i in range(counts["click"])) if counts["click"] > 1 else "[5:a]anull[c0]")
    seen = {"whoosh": 0, "click": 0}
    for t, k in ev:
        i = seen[k]; seen[k] += 1
        lab = f"{k[0]}{i}d"
        fl.append(f"[{k[0]}{i}]adelay={int(max(t, 0) * 1000)}:all=1[{lab}]")
        labels.append(f"[{lab}]")
    fl.append(f"[nar][duck]{''.join(labels)}amix=inputs={2 + len(labels)}:normalize=0:duration=first,alimiter=limit=0.89:level=false[a]")
    out = OUT / f"{name}.mp4"
    (WORK / f"{name}.filter.txt").write_text(";\n".join(fl), encoding="utf-8")
    run([FFMPEG, "-y", "-v", "error", *inputs, "-/filter_complex", str(WORK / f"{name}.filter.txt"), "-map", "[v]", "-map", "[a]",
         "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
         "-t", f"{total:.3f}", "-movflags", "+faststart", str(out)])
    got = duration(out)
    assert abs(got - total) < 0.3, (name, got, total)  # self-check: cards + original, nothing dropped
    print(f"{name}: {got:.1f}s ({ts}s title + {length:.1f}s + {te}s end), {counts['whoosh']} whoosh, {counts['click']} click -> {out}")


if __name__ == "__main__":
    WORK.mkdir(parents=True, exist_ok=True)
    assert MUSIC.exists(), MUSIC
    for n in sys.argv[1:] or VIDEOS:
        build(n)
