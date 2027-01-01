"""For the automatic jobs: is the member service set up in this repository, and where is its side door?

settings.json holds addresses and ids, never keys, and exists only in the private library. Without it
the jobs stop quietly, so a copy of the library doesn't try to run someone else's service.
"""
import json
import os
import re
from pathlib import Path

path = Path(__file__).resolve().parent / "settings.json"
if path.exists():
    door = json.loads(path.read_text(encoding="utf-8"))["TRANSFER_URL"]
    if not re.fullmatch(r"https://[a-z0-9.-]+", door):
        raise SystemExit("TRANSFER_URL in service/settings.json should look like https://name.example")
    lines = f"ready=true\ntransfer_url={door}\n"
else:
    print("::notice::The member service isn't set up in this repository (no service/settings.json).")
    lines = "ready=false\n"
with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as out:
    out.write(lines)
