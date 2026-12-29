#!/usr/bin/env python3
"""python3 story/history.py add story.json [--video-id ID] [--history FILE]"""
import argparse, json, os, sys, tempfile
import check

DEFAULT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "history.json")


def add(story, path, video_id=None):
    episodes = check.load_history(path)  # a corrupt file raises here, so it is never overwritten
    problems = check.check(story)
    if problems:
        raise check.Bad(f"story is not valid ({len(problems)} problems, run check.py)")
    lines = [s["narration"] for s in story["shots"]]
    for e in episodes:
        if e["id"] == story["id"] or e["narration"] == lines or (video_id and e.get("video_id") == video_id):
            raise check.Bad(f"duplicate of history entry {e['id']}")
    episodes.append({
        "id": story["id"], "date": story["id"][:10], "title": story["title"], "description": story["description"],
        "variety": story["variety"],
        "cast": [{k: c[k] for k in ("id", "role", "hair", "hair_color", "top", "top_color", "accessory")} for c in story["cast"]],
        "narration": lines, "video_id": video_id})
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(os.path.abspath(path)), suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(episodes, f, indent=1, ensure_ascii=False)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp, 0o644)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("command", choices=["add"])
    ap.add_argument("story")
    ap.add_argument("--video-id")
    ap.add_argument("--history", default=DEFAULT)
    args = ap.parse_args(argv)
    try:
        add(check.load_json(args.story), args.history, args.video_id)
    except (check.Bad, OSError) as e:
        sys.exit(f"error: {e}")
    print("added to", args.history)


if __name__ == "__main__":
    main()
