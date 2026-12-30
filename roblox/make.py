"""python3 roblox/make.py story.json timeline.json > scene.lua : one script to run in Studio's command bar (test story's cast looks are below)"""
import json, sys, os
H = os.path.dirname(os.path.abspath(__file__))
story, tl = (json.load(open(p)) for p in sys.argv[1:3])
# hair: catalogue ids; the builder falls back to no hair if one can't be loaded
LOOKS = {"leo": dict(hair=62234425), "ivy": dict(hair=62724852, scarf="d6453d"), "mom": dict(hair=376548738, skirt=True),
         "ms_oak": dict(hair=451220849), "baker": dict(hair=0, apron="ffffff", hat="ffffff"), "mayor": dict(hair=0, hat="22304f")}
cast = {c["id"]: dict(scale=c["scale"], skin=c["skin"][1:], top="c8854e" if c["id"] == "baker" else c["top_color"][1:],
                      bottom=c["bottom_color"][1:], **LOOKS[c["id"]]) for c in story["cast"]}
data = json.dumps(dict(duration=tl["duration"], times=[[s["start"], s["end"]] for s in tl["shots"]], cast=cast,
                       shots=[{k: s[k] for k in ("set", "time", "camera", "actors", "props", "effect")} for s in story["shots"]]))
player, build = (open(os.path.join(H, f)).read() for f in ("player.lua", "build.lua"))
assert "]==]" not in player + data
print(build.replace("@DATA@", data).replace("@PLAYER@", player))
