#!/usr/bin/env python3
"""python3 voice/speak.py story.json OUTDIR  ->  OUTDIR/voice.wav, OUTDIR/timeline.json"""
import difflib
import json
import re
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np

VOICES = {"female": "af_heart", "male": "am_puck"}   # story.json narrator_voice
BASE_SPEED = 0.90
MAX_ADJUST = 0.08
MIN_LEN, MAX_LEN = 62.0, 100.0
SR, OUT_SR = 24000, 48000
LEAD, TAIL = 0.10, 0.80   # seconds before the first and after the last line
PAD = 0.02                # silence kept at each clip edge
MODELS = Path(__file__).resolve().parent.parent / "models"

ABBREVIATIONS = {"mr.": "Mister", "mrs.": "Missus", "ms.": "Miz", "dr.": "Doctor", "prof.": "Professor",
                 "st.": "Saint", "vs.": "versus", "etc.": "et cetera", "e.g.": "for example", "i.e.": "that is"}


def spoken_form(word):
    """What to hand espeak for one narration word, where its own reading is wrong."""
    w = word.replace("\u2019", "'").replace("\u2018", "'")
    m = re.match(r"^(\W*?)((?:[A-Za-z]\.){2}|[A-Za-z]+\.)(.*)$", w)
    if m and m[2].lower() in ABBREVIATIONS:   # "St." is read as Saint, not Street
        w = m[1] + ABBREVIATIONS[m[2].lower()] + m[3]
    w = re.sub(r"\$(\d+)(?:\.(\d\d))?", lambda m: f"{m[1]} dollar{'' if m[1] == '1' else 's'}"
               + (f" {int(m[2])}" if m[2] and int(m[2]) else ""), w)
    w = re.sub(r"\b(\d{1,2}):([0-5]\d)\b", lambda m: m[1] + (
        " o'clock" if m[2] == "00" else f" oh {m[2][1]}" if m[2][0] == "0" else f" {m[2]}"), w)

    def year(m):
        a, b = int(m[1]), int(m[2])
        if a == 20 and b < 10:
            return m[0]   # espeak already says "two thousand and five"
        return f"{a} {'hundred' if b == 0 else f'oh {b}' if b < 10 else b}"

    return re.sub(r"(?<![\d,.$])(1\d|20)(\d\d)(?!\d|,\d)", year, w)


def letters(phonemes):
    """Phonemes that carry sound: no spaces, punctuation, stress or length marks."""
    return [(i, c) for i, c in enumerate(phonemes) if c.isalpha() and c not in "\u02c8\u02cc\u02d0"]


