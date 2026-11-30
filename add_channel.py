"""
Add a YouTube channel to YOUTUBE_CHANNELS in brief.py.

Run by .github/workflows/add-channel.yml when the "Add" button on the
Channel spotlight opens an "Add channel" issue. Reads CHANNEL_NAME and
CHANNEL_ID (or ISSUE_TITLE / ISSUE_BODY) from the environment, never
from shell interpolation.
Exit codes: 0 added, 2 already followed, 1 invalid input.
"""

import os
import re
import sys

FILE = "brief.py"
ID_RE = re.compile(r"^UC[A-Za-z0-9_-]{22}$")


def main():
    title, body = os.getenv("ISSUE_TITLE", ""), os.getenv("ISSUE_BODY", "")
    m = re.search(r"UC[A-Za-z0-9_-]{22}", body)
    cid = os.getenv("CHANNEL_ID") or (m.group(0) if m else "")
    name = os.getenv("CHANNEL_NAME") or title.split(":", 1)[-1]
    cid, name = cid.strip(), name.strip()
    name = re.sub(r'["\\\n\r]', "", name)[:80].strip()
    if not ID_RE.match(cid) or not name:
        print(f"Invalid channel: name={name!r} id={cid!r}")
        return 1

    src = open(FILE, encoding="utf-8").read()
    start = src.index("YOUTUBE_CHANNELS = {")
    end = src.index("\n}", start)
    block = src[start:end]
    if cid in block:
        print(f"{cid} is already followed")
        return 2
    line = f'    "{name}": "{cid}",'
    src = src[:end] + "\n" + line + src[end:]
    open(FILE, "w", encoding="utf-8").write(src)
    print(f"Added {line.strip()}")
    out = os.getenv("GITHUB_OUTPUT")
    if out:
        with open(out, "a", encoding="utf-8") as f:
            f.write(f"name={name}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
