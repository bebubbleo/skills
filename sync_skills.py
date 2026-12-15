#!/usr/bin/env python3
"""Link agent-kit skills into an agent's skills directory.

Skills in this repo are thin wrappers over capabilities/; the agent
discovers them from its own skills folder, so we symlink (single source
of truth stays in the repo). Refuses to overwrite anything that is not
already a symlink to the same target.

Usage: python3 sync_skills.py [target_dir]   # default ~/workspace/custom-skills
"""

import os
import sys

REPO = os.path.dirname(os.path.abspath(__file__))
SKILLS = os.path.join(REPO, "skills")
DEFAULT_TARGET = os.path.expanduser("~/workspace/custom-skills")


def main(argv=None):
    target = argv[1] if argv and len(argv) > 1 else DEFAULT_TARGET
    os.makedirs(target, exist_ok=True)
    linked, skipped = [], []
    for name in sorted(os.listdir(SKILLS)):
        src = os.path.join(SKILLS, name)
        if not os.path.isfile(os.path.join(src, "SKILL.md")):
            continue
        dst = os.path.join(target, name)
        if os.path.islink(dst):
            if os.path.realpath(dst) == os.path.realpath(src):
                linked.append(f"{name} (already linked)")
                continue
            os.unlink(dst)
        elif os.path.exists(dst):
            skipped.append(f"{name} (exists and is not a symlink, left alone)")
            continue
        os.symlink(src, dst)
        linked.append(name)
    for line in linked:
        print(f"linked: {line}")
    for line in skipped:
        print(f"skipped: {line}", file=sys.stderr)
    return 1 if skipped else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
