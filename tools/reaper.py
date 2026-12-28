"""Deletes the resource groups of this project whose expires-at tag is in the past.

python3 tools/reaper.py            shows what it would do
python3 tools/reaper.py --delete   does it
"""

import json
import subprocess
import sys
from datetime import datetime, timedelta, timezone

PROJECT = "proven-failover"
MAX_HOURS = 24  # no session needs more, so a later date is a typo


def decide(group, now):
    """Returns (decision, reason). Decisions: ignore, keep, delete, problem."""
    tags = {key.lower(): value for key, value in (group.get("tags") or {}).items()}

    if tags.get("project") != PROJECT:
        return "ignore", "not from this project"
    if group.get("managedBy"):
        return "ignore", "belongs to another resource, which deletes it"
    if tags.get("lifetime") == "permanent":
        return "keep", "permanent"
    if "expires-at" not in tags:
        return "problem", "no expires-at tag"

    try:
        expires = datetime.strptime(tags["expires-at"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    except ValueError:
        return "problem", f"cannot read expires-at: {tags['expires-at']}"

    if expires <= now:
        return "delete", f"expired at {tags['expires-at']}"
    if expires > now + timedelta(hours=MAX_HOURS):
        return "problem", f"expires more than {MAX_HOURS} hours from now: {tags['expires-at']}"
    return "keep", f"until {tags['expires-at']}"


def az(*args):
    return subprocess.run(["az", *args], capture_output=True, text=True)


def main():
    delete = "--delete" in sys.argv[1:]
    listing = az("group", "list", "--output", "json")
    if listing.returncode != 0:
        sys.exit(f"cannot list resource groups: {listing.stderr.strip()}")

    failed = False
    deleting = []
    for group in sorted(json.loads(listing.stdout), key=lambda g: g["name"]):
        decision, reason = decide(group, datetime.now(timezone.utc))
        if decision == "ignore":
            continue
        print(f"{decision:8} {group['name']:32} {reason}", flush=True)
        if decision == "problem":
            failed = True
        elif decision == "delete" and delete:
            started = az("group", "delete", "--name", group["name"], "--yes", "--no-wait")
            if started.returncode == 0:
                deleting.append(group["name"])
            else:
                print(f"         {started.stderr.strip()}")
                failed = True

    # All deletions run at the same time. Success means the group is really gone.
    for name in deleting:
        gone = az("group", "wait", "--name", name, "--deleted", "--timeout", "2700")
        exists = az("group", "exists", "--name", name)
        if gone.returncode == 0 and exists.stdout.strip() == "false":
            print(f"deleted  {name}", flush=True)
        else:
            print(f"FAILED   {name} still exists. {gone.stderr.strip()}")
            failed = True

    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
