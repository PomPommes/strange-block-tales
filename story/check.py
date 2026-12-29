#!/usr/bin/env python3
"""python3 story/check.py story.json [--history FILE] - print every problem, exit 1 if any."""
import argparse, collections, datetime, difflib, json, math, re, sys, unicodedata

# Variety rules: a value is off limits if one of the last N episodes used it (compared loosely).
VARIETY_WINDOWS = {"rule_family": 60, "main_setting": 2, "twist": 6, "ending": 3, "structure": 3, "stake": 4, "tone": 2}
NARRATOR_NAME_WINDOW = 10
OPENING_WINDOW, OPENING_WORDS = 4, 4
MIN_NEW_LOOKS = 0.5          # share of the cast that must not look like anyone in the previous episode
MAX_TRIGRAM_OVERLAP = 0.08   # shared word 3-grams / smaller set
MAX_WORD_COSINE = 0.35       # bag of content words; unrelated samples score about 0.12, a light rewrite 0.7

WPM = 178  # the real narrator, pauses included (voice/speak.py can stretch or squeeze by 8%)
MIN_SECONDS, MAX_SECONDS = 62, 100
SHOTS, WORDS, CAST, MAX_ACTORS = (12, 24), (190, 270), (1, 6), 3
MAX_FIRST_LINE, MAX_SHOT_WORDS, MAX_WORD_CHARS, MAX_PROPS = 16, 25, 24, 6
MIN_SETS, MIN_EMOTIONS, MIN_MOVES = 3, 4, 3
MAX_BYTES = 200_000

VARIETY_KEYS = "rule_family main_setting stake twist ending narrator_role tone structure".split()
MUSIC = "dreamy tense playful sad".split()
NARRATOR_VOICES = "female male".split()
HAIR = "short messy long bun ponytail curly bald cap beanie hood".split()
TOP = "hoodie tshirt jacket dress apron uniform".split()
ACCESSORY = "none glasses bow backpack scarf crown hat".split()
SETS = "kitchen bedroom living_room classroom school_hall street park shop forest rooftop beach basement".split()
TIMES = "day sunset night".split()
MOVES = "static push_in pull_out pan_left pan_right orbit shake".split()
FRAMINGS = "wide medium close".split()
SPOTS = "left center right back_left back_right front_left front_right".split()
FACINGS = "camera left right away".split()
EMOTIONS = "neutral happy sad scared angry shocked smug crying suspicious laughing".split()
ACTIONS = "idle walk run jump point wave sit lie_down hold cheer cower fall shadow_act".split()
PROPS = "suitcase box door bed table chair lamp book phone cake bucket sign tree car balloon key mirror clock ball trash_can monster gate".split()
EFFECTS = "none speed_lines flash fog sparkle dark_vignette".split()
SFX = "none whoosh thud pop sting knock footsteps sparkle crack riser bell".split()

BANNED = ["roblox", "robux", "bloxburg", "blox fruits", "brookhaven", "bacon hair", "minecraft", "herobrine", "enderman",
          "fortnite", "pokemon", "pikachu", "disney", "pixar", "mickey mouse", "marvel", "spider man", "batman", "superman",
          "harry potter", "hogwarts", "super mario", "sonic the hedgehog", "nintendo", "playstation", "xbox", "lego",
          "barbie", "skibidi", "slenderman", "siren head", "huggy wuggy", "freddy fazbear", "five nights at freddy",
          "youtube", "tiktok", "instagram", "snapchat", "netflix", "google", "iphone", "coca cola", "mcdonalds",
          "starbucks", "nike"]
# clearly ad-unsafe words only; the brief and the judge cover meaning
UNSAFE = ["gore", "gory", "blood", "bloody", "bleeding", "corpse", "dead body", "kill", "killed", "killing", "killer",
          "murder", "murdered", "murderer", "stab", "stabbed", "behead", "beheaded", "dismember", "dismembered",
          "strangle", "strangled", "torture", "tortured", "massacre", "suicide", "self harm", "overdose", "gun",
          "school shooting", "terrorist", "holocaust", "sex", "sexual", "porn", "nude", "naked", "rape", "raped",
          "fuck", "fucked", "fucking", "shit", "bitch", "bastard", "asshole"]
GENERIC_NAMES = {"narrator", "me", "i", "hero", "kid", "boy", "girl", "child", "main", "protagonist"}
# words too vague to make two labels "the same"
GENERIC_LABEL_WORDS = {"a", "an", "the", "of", "in", "on", "to", "and", "or", "is", "are", "was", "not", "no", "my", "your",
                       "living", "missing", "lost", "secret", "hidden", "old", "new", "own", "rule", "town", "story"}
