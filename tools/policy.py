"""Changes policy.json, the list of modules turned off in every ALLiber app, from one issue title.

    module-off <id> [<id> ...]     module-on <id> [<id> ...]

The title comes from the environment (TITLE) and is taken only when all of it has that shape. The app reads the file
whole or not at all, so the result is checked before it is written. The serial only grows: an older copy never wins.
"""
import datetime
import json
import os
import pathlib
import re
import sys

ID = r"[a-z0-9]+(?:[.-][a-z0-9]+)*"  # the app's own rule for a module id
TITLE = re.compile(rf"module-(on|off)((?: {ID}){{1,40}})")
MOST_BYTES = 64 * 1024


def check(policy):
    if not (policy["format"] == 1 and type(policy["serial"]) is int and policy["serial"] >= 0):
        raise ValueError("policy.json has another format")
    for row in policy["withdrawn"]:
        if not re.fullmatch(ID, row["module"]):
            raise ValueError("policy.json names something that is no module")
    return policy


def change(policy, title, now):
    """The new policy, or None when the title is not ours. A name already there (or gone) changes nothing but the serial."""
    asked = TITLE.fullmatch(title)
    if asked is None:
        return None
    names = list(dict.fromkeys(asked[2].split()))
    rows = [row for row in check(policy)["withdrawn"] if asked[1] == "off" or row["module"] not in names]
    if asked[1] == "off":
        there = {row["module"] for row in rows}
        rows += [{"module": name, "since": now} for name in names if name not in there]
    return check({"format": 1, "serial": policy["serial"] + 1, "withdrawn": rows})


def main():
    path = pathlib.Path(sys.argv[1])
    new = change(json.loads(path.read_text("utf-8")), os.environ["TITLE"], datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
    if new is None:
        sys.exit("The title is not a module request.")
    text = json.dumps(new, indent=2, ensure_ascii=False) + "\n"
    if len(text.encode()) > MOST_BYTES:
        sys.exit("The list is too long for the app.")
    path.write_text(text, "utf-8")
    print(", ".join(row["module"] for row in new["withdrawn"]) or "(none)")


if __name__ == "__main__":
    main()
