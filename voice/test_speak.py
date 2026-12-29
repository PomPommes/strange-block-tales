"""Timeline rules, without the model: python3 voice/test_speak.py"""
from speak import align, build_timeline, pause_after, spoken_form


def test_timeline_rules():
    shots = [{"id": "s01", "narration": "Who is there?"}, {"id": "s02", "narration": "Me \u2014 again."}]
    clips = [(1.0, [(0.02, 0.3), (0.3, 0.5), (0.5, 0.98)]), (1.2, [(0.02, 0.4), (None, None), (0.7, 1.18)])]
    t, _ = build_timeline(shots, clips)
    assert [w["w"] for w in t["words"]] == " ".join(s["narration"] for s in shots).split()
    starts = [w["start"] for w in t["words"]]
    assert starts == sorted(starts)
    assert all(w["end"] > w["start"] for w in t["words"])
    assert t["shots"][0]["start"] == 0 and t["shots"][-1]["end"] == t["duration"]
    assert t["shots"][0]["end"] == t["shots"][1]["start"]
    assert 0.15 <= pause_after(shots[1], shots[0]) <= pause_after(shots[0], shots[1]) <= 0.45


def test_align_merged_words():
    timings = [(c, i / 10, (i + 1) / 10) for i, c in enumerate("\u028cv\u00f0\u0259 k")]
    assert align(["\u028cv", "\u00f0\u0259", "k", "\u2014"], timings) == [(0.0, 0.2), (0.2, 0.4), (0.5, 0.6), (None, None)]


def test_spoken_form():
    assert spoken_form("Mr.") == "Mister"
    assert spoken_form("1999,") == "19 99,"
    assert spoken_form("3:07.") == "3 oh 7."
    assert spoken_form("$5.50") == "5 dollars 50"
    assert spoken_form("can\u2019t") == "can't"


if __name__ == "__main__":
    test_timeline_rules()
    test_align_merged_words()
    test_spoken_form()
    print("ok")