STOPWORDS = set("""a about after again all also am an and any are as at be because been before being but by can cannot
could did do does dont down every for from get got had has have he her here hers him his how i if im in into is it its
just like me mine more my never no not now of off on once one only or our out over own she so some still than that the
their them then there these they thing this those through to too until up us very was we were what when where which
while who why will with would you your""".split())

COLOUR = re.compile(r"#[0-9a-fA-F]{6}")
LABEL = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
NAME = re.compile(r"[a-z0-9_]{1,24}")
STORY_ID = re.compile(r"(\d{4}-\d{2}-\d{2})-[a-z0-9]+(-[a-z0-9]+)*")


class Bad(Exception):
    pass


def _no_dupes(pairs):
    keys = [k for k, _ in pairs]
    if len(keys) != len(set(keys)):
        raise ValueError("duplicate key " + ", ".join(sorted({k for k in keys if keys.count(k) > 1}))[:80])
    return dict(pairs)


def _no_constant(name):
    raise ValueError(name + " is not allowed")


DECODER = json.JSONDecoder(object_pairs_hook=_no_dupes, parse_constant=_no_constant)


def load_json(path):
    try:
        with open(path, "rb") as f:
            raw = f.read(MAX_BYTES * 100 + 1)
        return DECODER.decode(raw.decode("utf-8-sig").strip())
    except (OSError, ValueError, RecursionError) as e:
        raise Bad(f"cannot read {path}: {e}")


def load_history(path):
    """Missing or empty file = no episodes. Anything else that is not a valid history is an error."""
    try:
        with open(path, "rb") as f:
            if not f.read().strip():
                return []
    except FileNotFoundError:
        return []
    except OSError as e:
        raise Bad(f"cannot read history {path}: {e}")
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        assert isinstance(data, list)
        for e in data:
            assert all(isinstance(e[k], str) for k in ("id", "date", "title", "description"))
            assert all(isinstance(e["variety"][k], str) for k in VARIETY_KEYS)
            assert e["narration"] and all(isinstance(x, str) for x in e["narration"])
            assert all(isinstance(c[k], str) for c in e["cast"]
                       for k in ("id", "role", "hair", "hair_color", "top", "top_color", "accessory"))
    except (OSError, ValueError, RecursionError, AssertionError, KeyError, TypeError) as e:
        raise Bad(f"history {path} is corrupt ({type(e).__name__}); fix or restore it by hand")
    return data


# ---------- text helpers ----------
def plain(text):
    """lowercase ascii words"""
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return re.findall(r"[a-z0-9]+", text.replace("'", ""))


def singular(w):
    if len(w) > 4 and w.endswith("ies"):
        return w[:-3] + "y"
    if len(w) > 4 and w.endswith(("ches", "shes", "sses", "xes")):
        return w[:-2]
    return w[:-1] if len(w) > 3 and w.endswith("s") and not w.endswith("ss") else w


def close(a, b):
    return a == b or (min(len(a), len(b)) >= 5 and difflib.SequenceMatcher(None, a, b).ratio() >= 0.85)


def same_label(a, b):
    x, y = [singular(w) for w in plain(a)], [singular(w) for w in plain(b)]
    if close("".join(x), "".join(y)):
        return True
    main = lambda ws: [w for w in ws if w not in GENERIC_LABEL_WORDS and len(w) > 2]
    return any(close(i, j) for i in main(x) for j in main(y))


def story_words(lines, cast_ids):
    names = {p for i in cast_ids for p in plain(i)}
    names |= {n + "s" for n in names}
    return [singular(w) for line in lines for w in plain(line) if w not in names]


def similarity(a, b):
    """(3-gram overlap, bag-of-words cosine) of two word lists"""
    ga, gb = ({tuple(w[i:i + 3]) for i in range(len(w) - 2)} for w in (a, b))
    tri = len(ga & gb) / max(1, min(len(ga), len(gb)))
    ca, cb = (collections.Counter(x for x in w if x not in STOPWORDS) for w in (a, b))
    norm = math.sqrt(sum(v * v for v in ca.values()) * sum(v * v for v in cb.values()))
    return tri, sum(v * cb[k] for k, v in ca.items()) / norm if norm else 0.0


def estimate_seconds(lines):
    words = [w for line in lines for w in line.split()]
    return sum(1 for w in words if any(c.isalnum() for c in w)) * 60 / WPM


