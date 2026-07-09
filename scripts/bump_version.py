#!/usr/bin/env python3
"""Bump the package version in pyproject.toml and __init__.py."""

from __future__ import annotations

import argparse
import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PYPROJECT = PROJECT_ROOT / "pyproject.toml"
INIT_FILE = PROJECT_ROOT / "src" / "zeptomail" / "__init__.py"

VERSION_RE = re.compile(r'^(\s*version\s*=\s*")([0-9]+\.[0-9]+\.[0-9]+)("\s*)$', re.M)
INIT_VERSION_RE = re.compile(r'^(\s*__version__\s*=\s*")([0-9]+\.[0-9]+\.[0-9]+)("\s*)$', re.M)


def parse_version(version: str) -> tuple[int, int, int]:
    parts = version.split(".")
    if len(parts) != 3:
        raise ValueError(f"Expected semantic version X.Y.Z, got: {version}")
    return tuple(int(part) for part in parts)  # type: ignore[return-value]


def bump_version(version: str, mode: str) -> str:
    major, minor, patch = parse_version(version)
    if mode == "major":
        return f"{major + 1}.0.0"
    if mode == "minor":
        return f"{major}.{minor + 1}.0"
    if mode == "patch":
        return f"{major}.{minor}.{patch + 1}"
    raise ValueError(f"Unknown bump mode: {mode}")


def choose_mode(default: str) -> str:
    prompt = "Bump type (patch/minor/major)"
    if default:
        prompt += f" [{default}]"
    prompt += ": "

    while True:
        choice = input(prompt).strip().lower()
        if not choice:
            choice = default
        if choice in {"patch", "minor", "major"}:
            return choice
        print("Please enter patch, minor, or major.")


def replace_version(content: str, regex: re.Pattern[str], new_version: str, label: str) -> str:
    match = regex.search(content)
    if not match:
        raise ValueError(f"Could not find {label} version to update.")
    def _repl(match_obj: re.Match[str]) -> str:
        return f"{match_obj.group(1)}{new_version}{match_obj.group(3)}"

    return regex.sub(_repl, content, count=1)


def main() -> int:
    parser = argparse.ArgumentParser(description="Bump package version.")
    parser.add_argument(
        "--mode",
        choices=["patch", "minor", "major", "ask"],
        default="ask",
        help="Which part of the version to increment.",
    )
    parser.add_argument(
        "--default",
        choices=["patch", "minor", "major"],
        default="patch",
        help="Default bump when --mode=ask and input is empty.",
    )
    args = parser.parse_args()

    pyproject_text = PYPROJECT.read_text(encoding="utf-8")
    match = VERSION_RE.search(pyproject_text)
    if not match:
        raise SystemExit("Could not locate project version in pyproject.toml")

    current_version = match.group(2)
    mode = args.mode
    if mode == "ask":
        mode = choose_mode(args.default)

    new_version = bump_version(current_version, mode)

    pyproject_updated = replace_version(pyproject_text, VERSION_RE, new_version, "pyproject")
    init_text = INIT_FILE.read_text(encoding="utf-8")
    init_updated = replace_version(init_text, INIT_VERSION_RE, new_version, "__init__")

    PYPROJECT.write_text(pyproject_updated, encoding="utf-8")
    INIT_FILE.write_text(init_updated, encoding="utf-8")

    print(f"Version bumped: {current_version} -> {new_version}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
