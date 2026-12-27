"""Checks of the site. Without an argument: the sources. With the built directory:
its links, anchors and pictures. ANY_DOCS_DENYLIST may name a file (kept outside
this public repository) of words that must not appear, one per line."""

import datetime
import os
import pathlib
import re
import sys
from html.parser import HTMLParser
from urllib.parse import unquote, urljoin, urlsplit

# En and em dashes, smart quotes, arrows.
PUNCTUATION = re.compile("[\u2013-\u2015\u2018-\u201f\u2190-\u21ff\u27f0-\u27ff\u2900-\u297f]")
CLAIMS = re.compile(r"\b(stable|production[- ]ready|secure by default)\b", re.I)
CHECKED = re.compile(r"Checked on (\d{4}-\d{2}-\d{2}), against version \S+")
SKIP = {".git", "public", "resources", "__pycache__", "images", "vendor"}
TEXT = {".md", ".html", ".css", ".js", ".toml", ".yml", ".yaml", ".sh", ".py", ".lock", ".conf", ".txt"}


def files(root):
    for path in sorted(root.rglob("*")):
        parts = path.relative_to(root).parts
        if path.is_file() and path.suffix in TEXT and not SKIP.intersection(parts):
            yield path


def words():
    name = os.environ.get("ANY_DOCS_DENYLIST")
    if not name:
        print("check: ANY_DOCS_DENYLIST not set, word search skipped", file=sys.stderr)
        return []
    found = [w.strip().lower() for w in pathlib.Path(name).read_text().splitlines() if w.strip()]
    if not found:
        sys.exit("check: ANY_DOCS_DENYLIST is empty")
    return found


def lines(path, deny):
    """Errors that any file can have. A denied word is never printed."""
    errors = []
    for number, line in enumerate(path.read_text(errors="replace").splitlines(), 1):
        if PUNCTUATION.search(line):
            errors.append(f"{path}:{number}: dash, smart quote or arrow")
        if any(word in line.lower() for word in deny):
            errors.append(f"{path}:{number}: denied word")
    return errors


def comparison(path, text, today):
    errors = []
    found = CHECKED.search(text)
    if not found:
        errors.append(f"{path}: no 'Checked on YYYY-MM-DD, against version X' line")
    else:
        age = (today - datetime.date.fromisoformat(found[1])).days
        if age > 180:
            print(f"warning: {path}: checked {age} days ago", file=sys.stderr)
    table = []
    for number, line in enumerate(text.splitlines() + [""], 1):
        if line.lstrip().startswith("|"):
            table.append((number, line))
            continue
        # The first two lines of a table are its head and separator.
        errors += [f"{path}:{n}: table row without a link" for n, row in table[2:] if "](" not in row]
        table = []
    return errors


def sources(root, deny, today):
    errors = []
    allow = root / "scripts" / "claims-allow.txt"
    allowed = [a for a in allow.read_text().splitlines() if a and not a.startswith("#")] if allow.exists() else []
    for path in files(root):
        errors += lines(path, deny)
        name = path.relative_to(root)
        if name.parts[0] != "docs" and str(name) != "README.md":
            continue
        if path.suffix != ".md":
            continue
        text = path.read_text()
        if name.parts[0] == "docs" and not text.startswith("# "):
            errors.append(f"{path}: the first line is not '# Title'")
        if str(name) == "docs/_index.md" and "```mermaid" in text:
            errors.append(f"{path}: the start page takes no diagram")
        if name.parts[:2] == ("docs", "compare") and name.name != "_index.md":
            errors += comparison(path, text, today)
        for number, line in enumerate(text.splitlines(), 1):
            for phrase in allowed:
                line = re.sub(re.escape(phrase), "", line, flags=re.I)
            if CLAIMS.search(line):
                errors.append(f"{path}:{number}: unsupported claim (see scripts/claims-allow.txt)")
    return errors


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.ids, self.links, self.loads = set(), [], []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        if tag == "a" and attrs.get("href"):
            self.links.append(attrs["href"])
        for key in ("src",) + (("href",) if tag == "link" else ()):
            if key in attrs:
                self.loads.append(attrs[key] or "")


def site(public, deny):
    errors = []
    pages = {p: Page(p.read_text()) for p in sorted(public.rglob("*.html"))}
    if not pages:
        return [f"{public}: no page"]
    for path, page in pages.items():
        errors += lines(path, deny)
        here = "/" + path.relative_to(public).as_posix()
        for link in page.links + page.loads:
            url = urlsplit(link)
            if url.scheme or url.netloc:
                if link in page.loads and url.scheme != "data":
                    errors.append(f"{path}: loads from another host: {link}")
                continue
            target = public / unquote(urlsplit(urljoin(here, link)).path).lstrip("/")
            if target.is_dir():
                target = target / "index.html"
            if not target.is_file():
                errors.append(f"{path}: broken link or missing picture: {link}")
            elif url.fragment and target in pages and unquote(url.fragment) not in pages[target].ids:
                errors.append(f"{path}: broken anchor: {link}")
    return errors


def main(argv):
    deny = words()
    if argv:
        errors = site(pathlib.Path(argv[0]), deny)
    else:
        errors = sources(pathlib.Path("."), deny, datetime.date.today())
    for error in errors:
        print(error, file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
