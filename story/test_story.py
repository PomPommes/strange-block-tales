import copy, glob, json, os, tempfile, unittest
import brief, check, extract, history

HERE = os.path.dirname(os.path.abspath(__file__))
FIXTURE = check.load_json(os.path.join(HERE, "..", "fixtures", "story.json"))
SAMPLES = [check.load_json(p) for p in sorted(glob.glob(os.path.join(HERE, "samples", "*.json")))]


def entry_list(*stories):
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "history.json")
        for s in stories:
            history.add(s, path)
        return check.load_history(path)


def set_path(path, value):
    def change(s):
        for key in path[:-1]:
            s = s[key]
        s[path[-1]] = value
    return change


def reworded(labels):
    """The lost-and-found sample with new names and a few words swapped."""
    text = json.dumps(SAMPLES[0])
    for old, new in [("Priya", "Lena"), ("priya", "lena"), ("Theo", "Milo"), ("theo", "milo"), ("Vance", "Okafor"),
                     ("lost and found", "lost property bin"), ("The box", "The bin"), ("the box", "the bin"),
                     ("handed", "passed"), ("gave", "brought"), ("best friend", "closest pal"), ("followed", "trailed")]:
        text = text.replace(old, new)
    s = json.loads(text)
    s.update(id="2027-01-05-bin-knows", title="The Bin Knows First")
    s["variety"].update(labels)
    return s


class Format(unittest.TestCase):
    def test_fixture_and_samples_pass(self):
        for s in [FIXTURE] + SAMPLES:
            self.assertEqual(check.check(s), [], s["id"])

    def test_broken_variants(self):
        shot, cast = ["shots", 1], ["cast", 0]
        cases = [
            (set_path(["id"], "../../etc/passwd"), "story.id"),
            (set_path(["id"], "2026-02-30-x"), "not a real date"),
            (set_path(["title"], "x" * 81), "title"),
            (set_path(["title"], "My Roblox Shadow"), "brand"),
            (set_path(shot + ["narration"], "He had Bacon-Hair and a suitcase."), "brand"),
            (set_path(shot + ["narration"], "A\u200bzero width."), "control characters"),
            (set_path(["music"], "epic"), "music"),
            (set_path(["narrator_voice"], "robot"), "narrator_voice"),
            (set_path(shot + ["narration"], "There was blood on the floor."), "ad-safe"),
            (set_path(["title"], "The Suicides"), "ad-safe"),
            (set_path(["variety", "twist"], "self-harm"), "ad-safe"),
            (set_path(cast + ["hair"], "mohawk"), "hair"),
            (set_path(cast + ["skin"], "red"), "colour"),
            (set_path(cast + ["scale"], True), "scale"),
            (set_path(cast + ["role"], "other"), "exactly one narrator"),
            (set_path(["cast", 1, "role"], "narrator"), "exactly one narrator"),
            (set_path(["cast", 1, "id"], "leo"), "used twice"),
            (set_path(["shots", 1, "id"], "s01"), "used twice"),
            (set_path(shot + ["set"], "moon"), "set"),
            (set_path(shot + ["camera", "target"], "nobody"), "camera.target"),
            (set_path(shot + ["actors", 0, "id"], "ghost"), "not in the cast"),
            (set_path(shot + ["actors", 0, "facing"], "ivy"), "facing"),
            (set_path(shot + ["actors", 0, "emotion"], ["x"]), "emotion"),
            (set_path(shot + ["props", 0, "type"], "gun"), "type"),
            (set_path(shot + ["sfx"], "boom"), "sfx"),
            (set_path(["shots", 5, "actors", 1, "spot"], "back_left"), "one would hide the other"),
            (set_path(["shots", 0, "narration"], "word " * 17), "opening line"),
            (set_path(shot + ["narration"], "word " * 130), "allowed 190-270"),
            (set_path(["variety", "tone"], "Very Sad"), "kebab-case"),
            (set_path(["variety", "main_setting"], "beach"), "most shots"),
            (lambda s: s.pop("music"), "missing 'music'"),
            (lambda s: s.update(extra=1), "unknown key"),
            (lambda s: s.update(shots=s["shots"][:11]), "allowed 12-24"),
            (lambda s: [x.update(narration="Short line here.") for x in s["shots"]], "length"),
            (lambda s: [x["camera"].update(move="static") for x in s["shots"]], "camera moves"),
            (lambda s: [a.update(emotion="happy") for x in s["shots"] for a in x["actors"]], "emotions"),
            (lambda s: [x.update(set="forest") for x in s["shots"]], "different sets"),
        ]
        for i, (change, reason) in enumerate(cases):
            s = copy.deepcopy(FIXTURE)
            change(s)
            problems = check.check(s)
            self.assertTrue(any(reason in p for p in problems), f"case {i} {reason}: {problems}")

    def test_junk_never_crashes_and_all_problems_listed(self):
        for junk in (None, [], 3, "x", {}, {"cast": 1, "shots": [None, 2], "variety": [], "tags": {}},
                     {"shots": [{"actors": [{"id": {}}], "props": [None], "camera": 1}]}):
            self.assertTrue(check.check(junk, entry_list(FIXTURE)))
        s = copy.deepcopy(FIXTURE)
        s["music"], s["id"] = "x", "y"
        self.assertEqual(len(check.check(s)), 2)


