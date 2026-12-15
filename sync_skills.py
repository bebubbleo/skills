#!/usr/bin/env python3
"""Link agent-kit skills into an agent's skills directory.

Skills in this repo are thin wrappers over capabilities/; the agent
discovers them from its own skills folder, so we symlink (single source
of truth stays in the repo). Refuses to overwrite anything that is not
already a symlink to the same target.

Usage:
  python3 sync_skills.py                    # install all skills
  python3 sync_skills.py x-reader           # install only the named skill(s)
  python3 sync_skills.py --list             # list available / installed
  python3 sync_skills.py --target DIR ...   # install into DIR instead of default
"""

import argparse
import os
import sys

REPO = os.path.dirname(os.path.abspath(__file__))
SKILLS = os.path.join(REPO, "skills")
DEFAULT_TARGET = os.path.expanduser("~/workspace/custom-skills")


def available():
    return sorted(
        name
        for name in os.listdir(SKILLS)
        if os.path.isfile(os.path.join(SKILLS, name, "SKILL.md"))
    )


def is_installed(name, target):
    dst = os.path.join(target, name)
    return os.path.islink(dst) and os.path.realpath(dst) == os.path.realpath(
        os.path.join(SKILLS, name)
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("names", nargs="*", help="skills to install (default: all)")
    parser.add_argument("--list", action="store_true", help="list skills and exit")
    parser.add_argument("--target", default=DEFAULT_TARGET, help="skills directory")
    args = parser.parse_args(argv)

    all_skills = available()
    if args.list:
        for name in all_skills:
            mark = "installed" if is_installed(name, args.target) else "not installed"
            print(f"{name}\t{mark}")
        return 0

    wanted = args.names or all_skills
    unknown = [n for n in wanted if n not in all_skills]
    if unknown:
        print(
            f"unknown skill(s): {', '.join(unknown)}; available: {', '.join(all_skills)}",
            file=sys.stderr,
        )
        return 2

    os.makedirs(args.target, exist_ok=True)
    linked, skipped = [], []
    for name in wanted:
        src = os.path.join(SKILLS, name)
        dst = os.path.join(args.target, name)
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
    sys.exit(main())
