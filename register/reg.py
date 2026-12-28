#!/usr/bin/env python3
"""Job register for AI agents. Standard library only.

  reg.py add  ID "next step"           create a job
  reg.py open                          list open jobs, one line each
  reg.py show ID                       print one job in full
  reg.py fact ID "what" "source"       record a change before reporting it
  reg.py next ID "next step"           replace the next step
  reg.py done ID "result"              close a job

Every command takes a file lock, so several agents can write at once.
"""

import fcntl
import json
import os
import pathlib
import sys
import tempfile
import time

DEFAULT = pathlib.Path.home() / "workspace" / "work" / "register.json"
STORE = pathlib.Path(os.environ.get("AGENT_REGISTER_PATH", DEFAULT))
ARGS = {"open": 0, "show": 1, "add": 2, "fact": 3, "next": 2, "done": 2}


def now():
    return time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime())


def load():
    return json.loads(STORE.read_text(encoding="utf-8")) if STORE.exists() else {}


def save(jobs):
    fd, tmp = tempfile.mkstemp(dir=STORE.parent, prefix=".reg-")
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        json.dump(jobs, fh, indent=1, ensure_ascii=False)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, STORE)


def run(cmd, args, jobs):
    """Return (text to print, whether to save)."""
    if cmd == "open":
        lines = [f"{i}: {j['next'][:100]}" for i, j in sorted(jobs.items()) if not j["closed"]]
        return "\n".join(lines) or "(no open jobs)", False
    job_id = args[0]
    if cmd == "add":
        if job_id in jobs:
            sys.exit(f"job {job_id} already exists")
        jobs[job_id] = {"created": now(), "closed": None, "next": args[1], "facts": []}
        return f"ok add {job_id}", True
    if job_id not in jobs:
        sys.exit(f"no job {job_id}")
    job = jobs[job_id]
    if cmd == "show":
        return json.dumps(job, indent=1, ensure_ascii=False), False
    if cmd == "next":
        job["next"] = args[1]
    elif cmd == "fact":
        job["facts"].append({"time": now(), "fact": args[1], "source": args[2]})
    elif cmd == "done":
        job["closed"] = now()
        job["facts"].append({"time": now(), "fact": "Closed: " + args[1], "source": "done"})
    return f"ok {cmd} {job_id}", True


def main(argv):
    if not argv or argv[0] not in ARGS or len(argv) - 1 != ARGS[argv[0]]:
        sys.exit(__doc__)
    STORE.parent.mkdir(parents=True, exist_ok=True)
    with open(STORE.with_suffix(".lock"), "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        jobs = load()
        text, changed = run(argv[0], argv[1:], jobs)
        if changed:
            save(jobs)
    print(text)


if __name__ == "__main__":
    main(sys.argv[1:])
