"""python3 roblox/finish.py story.json voice_dir recording.mp4 out.mp4 [music.wav]
Cuts an OBS recording of the Studio window between the green and red markers, crops it to 9:16, adds captions and sound."""
import importlib.util, json, sys, tempfile
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("sbt_build", ROOT / "build/make.py")   # music/ has a make.py too
B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B)

def markers(video):
    """-> (first frame after green, viewport box) in the recording's pixels"""
    v, _, _ = B.probe(video); w, h = v["width"], v["height"]; fps = eval(v["r_frame_rate"].replace("/", "*1.0/"))
    last, box = None, None
    for i, f in enumerate(B.frames(video, f"scale={w}:{h}", w, h)):
        green = (f[..., 1] > 200) & (f[..., 0] < 70) & (f[..., 2] < 70)
        if green.mean() > .2:
            last = i; rows, cols = np.where(green.mean(1) > .2)[0], np.where(green.mean(0) > .2)[0]
            box = (cols[0], rows[0], cols[-1] + 1, rows[-1] + 1)
        elif last is not None: break
    if last is None: sys.exit("finish: no green start marker in the recording")
    return (last + 1) / fps, box

def captions(words, path):
    t = lambda s: f"{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}"
    out = ["[Script Info]", "PlayResX: 1080", "PlayResY: 1920", "", "[V4+ Styles]",
           "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV",
           "Style: W,Lilita One,120,&H00FFFFFF,&H00241420,0,1,11,0,5,0,0,0", "", "[Events]", "Format: Layer, Start, End, Style, Text"]
    for a, b in zip(words, words[1:] + [None]):
        end = min(a["end"] + .18, b["start"]) if b else a["end"] + .3
        size = min(120, int(120 * 14 / max(1, len(a["w"]))))
        out.append(f"Dialogue: 0,{t(a['start'])},{t(end)},W,{{\\pos(540,1300)\\fs{size}\\fscx118\\fscy118\\t(0,90,\\fscx100\\fscy100)}}{a['w'].upper()}")
    path.write_text("\n".join(out), encoding="utf-8")

def main():
    story, vdir, rec, out = json.load(open(sys.argv[1])), Path(sys.argv[2]), sys.argv[3], sys.argv[4]
    tl = json.load(open(vdir / "timeline.json")); d = tl["duration"]
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp); py = sys.executable
        if len(sys.argv) > 5: B.run(["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-i", sys.argv[5], "-t", d, "-ar", 48000, "-ac", 2, "-c:a", "pcm_s16le", tmp / "m.wav"], "music")
        else: B.run([py, "music/make.py", story["music"], d, B.seed_for(story["id"]), tmp / "m.wav"], "music", capture=True)
        sounds = {}
        for n in {s["sfx"] for s in story["shots"]} - {"none"}:
            B.run([py, "music/sfx.py", n, tmp / f"{n}.wav"], n, capture=True); sounds[n] = B.read_wav(tmp / f"{n}.wav")
        B.write_wav(tmp / "a.wav", sum(B.mix(B.read_wav(vdir / "voice.wav"), B.read_wav(tmp / "m.wav"), story["shots"], tl, sounds)))
        start, (x0, y0, x1, y1) = markers(rec)
        h = (y1 - y0 - 6) // 2 * 2; w = int(h * 9 / 16) // 2 * 2
        print(f"start {start:.2f} s, viewport {x1 - x0}x{y1 - y0}, crop {w}x{h}")
        captions(tl["words"], tmp / "c.ass")
        font = next((ROOT / "engine/node_modules/@fontsource/lilita-one/files").glob("lilita-one-latin-400*.woff2"))
        from fontTools.ttLib import TTFont
        f = TTFont(font); f.flavor = None; f.save(tmp / "lilita.ttf")
        B.run(["ffmpeg", "-y", "-v", "error", "-ss", start, "-i", rec, "-i", tmp / "a.wav", "-t", d, "-map", "0:v", "-map", "1:a",
               "-vf", f"crop={w}:{h}:{(x0 + x1 - w) // 2}:{y0 + 3},scale=1080:1920:flags=lanczos,unsharp=5:5:0.4,ass={tmp / 'c.ass'}:fontsdir={tmp},fps=30",
               "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-af", "alimiter=limit=0.75:level=false", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], "join")
main()
