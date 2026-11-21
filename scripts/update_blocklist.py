"""Regenerate blocklist.txt = curated domains (from README) + upstream sources."""
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
OUT = ROOT / "blocklist.txt"

SOURCES = [
    "https://raw.githubusercontent.com/x0uid/SpotifyAdBlock/master/hosts",
]

DOMAIN_RE = re.compile(r"^[a-z0-9][a-z0-9._-]*\.[a-z]{2,}$")


def domains_from(text):
    out = set()
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip().lower()
        if line.startswith("||") and line.endswith("^"):
            line = line[2:-1]
        elif line.startswith(("0.0.0.0", "127.0.0.1")):
            parts = line.split()
            line = parts[1] if len(parts) > 1 else ""
        if DOMAIN_RE.match(line) and line not in ("localhost", "localhost.localdomain"):
            out.add(line)
    return out


def fetch(url):
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            return r.read().decode("utf-8", "replace")
    except Exception as e:
        print(f"warn: {url} failed: {e}")
        return ""


readme = README.read_text(encoding="utf-8")
m = re.search(r"<!-- BLOCKLIST:START -->\s*```(.*?)```\s*<!-- BLOCKLIST:END -->", readme, re.S)
if not m:
    raise SystemExit("blocklist markers not found in README.md")
curated = domains_from(m.group(1))

upstream = set()
for src in SOURCES:
    upstream |= domains_from(fetch(src))

domains = sorted(curated | upstream)
OUT.write_text("# Spotify Ads DNS Blocklist\n# Auto-generated: curated list + upstream sources. Do not edit by hand.\n" + "\n".join(domains) + "\n", encoding="utf-8")
print(f"{len(curated)} curated + {len(upstream)} upstream -> {len(domains)} total in blocklist.txt")