def same_look(a, b):
    def near(x, y):
        return math.dist(bytes.fromhex(x[1:]), bytes.fromhex(y[1:])) < 60
    differences = sum((a["hair"] != b["hair"], a["top"] != b["top"], a["accessory"] != b["accessory"],
                       not near(a["hair_color"], b["hair_color"]), not near(a["top_color"], b["top_color"])))
    return differences < 2


# ---------- format ----------
def check_format(s):
    """Return (problems, parts) where parts holds only the values that passed, for the variety checks."""
    problems = []
    say = problems.append
    parts = {"variety": {}, "lines": [], "cast": [], "title": "", "id": "", "narrator": None}

    def obj(v, keys, where):
        if not isinstance(v, dict):
            say(f"{where} must be an object")
            return {}
        for k in keys.split():
            if k not in v:
                say(f"{where}: missing '{k}'")
        for k in v:
            if k not in keys.split():
                say(f"{where}: unknown key {str(k)[:40]!r}")
        return v

    def arr(v, lo, hi, where):
        if not isinstance(v, list):
            say(f"{where} must be a list")
            return []
        if not lo <= len(v) <= hi:
            say(f"{where}: {len(v)} items, allowed {lo}-{hi}")
        return v[:hi + 10]

    def text(o, k, maxlen, where):
        v = o.get(k)
        if (not isinstance(v, str) or not v.strip() or len(v) > maxlen
                or any(unicodedata.category(c)[0] == "C" for c in v)):
            if k in o:
                say(f"{where}.{k} must be one line of text, 1-{maxlen} characters, no control characters")
            return ""
        padded = " " + " ".join(plain(v)) + " "
        for words, why in ((BANNED, "a brand or known character"), (UNSAFE, "not allowed (PG-13, ad-safe)")):
            for b in words:
                if re.search(f" {b.replace(' ', ' ?')}(s|es)? ", padded):
                    say(f"{where}.{k}: '{b}' is {why}")
        return v

    def one(o, k, allowed, where):
        v = o.get(k)
        if k in o and not (isinstance(v, str) and v in allowed):
            say(f"{where}.{k}: {str(v)[:30]!r} is not one of {'|'.join(allowed)}")
            return None
        return v if isinstance(v, str) else None

    def match(o, k, rx, what, where, maxlen=60):
        v = o.get(k)
        if isinstance(v, str) and len(v) <= maxlen and rx.fullmatch(v):
            text(o, k, maxlen, where)  # brand check
            return v
        if k in o:
            say(f"{where}.{k}: {str(v)[:40]!r} is not {what}")
        return None

    def colour(o, k, where, optional=False):
        if k in o and not (optional and o[k] is None):
            return match(o, k, COLOUR, "a #rrggbb colour", where)

    def scale(o, lo, hi, where):
        v = o.get("scale")
        if "scale" in o and not (type(v) in (int, float) and lo <= v <= hi):
            say(f"{where}.scale must be a number from {lo} to {hi}")

    top = obj(s, "id title description tags variety music narrator_voice cast shots", "story")
    sid = match(top, "id", STORY_ID, "a date plus slug like 2026-12-29-my-story ([a-z0-9-], max 60)", "story")
    if sid:
        try:
            datetime.date.fromisoformat(sid[:10])
            parts["id"] = sid
        except ValueError:
            say(f"story.id: {sid[:10]} is not a real date")
    parts["title"] = text(top, "title", 80, "story")
    description = text(top, "description", 500, "story")
    if set("<>") & set(parts["title"] + description):
        say("story.title/description must not contain < or >")
    if "tags" in top:
        tags = [text({"tag": t}, "tag", 30, f"tags[{i}]") for i, t in enumerate(arr(top["tags"], 1, 15, "tags"))]
        if len("".join(tags)) > 400 or set("<>,") & set("".join(tags)):
            say("tags: at most 400 characters in total, no < > or commas")
    one(top, "music", MUSIC, "story")
    one(top, "narrator_voice", NARRATOR_VOICES, "story")
    if "variety" in top:
        v = obj(top["variety"], " ".join(VARIETY_KEYS), "variety")
        for k in VARIETY_KEYS:
            if match(v, k, LABEL, "a short kebab-case label", "variety", 40):
                parts["variety"][k] = v[k]

    cast_ids, roles = [], []
    for i, raw in enumerate(arr(top["cast"], *CAST, "cast") if "cast" in top else []):
        w = f"cast[{i}]"
        c = obj(raw, "id role voice scale skin hair hair_color top top_color bottom_color accessory", w)
        cid = match(c, "id", NAME, "a safe id ([a-z0-9_], max 24)", w)
        if cid in cast_ids:
            say(f"{w}.id: '{cid}' is used twice")
        if cid:
            cast_ids.append(cid)
        role = one(c, "role", ["narrator", "other"], w)
        one(c, "voice", ["narrator"], w)
        roles.append(role)
        scale(c, 0.7, 1.15, w)
        look = {"id": cid, "role": role, "hair": one(c, "hair", HAIR, w), "top": one(c, "top", TOP, w),
                "accessory": one(c, "accessory", ACCESSORY, w), "hair_color": colour(c, "hair_color", w),
                "top_color": colour(c, "top_color", w)}
        colour(c, "skin", w)
        colour(c, "bottom_color", w)
        if all(look.values()):
            parts["cast"].append(look)
        if role == "narrator" and cid:
            parts["narrator"] = cid
            if re.sub("[^a-z]", "", cid) in GENERIC_NAMES | {""}:
                say(f"{w}.id: the narrator's id must be their first name, not '{cid}'")
    if roles.count("narrator") != 1:
        say(f"cast: need exactly one narrator, found {roles.count('narrator')}")

    shot_ids, sets, emotions, moves = set(), [], set(), set()
    for i, raw in enumerate(arr(top["shots"], *SHOTS, "shots") if "shots" in top else []):
        w = f"shots[{i}]"
        sh = obj(raw, "id narration set time camera actors props effect sfx", w)
        shot_id = match(sh, "id", NAME, "a safe id ([a-z0-9_], max 24)", w)
        if shot_id in shot_ids:
            say(f"{w}.id: '{shot_id}' is used twice")
        shot_ids.add(shot_id)
        line = text(sh, "narration", 300, w)
        parts["lines"].append(line)
        n = len(line.split())
        limit = MAX_FIRST_LINE if i == 0 else MAX_SHOT_WORDS
        if n > limit:
            say(f"{w}.narration: {n} words, at most {limit}" + (" for the opening line" if i == 0 else ""))
        if any(len(x) > MAX_WORD_CHARS for x in line.split()):
            say(f"{w}.narration: a word is over {MAX_WORD_CHARS} characters (captions show one word at a time)")
        place = one(sh, "set", SETS, w)
        if place:
            sets.append(place)
        one(sh, "time", TIMES, w)
        one(sh, "effect", EFFECTS, w)
        one(sh, "sfx", SFX, w)

        actors = [obj(a, "id spot facing emotion action tint", f"{w}.actors[{j}]")
                  for j, a in enumerate(arr(sh["actors"], 0, MAX_ACTORS, f"{w}.actors") if "actors" in sh else [])]
        here = [a["id"] for a in actors if isinstance(a.get("id"), str)]
        lanes = set()
        for j, a in enumerate(actors):
            aw = f"{w}.actors[{j}]"
            aid = a.get("id")
            if "id" in a and aid not in cast_ids:
                say(f"{aw}.id: {str(aid)[:30]!r} is not in the cast")
            elif here.count(aid) > 1:
                say(f"{aw}.id: '{aid}' appears twice in this shot")
            spot = one(a, "spot", SPOTS, aw)
            lane = spot and spot.replace("back_", "").replace("front_", "")  # one lane = one behind the other on screen
            if lane and lane in lanes:
                say(f"{aw}.spot: another actor already stands on the {lane} side, so one would hide the other")
            lanes.add(lane)
            facing = a.get("facing")
            if "facing" in a and facing not in FACINGS and (facing not in here or facing == aid):
                say(f"{aw}.facing: {str(facing)[:30]!r} is not camera|left|right|away or another actor in this shot")
            emotion = one(a, "emotion", EMOTIONS, aw)
            if emotion:
                emotions.add(emotion)
            one(a, "action", ACTIONS, aw)
            colour(a, "tint", aw, optional=True)

        prop_ids = []
        for j, raw_prop in enumerate(arr(sh["props"], 0, MAX_PROPS, f"{w}.props") if "props" in sh else []):
            pw = f"{w}.props[{j}]"
            p = obj(raw_prop, "id type spot color scale", pw)
            pid = match(p, "id", NAME, "a safe id ([a-z0-9_], max 24)", pw)
            if pid and (pid in prop_ids or pid in cast_ids or pid == "set"):
                say(f"{pw}.id: '{pid}' clashes with another id (prop, cast or 'set')")
            prop_ids.append(pid)
            one(p, "type", PROPS, pw)
            one(p, "spot", SPOTS, pw)
            colour(p, "color", pw)
            scale(p, 0.3, 2.0, pw)

        if "camera" in sh:
            cam = obj(sh["camera"], "move framing target", f"{w}.camera")
            move = one(cam, "move", MOVES, f"{w}.camera")
            if move:
                moves.add(move)
            one(cam, "framing", FRAMINGS, f"{w}.camera")
            target = cam.get("target")
            if "target" in cam and target != "set" and target not in here and target not in prop_ids:
                say(f"{w}.camera.target: {str(target)[:30]!r} is not an actor or prop in this shot, or 'set'")

    lines = parts["lines"]
    count = sum(1 for line in lines for x in line.split() if any(c.isalnum() for c in x))
    if not WORDS[0] <= count <= WORDS[1]:
        say(f"narration: {count} words, allowed {WORDS[0]}-{WORDS[1]}")
    seconds = estimate_seconds(lines)
    if not MIN_SECONDS <= seconds <= MAX_SECONDS:
        say(f"length: about {seconds:.0f} s, must be {MIN_SECONDS}-{MAX_SECONDS} s")
    for found, need, what in ((set(sets), MIN_SETS, "sets"), (emotions, MIN_EMOTIONS, "emotions"), (moves, MIN_MOVES, "camera moves")):
        if len(found) < need:
            say(f"episode uses {len(found)} different {what}, needs at least {need}")
    main = parts["variety"].get("main_setting")
    if main and sets:
        uses = collections.Counter(sets)
        if uses[main.replace("-", "_")] < max(uses.values()):
            say(f"variety.main_setting: '{main}' must be the set used in the most shots ({uses.most_common(1)[0][0]})")
    return problems, parts


