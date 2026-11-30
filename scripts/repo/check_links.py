"""Find broken links to files in the repository (CORE-V1-E0-44 AC4).

Checks, in every tracked text file except frozen history (the dated architecture review and
roadmap versions v1 to v6, which keep the paths they were written with):
- relative Markdown links, [text](path), resolved from the file's folder;
- GitHub links to this repository, .../01scale.com/blob|tree/main/<path>;
- repository paths written out in full, `docs/…`, `scripts/…`, `app/…`, `packages/…`.
A path with a placeholder (<service>, v<N>, *, …) is not checked, nor one listed in
scripts/repo/links-allowed.txt (files a story will create, and old paths kept in a story's history),
each with its reason. Exit 1 when any other link is broken.
Run: npm run links:check
"""
import os
import re
import subprocess
import sys

FROZEN = re.compile(r"^(docs/platform/architecture/reviews/|docs/process/roadmap/v[1-6]/|app/how-its-built/roadmap-v[1-6](-view)?\.tsx?$|"
                    r"scripts/site/roadmap_v[1-6]\.py$|scripts/repo/restructure_e0_(44|57)\.py$|docs/process/id-map\.json$|"
                    r"docs/process/token-ledger\.json$|package-lock\.json$)")
MD_LINK = re.compile(r"\]\(((?!https?:|mailto:|#|/)[^)\s]+)\)")
GITHUB = re.compile(r"github\.com/founder2863/01scale\.com/(?:blob|tree)/main/([^\s\"'`)\]#?]+)")
FULL = re.compile(r"(?<![\w./-])((?:docs|scripts|app|packages)/[\w./\[\]-]+\.(?:md|py|mjs|tsx|ts|json|sql|csv))(?![\w.])")
PLACEHOLDER = re.compile(r"[<>*{}]|v<|\$\{|\.\.\.|…")


def tracked():
    out = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], capture_output=True, text=True, check=True).stdout
    return [p for p in out.split("\n") if p and os.path.isfile(p) and not FROZEN.match(p)]


def main():
    broken = []
    for path in tracked():
        if not path.endswith((".md", ".py", ".mjs", ".ts", ".tsx", ".json")) or path.startswith("node_modules/"):
            continue
        try:
            text = open(path, encoding="utf-8").read()
        except UnicodeDecodeError:
            continue
        base = os.path.dirname(path)
        checks = []
        if path.endswith(".md"):
            checks += [(m.group(1), os.path.normpath(os.path.join(base, m.group(1).split("#")[0]))) for m in MD_LINK.finditer(text)]
        checks += [(m.group(1), m.group(1).rstrip(".,;:")) for m in GITHUB.finditer(text)]
        checks += [(m.group(1), m.group(1).rstrip(".,;:")) for m in FULL.finditer(text)]
        for shown, target in checks:
            if PLACEHOLDER.search(shown) or not target:
                continue
            if not os.path.exists(target):
                line = text[: text.find(shown)].count("\n") + 1
                broken.append(f"{path}:{line}: {shown}")
    allowed = set()
    for line in open(os.path.join(os.path.dirname(__file__), "links-allowed.txt"), encoding="utf-8"):
        if line.strip() and not line.startswith("#"):
            allowed.add(line.split("  #")[0].strip())
    broken = [b for b in broken if b.split(": ", 1)[1] not in allowed]
    for b in sorted(set(broken)):
        print("BROKEN", b)
    print(f"links: {len(set(broken))} broken")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
