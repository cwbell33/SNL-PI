"""Get a cloud session ready: install requirements.txt and tell the assistant what's missing.

Runs when a Claude Code session starts (the SessionStart hook in .claude/settings.json). It does
nothing on a member's own computer; it acts only in Claude Code on the web or in the phone app,
where CLAUDE_CODE_REMOTE is "true". What it prints is shown to the assistant at the start.
Standard library only, and it never fails the session: a problem becomes a line of text.
"""
import importlib.util
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REQUIREMENTS = ROOT / "requirements.txt"

# Printed for the assistant in every cloud session.
NOTE = """\
This is a cloud session (Claude Code on the web or the phone app). Before working:
- The ignored raw/ folders are empty here. Rebuild only small inputs with the folder's fetch
  script, and only if this environment allows outside websites.
- The big models (the full-day model, Ballard Link cases) need about 1 GB of inputs that aren't
  public. The owner keeps them in a private repository, cwbell33/SNL-PI-data; its README says how
  to restore them here. Without access to it, don't rerun those models: say so. Their long steps
  take more than the 10 minutes one command may wait, so run them in the background and keep
  checking; a session left idle pauses and can lose a running job. Never rebuild the r5py travel
  times in the cloud (hours, and more memory than these machines have).
- Each model's README says where it stands and what comes next. Read it before changing the model.
- To send work for review, push the branch and ask the person to click Create PR. Only the owner
  or a code owner merges, on GitHub itself.
- No secrets in files. Keys live in the cloud environment's settings: as an environment variable
  (CTPP_API_KEY, which the CTPP scripts read), or as a network secret that is added to requests
  on their way out and never enters the session. Never print a key."""


def requirements(path=REQUIREMENTS):
    """Package names in requirements.txt, without comments or version markers."""
    names = []
    for line in path.read_text(encoding="utf-8").splitlines():
        name = line.split("#", 1)[0].strip()
        for mark in "<>=!~[; ":
            name = name.split(mark, 1)[0]
        if name:
            names.append(name)
    return names


def missing(names):
    """Packages that can't be imported yet (the import name is the package name for all of ours)."""
    return [name for name in names if importlib.util.find_spec(name.replace("-", "_")) is None]


def install(path=REQUIREMENTS):
    """pip install -r requirements.txt. Returns an error line, or '' on success."""
    try:
        done = subprocess.run([sys.executable, "-m", "pip", "install", "--quiet",
                               "--disable-pip-version-check", "-r", str(path)],
                              capture_output=True, text=True, timeout=600)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return f"could not run pip ({exc})"
    if done.returncode:
        last = (done.stderr or done.stdout).strip().splitlines()[-1:] or ["no message"]
        return f"pip failed: {last[0]}"
    return ""


def main(env=None, run_install=install):
    env = os.environ if env is None else env
    if env.get("CLAUDE_CODE_REMOTE") != "true":
        return 0
    lines = [NOTE]
    try:
        names = requirements()
    except OSError as exc:
        names, lines = [], lines + [f"- requirements.txt could not be read ({exc})."]
    todo = missing(names)
    if todo:
        problem = run_install()
        still = missing(todo)
        if problem or still:
            lines.append(f"- Python packages not installed: {', '.join(still or todo)} ({problem or 'unknown'}). "
                         "Scripts that need them won't run; the checker and tests still do.")
        else:
            lines.append(f"- Installed Python packages: {', '.join(todo)}.")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
