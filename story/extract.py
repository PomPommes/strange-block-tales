#!/usr/bin/env python3
"""python3 story/extract.py solution.md out.json - pull the one JSON object out of the winning solution."""
import json, os, re, sys
import check

FENCE = re.compile(r"^[ \t]*(`{3,}|~{3,})[^\n]*\n(.*?)^[ \t]*\1[ \t]*$", re.M | re.S)


def extract(text):
    blocks = [m.group(2).strip() for m in FENCE.finditer(text)] or [text[text.find("{"):text.rfind("}") + 1]]
    found, errors = [], []
    for block in blocks:
        if not block.startswith("{"):
            continue
        try:
            if len(block.encode()) > check.MAX_BYTES:
                raise ValueError("object is too large")
            found.append(check.DECODER.decode(block))
        except (ValueError, RecursionError) as e:
            errors.append(str(e))
    if len(found) != 1 or errors:
        detail = f"; parse error: {errors[0]}" if errors else ""
        raise check.Bad(f"need exactly one valid JSON object, found {len(found)}{detail}")
    return found[0]


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 2:
        sys.exit("usage: python3 story/extract.py solution.md out.json")
    try:
        with open(argv[0], encoding="utf-8-sig") as f:
            story = extract(f.read().replace("\r\n", "\n"))
        tmp = argv[1] + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(story, f, indent=1, ensure_ascii=False)
        os.replace(tmp, argv[1])
    except (check.Bad, OSError, UnicodeError) as e:
        sys.exit(f"error: {e}")
    print("wrote", argv[1])


if __name__ == "__main__":
    main()
