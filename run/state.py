#!/usr/bin/env python3
"""Publishing record (run/state.json), so nothing is posted twice or lost.

  state.py plan                      what to do now (JSON)
  state.py claim story.json          reserve a slot, before the upload
  state.py done ID VIDEO_ID          the upload worked
  state.py fail ID "reason"          nothing was posted
  state.py payload story.json URL    arguments for youtube_upload_video (JSON)
  state.py story ID                  the story kept with an unfinished claim
"""
import datetime as dt
import json
import os
import sys
import tempfile
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
CONFIG = os.path.join(HERE, "config.json")
STATE = os.path.join(HERE, "state.json")
LEAD = dt.timedelta(minutes=45)
MAX_PER_DAY = 2
STATUSES = ("uploading", "done", "failed")


class Bad(Exception):
    pass


def read_json(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError) as e:
        raise Bad(f"cannot read {path}: {e}")


def load():
    data = read_json(STATE)
    try:
        for e in data["episodes"]:
            assert isinstance(e["id"], str) and e["status"] in STATUSES
            if e["status"] != "failed":
                for key in ("slot", "claimed_at"):
                    assert dt.datetime.fromisoformat(e[key]).tzinfo
                assert e["mode"] in ("review", "auto") and isinstance(e["title"], str)
    except (AssertionError, KeyError, TypeError, ValueError):
        raise Bad(f"{STATE} is corrupt; fix or restore it by hand")
    return data


def save(data):
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(STATE), suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=1, ensure_ascii=False)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp, 0o644)
        os.replace(tmp, STATE)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def plan(data, config, now):
    """now: aware datetime."""
    zone = ZoneInfo(config["timezone"])
    live = [e for e in data["episodes"] if e["status"] != "failed"]
    claim = next((e for e in live if e["status"] == "uploading"), None)
    mode = "review" if sum(e["status"] == "done" for e in live) < config["review_first"] else "auto"
    today = now.astimezone(zone).date()
    used = sum(dt.datetime.fromisoformat(e["claimed_at"]).astimezone(zone).date() == today for e in live)
    taken = {dt.datetime.fromisoformat(e["slot"]) for e in live}
    slot, day = None, today
    while slot is None:
        for hhmm in sorted(config["slots"]):
            t = dt.datetime.combine(day, dt.time.fromisoformat(hhmm), tzinfo=zone)
            if t >= now + LEAD and t not in taken:
                slot = t.isoformat()
                break
        day += dt.timedelta(days=1)
    action = "resolve_claim" if claim else "nothing" if used >= MAX_PER_DAY else "make"
    return {"action": action, "mode": mode, "slot": slot, "publish_at": slot if mode == "auto" else None,
            "uploads_today": used,
            "unfinished_claim": claim and {k: claim[k] for k in ("id", "title", "slot", "mode", "claimed_at")}}


def claim(data, config, story, now):
    p = plan(data, config, now)
    if p["unfinished_claim"]:
        raise Bad(f"unfinished claim {p['unfinished_claim']['id']}: resolve it first")
    if p["action"] != "make":
        raise Bad(f"already {p['uploads_today']} uploads today")
    if any(e["id"] == story["id"] and e["status"] == "done" for e in data["episodes"]):
        raise Bad(f"{story['id']} was already uploaded")
    entry = {"id": story["id"], "title": story["title"], "status": "uploading", "mode": p["mode"],
             "slot": p["slot"], "claimed_at": now.astimezone(ZoneInfo(config["timezone"])).isoformat("T", "seconds"),
             "story": story}   # kept until done: a later run needs it for the history
    data["episodes"] = [e for e in data["episodes"] if e["id"] != story["id"]] + [entry]
    return {k: entry[k] for k in ("id", "slot", "mode")}


def claimed(data, story_id):
    for e in data["episodes"]:
        if e["id"] == story_id and e["status"] == "uploading":
            return e
    raise Bad(f"no unfinished claim for {story_id}")


def done(data, story_id, video_id):
    if not video_id.strip():
        raise Bad("empty video id")
    e = claimed(data, story_id)
    e.update(status="done", video_id=video_id)
    e.pop("story", None)


def fail(data, story_id, reason):
    old = [e for e in data["episodes"] if e["id"] == story_id]
    if old and old[0]["status"] == "done":
        raise Bad(f"{story_id} is already uploaded")
    if not old:   # failed before there was anything to claim
        old = [{"id": story_id}]
        data["episodes"] += old
    old[0].update(status="failed", reason=reason)
    old[0].pop("story", None)


def payload(data, config, story, url):
    e = claimed(data, story["id"])
    if e["title"] != story["title"]:
        raise Bad("the story's title changed after the claim")
    if not url.startswith("https://"):
        raise Bad("the video URL must start with https://")
    out = {"account": config["youtube_account"], "video_url": url, "title": story["title"],
           "description": story["description"], "tags": story["tags"], "category_id": config["category_id"],
           "made_for_kids": config["made_for_kids"], "privacy_status": "private"}
    if e["mode"] == "auto":
        out["publish_at"] = e["slot"]
    return out


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    args = {"plan": 0, "claim": 1, "done": 2, "fail": 2, "payload": 2, "story": 1}
    if not argv or args.get(argv[0]) != len(argv) - 1:
        sys.exit(__doc__)
    cmd, rest = argv[0], argv[1:]
    try:
        data, config = load(), read_json(CONFIG)
        now = dt.datetime.now(dt.timezone.utc)
        out = None
        if cmd == "plan":
            out = plan(data, config, now)
        elif cmd == "claim":
            out = claim(data, config, read_json(rest[0]), now)
        elif cmd == "done":
            done(data, *rest)
        elif cmd == "fail":
            fail(data, *rest)
        elif cmd == "payload":
            out = payload(data, config, read_json(rest[0]), rest[1])
        else:
            out = claimed(data, rest[0])["story"]
        if cmd in ("claim", "done", "fail"):
            save(data)
        print(json.dumps(out if out is not None else {"ok": True}, indent=1, ensure_ascii=False))
    except (Bad, KeyError, TypeError) as e:
        sys.exit(f"state: {type(e).__name__}: {e}")


if __name__ == "__main__":
    main()
