#!/usr/bin/env python3

import argparse
import json
from pathlib import Path


START_MARKER = "<!-- link-status:start -->"
END_MARKER = "<!-- link-status:end -->"


def describe_result(detail):
    if detail.startswith("<urlopen error"):
        lowered = detail.lower()
        if "ssl" in lowered or "certificate" in lowered:
            return "TLS/network error"
        if "timed out" in lowered:
            return "Timeout"
        if "getaddrinfo" in lowered:
            return "DNS error"
        return "Network error"
    return detail


def build_readme_section(status_data):
    summary = status_data["summary"]
    checked_at = status_data["checked_at"].replace("T", " ").split(".")[0]
    lines = [
        "#### Latest check",
        "",
        f"- Checked: `{checked_at} UTC`",
        f"- Working: **{summary.get('working', 0)}**",
        f"- Confirmed broken: **{summary.get('broken', 0)}**",
        f"- Needs manual verification: **{summary.get('uncertain', 0)}**",
    ]

    needs_checking = sorted(
        (
            (url, details)
            for url, details in status_data.get("links", {}).items()
            if details.get("status") in {"broken", "uncertain"}
        ),
        key=lambda item: (item[1].get("status") != "broken", item[0]),
    )
    if not needs_checking:
        lines.extend(["", "No links currently need checking."])
    else:
        lines.extend(["", "Links to check manually (automated checks can be blocked):"])
        for url, details in needs_checking:
            pages = ", ".join(details.get("pages", []))
            state = "BROKEN" if details["status"] == "broken" else "CHECK"
            detail = describe_result(details.get("detail", "unknown response"))
            lines.append(f"- **{state}** [{url}]({url}) — `{detail}` — {pages}")

    return "\n".join(lines)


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
