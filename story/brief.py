#!/usr/bin/env python3
"""python3 story/brief.py [--history story/history.json] [--date YYYY-MM-DD] > task.md"""
import argparse, datetime, os, sys
import check

HERE = os.path.dirname(os.path.abspath(__file__))
LISTED = max(check.VARIETY_WINDOWS.values())


def history_text(episodes):
    if not episodes:
        return "No episodes yet: nothing is off limits."
    out = ["### Past episodes (oldest first). Do not retell any of these plots, even with new names or a new rule.", ""]
    for e in episodes[-LISTED:]:
        labels = ", ".join(f"{k}={e['variety'][k]}" for k in check.VARIETY_KEYS)
        out.append(f"- \"{e['title']}\": {e['description']} [{labels}]")
    out += ["", "### Off limits this time (the checker rejects these, also close spellings, plurals and shared main words)", ""]
    for key, window in check.VARIETY_WINDOWS.items():
        used = dict.fromkeys(e["variety"][key] for e in episodes[-window:])
        out.append(f"- variety.{key}: {', '.join(used)}")
    names = dict.fromkeys(c["id"] for e in episodes[-check.NARRATOR_NAME_WINDOW:] for c in e["cast"] if c["role"] == "narrator")
    out.append(f"- narrator name (cast id): {', '.join(names)}")
    for e in episodes[-check.OPENING_WINDOW:]:
        out.append(f"- an opening line starting like: \"{' '.join(e['narration'][0].split()[:check.OPENING_WORDS])} ...\"")
    out += ["", "### Last episode's cast",
            "At least half of your cast must differ from EVERY one of these in at least two of: hair, top, accessory, "
            "hair_color, top_color (colours must be clearly different to count).", ""]
    for c in episodes[-1]["cast"]:
        out.append(f"- hair={c['hair']}, hair_color={c['hair_color']}, top={c['top']}, top_color={c['top_color']}, accessory={c['accessory']}")
    return "\n".join(out)


def fill(episodes, date):
    with open(os.path.join(HERE, "brief.md"), encoding="utf-8") as f:
        template = f.read()
    # DATE first, so text from history is never treated as a placeholder
    return template.replace("{{DATE}}", date).replace("{{HISTORY}}", history_text(episodes))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--history", default=os.path.join(HERE, "history.json"))
    ap.add_argument("--date", default=datetime.date.today().isoformat())
    args = ap.parse_args(argv)
    try:
        date = datetime.date.fromisoformat(args.date).isoformat()
        sys.stdout.write(fill(check.load_history(args.history), date))
    except (check.Bad, OSError, ValueError) as e:
        sys.exit(f"error: {e}")


if __name__ == "__main__":
    main()
