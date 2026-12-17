#!/usr/bin/env python3

import argparse
import json
from pathlib import Path


START_MARKER = "<!-- link-status:start -->"
END_MARKER = "<!-- link-status:end -->"


def build_readme_section(status_data):
    summary = status_data["summary"]
    checked_at = status_data["checked_at"].replace("T", " ").split(".")[0]
    return "\n".join([
        "#### Latest check",
        "",
        f"- Checked: `{checked_at} UTC`",
        f"- Working: **{summary.get('working', 0)}**",
        f"- Confirmed broken: **{summary.get('broken', 0)}**",
        f"- Needs manual verification: **{summary.get('uncertain', 0)}**",
        "",
        "Links that need attention are marked with ⚠ on the site. "
        "[Open the full status log](docs/link-status.json).",
    ])


def main():
    parser = argparse.ArgumentParser(description="Update the generated link-status section in README.md.")
    parser.add_argument("status_json", type=Path)
    parser.add_argument("readme", type=Path)
    args = parser.parse_args()

    status_data = json.loads(args.status_json.read_text(encoding="utf-8"))
    readme = args.readme.read_text(encoding="utf-8")
    start = readme.find(START_MARKER)
    end = readme.find(END_MARKER)

    if start < 0 or end < 0 or end < start:
        raise SystemExit(f"README must contain {START_MARKER} and {END_MARKER}.")

    section = build_readme_section(status_data)
    updated = (
        readme[:start + len(START_MARKER)]
        + "\n"
        + section
        + "\n"
        + readme[end:]
    )
    args.readme.write_text(updated, encoding="utf-8")


if __name__ == "__main__":
    main()
