#!/usr/bin/env python3
"""python3 build/test_make.py : the quality gate against small synthetic clips."""
import importlib.util
import subprocess
import tempfile
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location("build_make", Path(__file__).with_name("make.py"))
B = importlib.util.module_from_spec(spec)   # "make" alone is music/make.py
spec.loader.exec_module(B)

SR = B.SR


def timeline_of(duration):
    n = int(duration // 3)
    shots = [{"id": f"s{i:02}", "start": i * 3.0, "end": duration if i == n - 1 else i * 3.0 + 3} for i in range(n)]
    words = [{"w": "word", "start": round(s["start"] + 0.1 + k * 0.5, 3), "end": round(s["start"] + 0.45 + k * 0.5, 3),
              "shot": s["id"]} for s in shots for k in range(5)]
    return {"duration": duration, "shots": shots, "words": words}


def stems_of(tl):
    n = int(round(tl["duration"] * SR))
    t = np.arange(n) / SR
    # low-passed: AAC drops the top of white noise, which real speech does not have
    voice = B.uniform_filter1d(np.random.default_rng(1).standard_normal(n), 8) * 0.3 * B.word_mask(tl["words"], n)
    music = 0.1 * np.sin(2 * np.pi * 220 * t)
    pop = 0.3 * np.sin(2 * np.pi * 500 * t[:SR // 5])
    shots = [{"id": s["id"], "sfx": "riser" if i % 2 else "pop"} for i, s in enumerate(tl["shots"])]
    two = lambda x: np.stack([x, x], 1)
    return B.mix(two(voice), two(music), shots, tl, {"pop": two(pop), "riser": two(pop)})


def clip(path, tl, audio, size="1080x1920", captions=True, black=None, freeze=None):
    """One scrolling test pattern per shot, each in another colour, with a box as the caption."""
    w, h = map(int, size.split("x"))
    wav = path.with_suffix(".wav")
    B.write_wav(wav, audio)
    parts = []
    for i, s in enumerate(tl["shots"]):
        frames = round(s["end"] * 30) - round(s["start"] * 30)
        parts.append(f"testsrc2=s=270x480:r=30,hue=h={i * 85 % 360},scroll=horizontal=0.004,"
                     f"trim=end_frame={frames},setpts=PTS-STARTPTS[v{i}]")
    chain = ";".join(parts) + ";" + "".join(f"[v{i}]" for i in range(len(parts))) + f"concat=n={len(parts)}"
    chain += f",scale={w}:{h}:flags=neighbor"
    if freeze:
        a, b = (int(x * 30) for x in freeze)
        chain += f",loop=loop={b - a}:size=1:start={a},trim=end_frame={round(tl['duration'] * 30)},setpts=N/30/TB"
    if black:
        chain += f",drawbox=c=black:t=fill:enable='between(t,{black[0]},{black[1]})'"
    if captions:
        chain += (f",drawbox=x=iw*0.3:y=ih*0.64:w=iw*0.4:h=ih*0.08:c=0x1a0c26:t=fill"
                  f",drawbox=x=iw*0.32:y=ih*0.655:w=iw*0.36:h=ih*0.05:c=white:t=fill")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-filter_complex", chain + "[out]", "-i", str(wav),
                    "-map", "[out]", "-map", "0:a", "-c:v", "libx264", "-preset", "ultrafast", "-profile:v", "high",
                    "-x264-params", "8x8dct=1", "-crf", "28", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                    "-ar", str(SR), "-ac", "2", str(path)], check=True)
    return path


def failed(path, tl, stems):
    return {c["name"] for c in B.quality(path, tl, stems) if not c["pass"]}


def main():
    tl = timeline_of(63.0)
    stems = stems_of(tl)
    good = sum(stems)
    assert B.seed_for("2026-12-29-a") == B.seed_for("2026-12-29-a") != B.seed_for("2026-12-29-b")
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)

        def case(name, expect, timeline=tl, stems=stems, audio=good, **kw):
            got = failed(clip(tmp / f"{name}.mp4", timeline, audio, **kw), timeline, stems)
            assert (expect <= got) if expect else not got, f"{name}: expected {expect or 'a pass'}, failed {got}"
            print(f"ok  {name}: {sorted(got) or 'passes'}", flush=True)

        case("good", set())
        short = timeline_of(30.0)
        short_stems = stems_of(short)
        case("too_short", {"length_s"}, short, short_stems, sum(short_stems))
        case("black_section", {"longest_blank_or_black_s"}, black=(20, 23))
        case("frozen_picture", {"longest_frozen_s"}, freeze=(10, 16))
        case("silent_audio", {"loudness_lufs", "longest_silence_s"}, audio=good * 0)
        case("wrong_size", {"resolution"}, size="720x1280")
        loud = (stems[0], stems[0][::-1] * 3, stems[2])
        case("music_over_voice", {"voice_over_music_db"}, stems=loud)
        case("missing_captions", {"caption_words_found"}, captions=False)
    print("all tests passed")


if __name__ == "__main__":
    main()
