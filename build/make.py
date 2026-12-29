#!/usr/bin/env python3
"""python3 build/make.py story.json [--history FILE] [--skip-variety] -> out/<id>/final.mp4 + report.json

final.mp4 exists only if every quality check passed.
"""
import argparse
import fcntl
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.ndimage import binary_dilation, minimum_filter1d, uniform_filter1d
from scipy.signal import resample_poly

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "music"))
from make import SR, lufs, true_peak  # noqa: E402  (music/make.py, not this file)

W, H, FPS = 1080, 1920, 30
MIN_LEN, MAX_LEN, SYNC = 62.0, 100.0, 0.1
MAX_BYTES, COPY_LIMIT = 95_000_000, 90_000_000
TARGET_LUFS, CEILING_DB = -14.0, -2.0          # PCM ceiling leaves room for AAC overshoot
MUSIC_UNDER_DB, MUSIC_GAP_LIFT_DB = 16.0, 6.0  # below the voice while it speaks; lift elsewhere
SFX_UNDER_DB, SFX_DUCK_DB = 6.0, 6.0           # loudest 100 ms below the voice; extra cut under words
CHILD_TIMEOUT = 2 * 3600

# Quality thresholds. Measured values they sit between are in the comments.
LUFS_RANGE = (-15.0, -13.0)
MAX_TRUE_PEAK = -1.0
SILENCE_DB, MAX_SILENCE = -45, 1.5
MIN_VOICE_OVER_MUSIC = 10.0       # worst shot; mix aims at 16
MIN_VOICE_OVER_BED = 8.0          # worst shot, music + effects
SMALL_W, SMALL_H = 135, 240       # picture analysis size
CAPTION_BAND = (0.60, 0.76)       # engine draws captions centred on 0.68 H
MIN_DETAIL = 1.2                  # mean neighbour difference. Engine night/fog/vignette stills of empty sets: >= 1.9;
                                  # flat colour under the engine's vignette, simulated: <= 0.3 (white, dark vignette 1.4)
MIN_LUMA = 20.0                   # mean 0-255; darkest of those stills 42, black 0
MAX_BLANK_RUN = 0.3               # seconds; the engine's "flash" starts solid white
FROZEN_DIFF, MAX_FROZEN = 1.0, 4.0
SHOT_DIFF, MIN_CHANGED_SHOTS = 3.0, 0.8
CAPTION_SAMPLES, MIN_CAPTION_PIXELS = 8, 1500


class Fail(Exception):
    pass


# ---------- child processes ----------
def descendants(pid):
    parents = {}
    for d in Path("/proc").iterdir():
        if d.name.isdigit():
            try:
                parents[int(d.name)] = int((d / "stat").read_text().rsplit(")", 1)[1].split()[1])
            except (OSError, ValueError, IndexError):
                pass
    found, todo = [], [pid]
    while todo:
        p = todo.pop()
        kids = [c for c, parent in parents.items() if parent == p]
        found += kids
        todo += kids
    return found


def send(pids, sig):
    for p in pids:
        try:
            os.kill(p, sig)
        except OSError:
            pass


def run(cmd, what, capture=False):
    """Run a child; on any exit from here (error, Ctrl-C, SIGTERM) it and its children are gone."""
    proc = subprocess.Popen([str(c) for c in cmd], cwd=ROOT, start_new_session=True, text=True,
                            stdin=subprocess.DEVNULL,
                            stdout=subprocess.PIPE if capture else None,
                            stderr=subprocess.PIPE if capture else None)
    try:
        out, err = proc.communicate(timeout=CHILD_TIMEOUT)
    except subprocess.TimeoutExpired:
        raise Fail(f"{what} took over {CHILD_TIMEOUT // 60} minutes")
    finally:
        if proc.poll() is None:
            family = [proc.pid] + descendants(proc.pid)
            send(family, signal.SIGTERM)   # lets the renderer close Chrome
            try:
                proc.wait(10)
            except subprocess.TimeoutExpired:
                pass
            send(family, signal.SIGKILL)
            proc.wait()
    if proc.returncode:
        detail = ((err or "") + (out or "")).strip().splitlines()
        raise Fail(f"{what} failed (exit {proc.returncode})" + (": " + " | ".join(detail[-4:]) if detail else ""))
    return (out or "") + (err or "")


def say(text):
    print(f"[{time.strftime('%H:%M:%S')}] {text}", flush=True)


