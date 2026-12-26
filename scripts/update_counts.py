"""Refresh the live numbers in README.md, which sit between <!--n:name--> and <!--/n-->.

Run: python scripts/update_counts.py   (needs the `gh` CLI, logged in)
"""

from __future__ import annotations

import json
import re
import subprocess
import time
from collections import Counter
from pathlib import Path

USER = "itzzdev09"
README = Path(__file__).resolve().parent.parent / "README.md"


def gh(*args: str) -> dict:
    for wait in (30, 60, 120, 0):  # back off on GitHub's secondary rate limit
        r = subprocess.run(["gh", "api", *args], capture_output=True)
        if r.returncode == 0:
            return json.loads(r.stdout)
        if wait:
            time.sleep(wait)
    raise RuntimeError(f"gh api {args[0]} failed: {r.stderr[:300]!r}")


def merged_by_repo() -> Counter:
    counts: Counter = Counter()
    for page in range(1, 11):  # search returns at most 1,000 results
        items = gh(f"search/issues?q=is:pr+author:{USER}+is:merged+-user:{USER}&per_page=100&page={page}")["items"]
        counts.update(i["repository_url"].split("/repos/")[1] for i in items)
        if len(items) < 100:
            break
    return counts


def stars(repos: list[str]) -> dict[str, int]:
    out = {}
    for start in range(0, len(repos), 50):
        part = repos[start:start + 50]
        fields = "".join('r{}:repository(owner:"{}",name:"{}"){{stargazerCount}}'.format(i, *r.split("/"))
                         for i, r in enumerate(part))
        data = gh("graphql", "-f", f"query={{{fields}}}")["data"]
        out.update({r: data[f"r{i}"]["stargazerCount"] for i, r in enumerate(part)})
    return out


def main() -> None:
    counts = merged_by_repo()
    star = stars(sorted(counts))
    big = [r for r in counts if star[r] >= 1000]
    numbers = {
        "merged": sum(counts[r] for r in big),
        "projects": len(big),
        "fsspec": counts["fsspec/filesystem_spec"],
        "reviewed": gh(f"search/issues?q=is:pr+reviewed-by:{USER}+-author:{USER}&per_page=1")["total_count"],
    }
    text = README.read_text(encoding="utf-8")
    for name, n in numbers.items():
        text, hits = re.subn(rf"(<!--n:{name}-->).*?(<!--/n-->)", rf"\g<1>{n:,}\g<2>", text)
        if not hits:
            raise SystemExit(f"README.md has no marker for {name}")
    README.write_text(text, encoding="utf-8", newline="\n")
    print(numbers)


if __name__ == "__main__":
    main()