# ---------- variety ----------
def check_variety(parts, history):
    problems = []
    say = problems.append
    v, lines, cast = parts["variety"], parts["lines"], parts["cast"]
    for e in history:
        if e["id"] == parts["id"]:
            say(f"history: id '{e['id']}' was already used")
        if parts["title"] and plain(e["title"]) == plain(parts["title"]):
            say(f"history: title already used by {e['id']}")
    for key, window in VARIETY_WINDOWS.items():
        for e in history[-window:]:
            old = e["variety"][key]
            if key in v and (plain(v[key]) == plain(old) if key == "main_setting" else same_label(v[key], old)):
                say(f"variety.{key}: '{v[key]}' is too close to '{old}' from {e['id']} (not allowed within {window} episodes)")
                break
    letters = lambda name: re.sub("[^a-z]", "", name)
    for e in history[-NARRATOR_NAME_WINDOW:]:
        if parts["narrator"] and any(c["role"] == "narrator" and letters(c["id"]) == letters(parts["narrator"]) for c in e["cast"]):
            say(f"narrator name '{parts['narrator']}' was used in {e['id']} (within the last {NARRATOR_NAME_WINDOW})")
            break
    if history and cast:
        previous = history[-1]["cast"]
        new = sum(not any(same_look(c, p) for p in previous) for c in cast)
        if new < len(cast) * MIN_NEW_LOOKS:
            say(f"cast: only {new} of {len(cast)} look different from {history[-1]['id']}; at least half must")
    ids = [c["id"] for c in cast]
    words = story_words(lines, ids)
    for e in history:
        old_ids = [c["id"] for c in e["cast"]]
        tri, cos = similarity(words, story_words(e["narration"], old_ids))
        if tri > MAX_TRIGRAM_OVERLAP or cos > MAX_WORD_COSINE:
            say(f"narration is too similar to {e['id']} (3-word overlap {tri:.2f}, max {MAX_TRIGRAM_OVERLAP}; "
                f"word similarity {cos:.2f}, max {MAX_WORD_COSINE})")
    opening = story_words(lines[:1], ids)[:OPENING_WORDS]
    for e in history[-OPENING_WINDOW:]:
        if opening and opening == story_words(e["narration"][:1], [c["id"] for c in e["cast"]])[:OPENING_WORDS]:
            say(f"opening line starts with the same {OPENING_WORDS} words as {e['id']}")
            break
    return problems


def check(story, history=()):
    problems, parts = check_format(story)
    if history:
        problems += check_variety(parts, list(history))
    return problems


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("story")
    ap.add_argument("--history")
    args = ap.parse_args(argv)
    try:
        story = load_json(args.story)
        problems = check(story, load_history(args.history) if args.history else [])
    except Bad as e:
        sys.exit(f"error: {e}")
    for p in problems:
        print("problem:", p)
    if problems:
        sys.exit(f"error: {len(problems)} problem(s) in {args.story}")
    lines = [s["narration"] for s in story["shots"]]
    print(f"ok: {len(lines)} shots, about {estimate_seconds(lines):.0f} s")


if __name__ == "__main__":
    main()