# ---------- resume ----------
def digest(*parts):
    h = hashlib.sha256()
    for p in parts:
        data = p.read_bytes() if isinstance(p, Path) else str(p).encode()
        h.update(len(data).to_bytes(8, "big") + data)
    return h.hexdigest()


def step(outdir, name, outputs, key, fn, times):
    keyfile = outdir / f".{name}.key"
    if keyfile.is_file() and keyfile.read_text() == key and all((outdir / o).is_file() for o in outputs):
        say(f"{name}: reusing the finished result")
        times[name] = 0.0
        return
    keyfile.unlink(missing_ok=True)
    say(f"{name}: start")
    t0 = time.time()
    fn()
    times[name] = round(time.time() - t0, 1)
    keyfile.write_text(key)
    say(f"{name}: done in {times[name]} s")


# ---------- audio ----------
def read_wav(path):
    rate, x = wavfile.read(path)
    if rate != SR or x.dtype != np.int16:
        raise Fail(f"{path.name} must be 48 kHz 16-bit")
    x = x.astype(np.float64) / 32768
    return x if x.ndim == 2 else np.stack([x, x], 1)


def write_wav(path, x):
    wavfile.write(path, SR, np.round(np.clip(x, -1, 1) * 32767).astype(np.int16))


def fit(x, n):
    return np.pad(x[:n], ((0, max(0, n - len(x))), (0, 0)))


def rms(x):
    return float(np.sqrt(np.mean(x ** 2))) if len(x) else 0.0


def db(a, b):
    return 20 * np.log10(max(a, 1e-9) / max(b, 1e-9))


def word_mask(words, n, before=0.0, after=0.0):
    m = np.zeros(n, dtype=bool)
    for w in words:
        m[max(0, int((w["start"] - before) * SR)):int((w["end"] + after) * SR)] = True
    return m


