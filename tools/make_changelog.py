#!/usr/bin/env python3
"""Copy the notes of new STEPSS releases to the changelog page.

The releases of SPS-L/stepss-java-ui carry the changes of the GUI and
of the Python package, which share one version, and the notes of the engines.
Each version that src/content/docs/resources/changelog.md does not have yet is
added at the top. Versions already there are not touched, so an entry can be
edited by hand. The component tables, checksums, the URAMSES build kit and
every download are left out.

.github/workflows/deploy.yml runs this at each STEPSS release.

Usage: tools/make_changelog.py [releases.json]
Reads the GitHub API, with GITHUB_TOKEN if it is set, or the given file.
"""
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

API = "https://api.github.com/repos/SPS-L/stepss-java-ui/releases?per_page=100"
PAGE = Path(__file__).resolve().parent.parent / "src/content/docs/resources/changelog.md"
FIRST = (4, 7)  # earlier versions that are not on the page were left out on purpose
ENGINES = ("RAMSES", "Helios", "CODEGEN", "DYNGRAPH")

def fetch():
    request = urllib.request.Request(API, headers={
        "Accept": "application/vnd.github+json", "User-Agent": "stepss-docs"})
    if os.environ.get("GITHUB_TOKEN"):
        request.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
    with urllib.request.urlopen(request, timeout=30) as answer:
        return json.load(answer)


def key(version):
    return tuple(int(part) for part in version.split("."))


def for_the_site(text):
    """Escape the dollars that remark-math would pair, and adapt the links."""
    parts = re.split(r"(```.*?```|`[^`\n]*`)", text.replace("\r", ""), flags=re.S)
    for i in range(0, len(parts), 2):
        parts[i] = parts[i].replace("$", r"\$")
        parts[i] = re.sub(r"<?https://stepss\.sps-lab\.org(/[\w/#-]*)>?",
                          r"[stepss.sps-lab.org\1](\1)", parts[i])
        # The engine repositories are private: their links open for nobody else.
        parts[i] = re.sub(r"\[([^\]]+)\]\(https://github\.com/SPS-L/stepss-"
                          r"(?:ramses|helios|codegen|dyngraph)\b[^)]*\)", r"\1",
                          parts[i], flags=re.I)
    return re.sub(r"^#+ (.*)$", r"**\1**", "".join(parts), flags=re.M).strip()


def entry(version, release):
    body = (release["body"] or "").replace("\r", "")
    lines = ["## %s" % version, "", "*%s*" % release["published_at"][:10], ""]
    for heading, title in (("Changes in this release", "STEPSS GUI"),
                           ("Changes in the Python package", "Python package")):
        found = re.search(r"^## %s\n(.*?)(?=^## |\Z)" % heading, body, re.S | re.M)
        items = [for_the_site(item) for item in
                 (re.findall(r"^- (.*)$", found.group(1), re.M) if found else [])
                 if not item.startswith("Merge branch ")]
        if items:
            lines += ["### " + title, ""] + ["- " + item for item in items] + [""]
    for name, text in re.findall(
            r"<summary><b>(.*?)</b>.*?</summary>(.*?)</details>", body, re.S):
        if name.split()[0] in ENGINES:
            lines += ["### " + name.replace(" v", " "), "", for_the_site(text), ""]
    if len(lines) == 4:
        lines += ["No change that affects users.", ""]
    return "\n".join(lines)


def main():
    releases = json.loads(Path(sys.argv[1]).read_text()) if len(sys.argv) > 1 else fetch()
    page = PAGE.read_text(encoding="utf-8")
    present = set(re.findall(r"^## (\d+(?:\.\d+)+)$", page, re.M))
    new = {}
    for release in releases:
        version = release["tag_name"].lstrip("v")
        if release["draft"] or release["prerelease"] or not re.fullmatch(r"\d+(\.\d+)+", version):
            continue
        if key(version) >= FIRST and version not in present:
            new[version] = release
    # Each version goes above the first one that is older than it.
    for version in sorted(new, key=key):
        spot = len(page)
        for heading in re.finditer(r"^## (\d+(?:\.\d+)+)$", page, re.M):
            if key(heading.group(1)) < key(version):
                spot = heading.start()
                break
        page = page[:spot] + entry(version, new[version]) + "\n" + page[spot:]
    PAGE.write_text(page, encoding="utf-8")
    print("added: " + (", ".join(sorted(new, key=key)) or "nothing"))


if __name__ == "__main__":
    main()