def align(word_phonemes, timings):
    """(start, end) per word, from the model's phoneme timings [(phoneme, start, end)].

    espeak merges words ("of the") and expands numbers, so match characters
    instead of counting space separated groups. Unmatched words get (None, None).
    """
    want = [(w, c) for w, p in enumerate(word_phonemes) for _, c in letters(p)]
    got = letters("".join(t[0] for t in timings))
    spans = [[None, None] for _ in word_phonemes]
    matcher = difflib.SequenceMatcher(None, [c for _, c in want], [c for _, c in got], autojunk=False)
    for tag, a0, a1, b0, b1 in matcher.get_opcodes():
        if tag not in ("equal", "replace"):
            continue
        for k in range(a1 - a0):
            b = got[b0 + min(k * (b1 - b0) // (a1 - a0), b1 - b0 - 1)][0]
            span = spans[want[a0 + k][0]]
            if span[0] is None:
                first = b - 1 if b and timings[b - 1][0] in "\u02c8\u02cc" else b
                span[0] = timings[first][1]
            span[1] = timings[b][2]
    return [tuple(s) for s in spans]


def pause_after(shot, nxt):
    """Silence between two shots, 0.15 to 0.45 s: longer after a question or before a reveal."""
    text = shot["narration"].rstrip(" \"'\u201d\u2019")
    reveal = nxt.get("effect") == "flash" or nxt.get("sfx") in ("sting", "riser", "knock", "bell")
    if text.endswith("?") or reveal:
        return 0.42
    return 0.18 if text.endswith((",", ":", ";", "\u2014")) else 0.24


def build_timeline(shots, clips):
    """clips[i] = (length_seconds, [(start, end) or (None, None)] relative to the clip).

    Returns (timeline, clip_offsets).
    """
    offsets, t = [], LEAD
    for i, (length, _) in enumerate(clips):
        offsets.append(t)
        t += length
        if i + 1 < len(clips):
            t += pause_after(shots[i], shots[i + 1]) - 2 * PAD
    duration = round(t + TAIL - PAD, 3)

    # Cut to the next picture just before its voice starts.
    bounds = [0.0] + [round(o - 0.08, 3) for o in offsets[1:]] + [duration]
    words, last = [], 0.0
    for i, (shot, (length, spans), off) in enumerate(zip(shots, clips, offsets)):
        originals = shot["narration"].split()
        previous = 0.0
        for k, (word, (start, end)) in enumerate(zip(originals, spans)):
            if start is None:   # nothing audible, e.g. a lone dash
                start = previous
                end = next((s for s, _ in spans[k + 1:] if s is not None), length)
            previous = end
            start = round(max(off + start, last), 3)
            end = round(min(max(off + end, start + 0.03), duration), 3)
            last = start
            words.append({"w": word, "start": start, "end": end, "shot": shot["id"]})
    out_shots = [{"id": s["id"], "start": bounds[i], "end": bounds[i + 1]} for i, s in enumerate(shots)]
    return {"duration": duration, "words": words, "shots": out_shots}, offsets


def trim(audio):
    """Cut edge silence, fade the edges. Returns (clip, seconds removed from the front)."""
    frame = SR // 200
    usable = audio[:len(audio) // frame * frame].reshape(-1, frame)
    rms = np.sqrt((usable ** 2).mean(1))
    loud = np.flatnonzero(rms > rms.max() * 10 ** (-42 / 20))
    if not len(loud):
        raise RuntimeError("the model returned silence")
    head = max(0, loud[0] * frame - int(PAD * SR))
    tail = min(len(audio), (loud[-1] + 1) * frame + int(PAD * SR))
    clip = audio[head:tail].copy()
    ramp = np.linspace(0, 1, int(0.008 * SR), dtype=clip.dtype)
    clip[:len(ramp)] *= ramp
    clip[-len(ramp):] *= ramp[::-1]
    return clip, head / SR


def snap_to_onsets(clip, spans):
    """The model places words about 60 ms late after a pause: use the audio's onset there."""
    frame = SR // 200
    rms = np.sqrt((clip[:len(clip) // frame * frame].reshape(-1, frame) ** 2).mean(1))
    quiet = rms < rms.max() * 10 ** (-40 / 20)
    spans = list(spans)
    for i in range(1, len(quiet)):
        if quiet[i] or not quiet[max(0, i - 16):i].all():   # not 80 ms of silence (or clip start)
            continue
        onset = i * frame / SR
        near = [(abs(s - onset), k) for k, (s, _) in enumerate(spans) if s is not None and -0.05 <= s - onset <= 0.15]
        if near:
            k = min(near)[1]
            spans[k] = (onset, spans[k][1])
    return spans


def speak_shot(kokoro, narration, voice, speed):
    words = [spoken_form(w) for w in narration.split()]
    phonemize = kokoro.tokenizer.phonemize
    audio, _, timed = kokoro.create_timed(
        phonemize(" ".join(words)), voice, speed, is_phonemes=True, trim=False,
        sentence_pause=0.2, clause_pause=0.08)
    clip, head = trim(audio)
    spans = align([phonemize(w) for w in words],
                  [(t.phoneme, t.start - head, t.end - head) for t in timed])
    length = len(clip) / SR
    spans = [(None, None) if s is None else (min(max(s, 0), length), min(max(e, 0), length)) for s, e in spans]
    return clip, (length, snap_to_onsets(clip, spans))


def loudness_normalise(samples, path):
    """-16 LUFS at 48 kHz mono, exactly len(samples)*2 samples long."""
    with tempfile.TemporaryDirectory() as tmp:
        raw, out = Path(tmp, "raw.f32"), Path(tmp, "out.s16")
        samples.astype("<f4").tofile(raw)
        source = ["ffmpeg", "-hide_banner", "-nostdin", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", str(raw)]
        target = "loudnorm=I=-16:TP=-2:LRA=11"

        def ffmpeg(args):
            done = subprocess.run(source + args, capture_output=True, text=True)
            if done.returncode:
                raise RuntimeError("ffmpeg failed: " + done.stderr.strip().splitlines()[-1])
            return done.stderr

        log = ffmpeg(["-af", target + ":print_format=json", "-f", "null", "-"])
        m = json.loads(log[log.rindex("{"):log.rindex("}") + 1])
        measured = (f":measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
                    f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}")
        ffmpeg(["-af", target + measured, "-ar", str(OUT_SR), "-ac", "1", "-f", "s16le", str(out)])
        pcm = np.fromfile(out, dtype="<i2")
    n = len(samples) * OUT_SR // SR
    pcm = np.pad(pcm[:n], (0, max(0, n - len(pcm))))
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(OUT_SR)
        w.writeframes(pcm.tobytes())


def load_model():
    model, voices = MODELS / "kokoro-v1.0.onnx", MODELS / "voices-v1.0.bin"
    if not (model.is_file() and voices.is_file()):
        raise RuntimeError(f"Kokoro model files are missing in {MODELS}; run voice/fetch_models.sh")
    from kokoro_onnx import Kokoro
    kokoro = Kokoro(str(model), str(voices))
    if not kokoro.has_timings:
        raise RuntimeError("this Kokoro model reports no timings; run voice/fetch_models.sh")
    return kokoro


def main(story_path, outdir):
    story = json.loads(Path(story_path).read_text(encoding="utf-8"))
    shots, gender = story["shots"], story.get("narrator_voice")
    if gender not in VOICES:
        raise RuntimeError(f"narrator_voice must be one of {', '.join(VOICES)}, not {gender!r}")
    voice = VOICES[gender]
    if not shots or not all(s["narration"].split() for s in shots):
        raise RuntimeError("every story needs shots, each with narration")
    kokoro = load_model()
    speed = BASE_SPEED
    low, high = BASE_SPEED * (1 - MAX_ADJUST), BASE_SPEED * (1 + MAX_ADJUST)
    for _ in range(3):
        audio, clips = zip(*(speak_shot(kokoro, s["narration"], voice, speed) for s in shots))
        timeline, offsets = build_timeline(shots, clips)
        duration = timeline["duration"]
        if MIN_LEN <= duration <= MAX_LEN:
            break
        aim = MIN_LEN + 0.5 if duration < MIN_LEN else MAX_LEN - 0.5
        new = min(high, max(low, speed * duration / aim))
        if new == speed:
            break
        speed = new
    if not MIN_LEN <= duration <= MAX_LEN:
        raise RuntimeError(f"narration is {duration:.1f} s even at speed {speed:.2f}; "
                           f"it must be {MIN_LEN:.0f}-{MAX_LEN:.0f} s, so change the story's word count")

    mix = np.zeros(round(duration * SR), dtype=np.float32)
    for clip, offset in zip(audio, offsets):
        at = round(offset * SR)
        mix[at:at + len(clip)] = clip
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    loudness_normalise(mix, out / "voice.wav")
    (out / "timeline.json").write_text(json.dumps(timeline, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"voice: {duration:.1f} s, {len(timeline['words'])} words, "
          f"{len(timeline['words']) / duration * 60:.0f} wpm, voice {voice}, speed {speed:.3f}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: python3 voice/speak.py story.json OUTDIR")
    try:
        main(*sys.argv[1:])
    except Exception as error:   # the contract wants one clear line
        sys.exit(f"voice: {type(error).__name__}: {' '.join(str(error).split())}")