def place_sfx(shots, timeline, sounds, level, n):
    """sounds: name -> stereo array. level: target RMS of each effect's loudest 100 ms."""
    out = np.zeros((n, 2))
    times = {s["id"]: s for s in timeline["shots"]}
    for shot in shots:
        name = shot.get("sfx", "none")
        if name == "none":
            continue
        x = sounds[name]
        loudest = np.sqrt(uniform_filter1d((x ** 2).mean(1), SR // 10, mode="constant").max())
        x = x * (level / max(loudest, 1e-9))
        t = times[shot["id"]]
        at = int(t["start"] * SR)
        if name == "riser":   # ends where the next shot starts
            at = int(t["end"] * SR) - len(x)
        if at < 0:
            x, at = x[-at:], 0
        x = x[:max(0, n - at)]
        out[at:at + len(x)] += x
    return out


def limiter_gain(x, ceiling):
    """Per-sample gain that keeps the 4x oversampled peak under the ceiling."""
    peak = np.abs(resample_poly(x, 4, 1, axis=0)).max(1)[:len(x) * 4].reshape(-1, 4).max(1)
    need = np.minimum(1.0, ceiling / np.maximum(peak, 1e-9))
    win = SR // 100
    return uniform_filter1d(minimum_filter1d(need, 2 * win + 1), win)


def mix(voice, music, shots, timeline, sounds):
    """-> (voice stem, music stem, sfx stem); their sum is the final audio at about -14 LUFS."""
    n = int(round(timeline["duration"] * SR))
    voice, music = fit(voice, n), fit(music, n)
    words = timeline["words"]
    spoken = word_mask(words, n)
    level = rms(voice[spoken])
    if level < 1e-4:
        raise Fail("the narration is silent")
    if rms(music[spoken]) < 1e-5:
        raise Fail("the music is silent")
    speaking = uniform_filter1d(word_mask(words, n, 0.15, 0.2).astype(float), SR // 5)
    base = level * 10 ** (-MUSIC_UNDER_DB / 20) / rms(music[spoken])
    music = music * (base * 10 ** (MUSIC_GAP_LIFT_DB * (1 - speaking) / 20))[:, None]
    sfx = place_sfx(shots, timeline, sounds, level * 10 ** (-SFX_UNDER_DB / 20), n)
    sfx *= (10 ** (-SFX_DUCK_DB * speaking / 20))[:, None]

    total = voice + music + sfx
    gain, ceiling = 1.0, 10 ** (CEILING_DB / 20)
    for _ in range(3):   # limiting lowers the loudness a little, so correct for it
        curve = gain * limiter_gain(total * gain, ceiling)
        gain *= 10 ** ((TARGET_LUFS - lufs(total * curve[:, None])) / 20)
    curve = curve[:, None]
    return voice * curve, music * curve, sfx * curve


def seed_for(story_id):
    return int(hashlib.sha256(story_id.encode()).hexdigest()[:8], 16)


# ---------- mux ----------
def probe(path):
    out = run(["ffprobe", "-v", "error", "-of", "json", "-show_format", "-show_streams", path], "ffprobe", capture=True)
    info = json.loads(out)
    streams = {s["codec_type"]: s for s in info["streams"]}
    return streams.get("video", {}), streams.get("audio", {}), int(info["format"]["size"])


def mux(video, audio, out):
    v, _, size = probe(video)
    fits = (v.get("codec_name"), v.get("profile"), v.get("pix_fmt"), v.get("width"), v.get("height"),
            v.get("r_frame_rate")) == ("h264", "High", "yuv420p", W, H, f"{FPS}/1") and size <= COPY_LIMIT
    if fits:
        vcodec = ["-c:v", "copy"]
    else:
        say("mux: re-encoding the video stream")
        rate = int((COPY_LIMIT * 8 / float(v["duration"])) - 200_000)
        vcodec = ["-vf", f"scale={W}:{H},fps={FPS}", "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p",
                  "-preset", "medium", "-crf", "20", "-maxrate", str(rate), "-bufsize", str(rate)]
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", audio, "-map", "0:v:0", "-map", "1:a:0", *vcodec,
         "-c:a", "aac", "-b:a", "192k", "-ar", SR, "-ac", "2", "-movflags", "+faststart", "-f", "mp4", out],
        "mux", capture=True)


# ---------- quality checks ----------
def frames(path, vf, width, height, keep_stderr=False):
    """Yield decoded RGB frames."""
    proc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-nostdin", "-i", str(path), "-vf", vf,
                             "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                            stdout=subprocess.PIPE)
    size = width * height * 3
    try:
        while True:
            raw = proc.stdout.read(size)
            if len(raw) < size:
                break
            yield np.frombuffer(raw, np.uint8).reshape(height, width, 3)
        if proc.wait():
            raise Fail(f"cannot decode {Path(path).name}")
    finally:
        proc.kill()
        proc.wait()


def longest_run(flags):
    best = run_length = 0
    for f in flags:
        run_length = run_length + 1 if f else 0
        best = max(best, run_length)
    return best


def caption_pixels(frame):
    """White pixels next to the caption's dark outline, in the caption area of a full-size frame."""
    crop = frame[int(H * 0.61):int(H * 0.75):2, 80:W - 80:2].astype(int)
    white = (crop > 225).all(2)
    outline = (crop[..., 0] < 75) & (crop[..., 1] < 65) & (crop[..., 2] < 95)
    near = binary_dilation(outline, iterations=8)   # 16 px at full size
    return int((white & near).sum()) * 4


def audio_checks(path, check):
    log = run(["ffmpeg", "-hide_banner", "-nostdin", "-i", path, "-vn", "-af",
               f"silencedetect=noise={SILENCE_DB}dB:d={MAX_SILENCE},ebur128=peak=true", "-f", "null", "-"],
              "audio analysis", capture=True)
    summary = log[log.rindex("Summary:"):]
    loud = float(re.search(r"I:\s+(-?[\d.]+|-inf) LUFS", summary)[1])
    peak = float(re.search(r"Peak:\s+(-?[\d.]+|-inf) dBFS", summary)[1])
    silences = [float(x) for x in re.findall(r"silence_duration: ([\d.]+)", log)]
    check("loudness_lufs", loud, f"{LUFS_RANGE[0]}..{LUFS_RANGE[1]}", LUFS_RANGE[0] <= loud <= LUFS_RANGE[1])
    check("true_peak_dbtp", peak, f"<= {MAX_TRUE_PEAK}", peak <= MAX_TRUE_PEAK)
    check("longest_silence_s", max(silences, default=0.0), f"none over {MAX_SILENCE}", not silences)


def stem_checks(stems, timeline, check):
    voice, music, sfx = stems
    by_music, by_bed = {}, {}
    for shot in timeline["shots"]:
        m = word_mask([w for w in timeline["words"] if w["shot"] == shot["id"]], len(voice))
        if m.any():
            by_music[shot["id"]] = db(rms(voice[m]), rms(music[m]))
            by_bed[shot["id"]] = db(rms(voice[m]), rms(music[m] + sfx[m]))
    for name, ratios, least in (("voice_over_music_db", by_music, MIN_VOICE_OVER_MUSIC),
                                ("voice_over_music_and_sfx_db", by_bed, MIN_VOICE_OVER_BED)):
        worst = min(ratios.values(), default=0.0)
        check(name, round(float(worst), 1), f">= {least} in every shot", bool(ratios) and worst >= least)


def picture_checks(path, timeline, check):
    band = np.ones(SMALL_H, dtype=bool)
    band[int(CAPTION_BAND[0] * SMALL_H):int(CAPTION_BAND[1] * SMALL_H)] = False
    total = int(round(timeline["duration"] * FPS))
    middles = [min(total - 1, int((s["start"] + s["end"]) / 2 * FPS)) for s in timeline["shots"]]
    wanted, kept = set(middles), {}
    detail, luma, frozen = [], [], []
    anchor = None
    for i, frame in enumerate(frames(path, f"scale={SMALL_W}:{SMALL_H}", SMALL_W, SMALL_H)):
        f = frame[band].astype(np.int16)
        y = f @ np.array([0.299, 0.587, 0.114])
        detail.append((np.abs(np.diff(y, axis=0)).mean() + np.abs(np.diff(y, axis=1)).mean()) / 2)
        luma.append(y.mean())
        still = anchor is not None and np.abs(f - anchor).mean() < FROZEN_DIFF
        if not still:
            anchor = f
        frozen.append(still)
        if i in wanted:
            kept[i] = f
    if not detail:
        raise Fail("the video has no frames")
    blank = longest_run(d < MIN_DETAIL or l < MIN_LUMA for d, l in zip(detail, luma)) / FPS
    check("longest_blank_or_black_s", round(blank, 2),
          f"<= {MAX_BLANK_RUN} (detail >= {MIN_DETAIL}, luma >= {MIN_LUMA})", blank <= MAX_BLANK_RUN)
    ok = [i for i in middles if i in kept]
    check("shots_sampled", len(ok), f"== {len(middles)}", len(ok) == len(middles))
    shot_detail = [detail[i] for i in ok]
    shot_luma = [luma[i] for i in ok]
    check("lowest_shot_detail", round(float(min(shot_detail, default=0)), 2), f">= {MIN_DETAIL}",
          bool(ok) and min(shot_detail) >= MIN_DETAIL)
    check("darkest_shot_luma", round(float(min(shot_luma, default=0)), 1), f">= {MIN_LUMA}",
          bool(ok) and min(shot_luma) >= MIN_LUMA)
    still_for = longest_run(frozen) / FPS
    check("longest_frozen_s", round(still_for, 2), f"<= {MAX_FROZEN}", still_for <= MAX_FROZEN)
    diffs = [float(np.abs(kept[a] - kept[b]).mean()) for a, b in zip(ok, ok[1:])]
    share = sum(d >= SHOT_DIFF for d in diffs) / max(1, len(diffs))
    check("shot_changes_share", round(share, 2),
          f">= {MIN_CHANGED_SHOTS} of neighbours differ by {SHOT_DIFF}", bool(diffs) and share >= MIN_CHANGED_SHOTS)
    check("median_shot_difference", round(float(np.median(diffs)) if diffs else 0.0, 2), "info", True)


def caption_checks(path, timeline, check):
    words = [w for w in timeline["words"] if sum(c.isalnum() for c in w["w"]) >= 2]
    picked = [words[i] for i in sorted({int(i) for i in np.linspace(0, len(words) - 1, CAPTION_SAMPLES)})] if words else []
    # past the 0.13 s pop-in where the word is long enough; a caption stays up 0.18 s after its word
    at = sorted({int(round(max((w["start"] + w["end"]) / 2, min(w["start"] + 0.14, w["end"])) * FPS)) for w in picked})
    counts = []
    if at:
        select = "select=" + "+".join(f"eq(n\\,{n})" for n in at)
        counts = [caption_pixels(f) for f in frames(path, f"{select},scale={W}:{H}", W, H)]
    check("caption_words_found", sum(c >= MIN_CAPTION_PIXELS for c in counts), f"all of {len(at)}, at least 5",
          len(counts) == len(at) >= 5 and min(counts) >= MIN_CAPTION_PIXELS)
    check("caption_pixels_lowest", min(counts, default=0), f">= {MIN_CAPTION_PIXELS}",
          bool(counts) and min(counts) >= MIN_CAPTION_PIXELS)


def contact_sheet(path, timeline, out):
    last = int(round(timeline["duration"] * FPS)) - 1
    at = [min(last, int((s["start"] + s["end"]) / 2 * FPS)) for s in timeline["shots"]]
    cw, ch, cols = 270, 480, 6
    select = "select=" + "+".join(f"eq(n\\,{n})" for n in at)
    tiles = list(frames(path, f"{select},scale={cw}:{ch}", cw, ch))
    if not tiles:
        return
    rows = (len(tiles) + cols - 1) // cols
    sheet = np.full((rows * (ch + 6), cols * (cw + 6), 3), 40, np.uint8)
    for i, tile in enumerate(tiles):
        y, x = i // cols * (ch + 6), i % cols * (cw + 6)
        sheet[y:y + ch, x:x + cw] = tile
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                    "-s", f"{sheet.shape[1]}x{sheet.shape[0]}", "-i", "-", "-frames:v", "1", "-q:v", "3", str(out)],
                   input=sheet.tobytes(), check=True, timeout=600)