class Variety(unittest.TestCase):
    def test_fixture_against_itself(self):
        text = "\n".join(check.check(FIXTURE, entry_list(FIXTURE)))
        for reason in ("already used", "rule_family", "too similar", "narrator name", "opening line", "look different"):
            self.assertIn(reason, text)

    def test_reworded_plot_fails(self):
        past = entry_list(SAMPLES[0])
        renamed = {"rule_family": "advance-returns"}
        self.assertTrue(any("too similar" in p for p in check.check(reworded(renamed), past)))
        all_new = dict(zip(check.VARIETY_KEYS, "prophetic-shelf school-hall pal-moving shelf-warns vow pupil eerie countdown".split()))
        problems = check.check(reworded(all_new), past)
        self.assertTrue(any("too similar" in p for p in problems), problems)

    def test_samples_pass_in_a_row(self):
        for start in ([], [FIXTURE]):
            done = list(start)
            for s in SAMPLES:
                self.assertEqual(check.check(s, entry_list(*done) if done else []), [], s["id"])
                done.append(s)

    def test_tone_not_in_previous_two(self):
        past = entry_list(*SAMPLES)
        for i, blocked in ((-1, True), (-2, True), (-3, False)):
            s = copy.deepcopy(FIXTURE)
            s["variety"]["tone"] = SAMPLES[i]["variety"]["tone"]
            self.assertEqual(any("variety.tone" in p for p in check.check(s, past)), blocked, i)

    def test_loose_labels(self):
        for a, b in [("shadows", "living-shadows"), ("Lie-Doors", "lie-door"), ("talking-object", "talking-objects"),
                     ("time-loop", "timeloop"), ("mirror-twin", "miror-twins")]:
            self.assertTrue(check.same_label(a, b), (a, b))
        for a, b in [("shadows", "lie-doors"), ("missing-parent", "missing-sibling")]:
            self.assertFalse(check.same_label(a, b), (a, b))


class Tools(unittest.TestCase):
    def test_history_add(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "h.json")
            open(path, "w").close()
            history.add(FIXTURE, path, "vid1")
            with self.assertRaises(check.Bad):
                history.add(FIXTURE, path)
            with self.assertRaises(check.Bad):
                history.add(SAMPLES[0], path, "vid1")
            self.assertEqual(len(check.load_history(path)), 1)
            for corrupt in ('[{"id": 1}]', "{not json"):
                with open(path, "w") as f:
                    f.write(corrupt)
                with self.assertRaises(check.Bad):
                    history.add(SAMPLES[0], path)
                with open(path) as f:
                    self.assertEqual(f.read(), corrupt)
            self.assertEqual(os.listdir(d), ["h.json"])

    def test_extract(self):
        good = 'Here {braces} in prose.\n```json\n{"a": {"b": "}"}}\n```\n'
        self.assertEqual(extract.extract(good), {"a": {"b": "}"}})
        self.assertEqual(extract.extract('{"a": 1}'), {"a": 1})
        for bad in ("nothing", good + good, "```\n{\"a\": 1,}\n```", '```\n{"a": 1, "a": 2}\n```', '```\n{"a": NaN}\n```'):
            with self.assertRaises(check.Bad, msg=bad):
                extract.extract(bad)

    def test_brief(self):
        text = brief.fill(entry_list(FIXTURE), "2027-03-04")
        self.assertNotIn("{{", text)
        for part in ("2027-03-04-", "variety.tone: bittersweet", "PG-13", "My Shadow Packed a Suitcase", "variety.rule_family: shadows", "leo"):
            self.assertIn(part, text)
        for values in (check.MUSIC, check.NARRATOR_VOICES, check.HAIR, check.TOP, check.ACCESSORY, check.SETS, check.MOVES, check.EMOTIONS,
                       check.ACTIONS, check.PROPS, check.EFFECTS, check.SFX, check.SPOTS):
            self.assertIn("|".join(values), text)


if __name__ == "__main__":
    unittest.main()