def quality(path, timeline, stems):
    """-> list of {name, value, limit, pass}."""
    results = []

    def check(name, value, limit, ok):
        results.append({"name": name, "value": value, "limit": limit, "pass": bool(ok)})

    v, a, size = probe(path)
    duration = timeline["duration"]
    vdur, adur = float(v.get("duration", 0)), float(a.get("duration", 0))
    check("length_s", vdur, f"{MIN_LEN}..{MAX_LEN}", all(MIN_LEN <= d <= MAX_LEN for d in (vdur, adur, duration)))
    spread = max(vdur, adur, duration) - min(vdur, adur, duration)
    check("sync_spread_s", round(spread, 3), f"<= {SYNC} (video {vdur}, audio {adur}, timeline {duration})",
          spread <= SYNC)
    for name, got, want in (
            ("resolution", f"{v.get('width')}x{v.get('height')}", f"{W}x{H}"),
            ("fps", v.get("r_frame_rate"), f"{FPS}/1"),
            ("video_codec", f"{v.get('codec_name')} {v.get('profile')} {v.get('pix_fmt')}", "h264 High yuv420p"),
            ("audio_codec", f"{a.get('codec_name')} {a.get('sample_rate')} {a.get('channels')}ch", f"aac {SR} 2ch")):
        check(name, got, want, got == want)
    check("file_bytes", size, f"< {MAX_BYTES}", size < MAX_BYTES)
    audio_checks(path, check)
    stem_checks(stems, timeline, check)
    picture_checks(path, timeline, check)
    caption_checks(path, timeline, check)
    return results


# ---------- pipeline ----------
def build(story_path, outdir, history, report):
    times = report["step_seconds"]
    py = sys.executable
    story_file = outdir / "story.json"
    shutil.copyfile(story_path, outdir / "story.json.tmp")
    os.replace(outdir / "story.json.tmp", story_file)

    say("story check: start")
    run([py, "story/check.py", story_file] + (["--history", history] if history else []), "story check", capture=True)
    story = json.loads(story_file.read_text(encoding="utf-8-sig"))

    def voice():
        tmp = outdir / "voice.tmp"
        shutil.rmtree(tmp, ignore_errors=True)
        run([py, "voice/speak.py", story_file, tmp], "voice")
        for name in ("voice.wav", "timeline.json"):
            os.replace(tmp / name, outdir / name)
        shutil.rmtree(tmp)

    step(outdir, "voice", ["voice.wav", "timeline.json"], digest(story_file, ROOT / "voice/speak.py"), voice, times)
    timeline = json.loads((outdir / "timeline.json").read_text(encoding="utf-8"))
    if [s["id"] for s in timeline["shots"]] != [s["id"] for s in story["shots"]]:
        raise Fail("timeline shots do not match the story")

    def video():
        run(["node", "engine/render.mjs", story_file, outdir / "timeline.json", outdir / "video.tmp.mp4",
             "--fps", FPS], "render")
        os.replace(outdir / "video.tmp.mp4", outdir / "video.mp4")

    engine = sorted([*ROOT.glob("engine/*.mjs"), *ROOT.glob("engine/web/*")])
    step(outdir, "render", ["video.mp4"], digest(story_file, outdir / "timeline.json", *engine), video, times)

    def audio():
        seed = seed_for(story["id"])
        run([py, "music/make.py", story["music"], timeline["duration"], seed, outdir / "music_raw.wav"], "music")
        sounds = {}
        for name in sorted({s["sfx"] for s in story["shots"]} - {"none"}):
            path = outdir / f"sfx_{name}.wav"
            run([py, "music/sfx.py", name, path], f"sfx {name}", capture=True)
            sounds[name] = read_wav(path)
        stems = mix(read_wav(outdir / "voice.wav"), read_wav(outdir / "music_raw.wav"),
                    story["shots"], timeline, sounds)
        for name, x in zip(("voice", "music", "sfx"), stems):
            write_wav(outdir / f"stem_{name}.wav", x)
        write_wav(outdir / "mix.tmp.wav", sum(stems))
        os.replace(outdir / "mix.tmp.wav", outdir / "mix.wav")

    stem_names = ["stem_voice.wav", "stem_music.wav", "stem_sfx.wav"]
    audio_code = [ROOT / "build/make.py", ROOT / "music/make.py", ROOT / "music/sfx.py"]
    step(outdir, "audio", ["mix.wav", *stem_names],
         digest(story_file, outdir / "timeline.json", outdir / "voice.wav", *audio_code), audio, times)

    def join():
        mux(outdir / "video.mp4", outdir / "mix.wav", outdir / "candidate.tmp.mp4")
        os.replace(outdir / "candidate.tmp.mp4", outdir / "candidate.mp4")

    step(outdir, "mux", ["candidate.mp4"],
         digest(outdir / "video.mp4", outdir / "mix.wav", ROOT / "build/make.py"), join, times)

    say("quality checks: start")
    t0 = time.time()
    contact_sheet(outdir / "candidate.mp4", timeline, outdir / "contact.jpg")
    report["checks"] = quality(outdir / "candidate.mp4", timeline, [read_wav(outdir / n) for n in stem_names])
    times["checks"] = round(time.time() - t0, 1)
    for c in report["checks"]:
        say(f"  {'pass' if c['pass'] else 'FAIL'}  {c['name']}: {c['value']}  [{c['limit']}]")
    failed = [c["name"] for c in report["checks"] if not c["pass"]]
    if failed:
        raise Fail("quality checks failed: " + ", ".join(failed))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("story")
    ap.add_argument("--history", default=str(ROOT / "story/history.json"))
    ap.add_argument("--skip-variety", action="store_true")
    args = ap.parse_args(argv)

    def stop(signum, _frame):
        raise KeyboardInterrupt

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGHUP, stop)

    story_path = Path(args.story).resolve()
    try:
        story_id = json.loads(story_path.read_text(encoding="utf-8-sig"))["id"]
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}(-[a-z0-9]+)+", story_id):
            raise ValueError("bad id")
    except (OSError, ValueError, KeyError, TypeError) as e:
        sys.exit(f"build: cannot read a story id from {args.story}: {e}")
    outdir = ROOT / "out" / story_id
    outdir.mkdir(parents=True, exist_ok=True)
    lock = open(outdir / ".lock", "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        sys.exit(f"build: another build of {story_id} is running")
    final = outdir / "final.mp4"
    final.unlink(missing_ok=True)
    (outdir / "report.json").unlink(missing_ok=True)

    report = {"id": story_id, "passed": False, "error": None, "step_seconds": {}, "checks": []}

    def save():
        (outdir / "report.tmp.json").write_text(json.dumps(report, indent=1))
        os.replace(outdir / "report.tmp.json", outdir / "report.json")

    history = None if args.skip_variety else str(Path(args.history).resolve())
    try:
        build(story_path, outdir, history, report)
        report["passed"] = True
        save()
        os.replace(outdir / "candidate.mp4", final)
        (outdir / ".mux.key").unlink(missing_ok=True)
    except KeyboardInterrupt:
        report.update(passed=False, error="interrupted")
        save()
        sys.exit("build: interrupted")
    except Exception as e:
        report.update(passed=False, error=f"{type(e).__name__}: {' '.join(str(e).split())}")
        save()
        sys.exit(f"build: {report['error']}")
    say(f"done: {final}")


if __name__ == "__main__":
    main()
