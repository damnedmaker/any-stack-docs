"""Checks of the site. Without an argument: the sources. With the built directory:
its links, anchors and pictures, and the
weight of the start page and its animation. ANY_DOCS_DENYLIST may name a file (kept outside
this public repository) of words that must not appear, one per line."""

import datetime
import gzip
import os
import pathlib
import re
import sys
import tomllib
from html.parser import HTMLParser
from urllib.parse import unquote, urljoin, urlsplit

# The site's own host: an absolute address of it is checked like a relative one.
CONFIG = pathlib.Path(__file__).resolve().parent.parent / "hugo.toml"
HOST = urlsplit(tomllib.loads(CONFIG.read_text())["baseURL"]).netloc

# En and em dashes, smart quotes, arrows.
PUNCTUATION = re.compile("[\u2013-\u2015\u2018-\u201f\u2190-\u21ff\u27f0-\u27ff\u2900-\u297f]")
# What could make a stylesheet or script fetch from another host.
REMOTE = re.compile(r"(https?:|[\"'(]//\w|@import)")
# A claim may be wrapped onto the next line.
CLAIMS = re.compile(r"\b(stable|production[-\s]+ready|secure\s+by\s+default)\b", re.I)
# Markdown: the address of a link or picture, and the code that holds none.
LINK = re.compile(r"\]\(([^)\s]+)\)")
CODE = re.compile(r"^(```|~~~).*?^\1|`[^`\n]+`", re.M | re.S)
# A relative link with a title: the Markdown copy of a page would keep it relative.
TITLED = re.compile(r"""\]\(\s*(?![a-z][a-z0-9+.-]*:|#)[^)\s]+\s+["'(]""", re.I)
CHECKED = re.compile(r"Checked on (\d{4}-\d{2}-\d{2}), against version \S+")
# The first line of a block that ends a table.
BLOCK = re.compile(r"\s*($|#|>|```|~~~|[-*+] |\d+\. )")
DELIMITER = re.compile(r"\s*\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)*\|?\s*")
SKIP = {".git", "public", "resources", "__pycache__", "images", "vendor", "demo"}
TEXT = {".md", ".html", ".css", ".js", ".toml", ".yml", ".yaml", ".sh", ".py", ".lock", ".txt"}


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


def lines(path, deny, punctuation=True):
    """Errors that any file can have. A denied word is never printed."""
    errors = []
    for number, line in enumerate(path.read_text(errors="replace").splitlines(), 1):
        if punctuation and PUNCTUATION.search(line):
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
        try:
            age = (today - datetime.date.fromisoformat(found[1])).days
        except ValueError:
            errors.append(f"{path}: {found[1]} is not a date")
        else:
            if age < 0:
                errors.append(f"{path}: checked date {found[1]} is in the future")
            elif age > 180:
                print(f"warning: {path}: checked {age} days ago", file=sys.stderr)
    # A table is what follows a delimiter line, with or without a leading pipe.
    table = False
    for number, line in enumerate(text.splitlines(), 1):
        if BLOCK.match(line):
            table = False
        elif table and "](" not in line:
            errors.append(f"{path}:{number}: table row without a link")
        elif "|" in line and DELIMITER.fullmatch(line):
            table = True
    return errors


def claims(path, text, allowed):
    text = re.sub(r"(?m)^[ \t]*>[ \t]?", "", text)  # quote markers
    for phrase in allowed:
        pattern = r"\s+".join(map(re.escape, phrase.split()))
        text = re.sub(pattern, lambda m: "\n" * m[0].count("\n"), text, flags=re.I)
    return [
        f"{path}:{text.count(chr(10), 0, m.start()) + 1}: unsupported claim (see scripts/claims-allow.txt)"
        for m in CLAIMS.finditer(text)
    ]


def duplicates(path):
    """One picture at two commits would be served as whichever was fetched last."""
    seen, errors = set(), []
    for line in path.read_text().splitlines():
        parts = line.split()
        if len(parts) == 3 and not line.startswith("#"):
            name = (parts[0], parts[2])
            if name in seen:
                errors.append(f"{path}: listed twice: {parts[0]} {parts[2]}")
            seen.add(name)
    return errors


def sources(root, deny, today):
    errors = []
    allow = root / "scripts" / "claims-allow.txt"
    allowed = [a for a in allow.read_text().splitlines() if a and not a.startswith("#")] if allow.exists() else []
    lock = root / "images.lock"
    if lock.exists():
        errors += duplicates(lock)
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
        errors += claims(path, text, allowed)
        if name.parts[0] == "docs" and TITLED.search(CODE.sub("", text)):
            errors.append(f"{path}: a relative link takes no title")
    return errors


def own(link):
    """The link as a site path when it names the site's own host."""
    url = urlsplit(link)
    if url.netloc != HOST or url.scheme not in ("", "http", "https"):
        return link
    return url._replace(scheme="", netloc="", path=url.path or "/").geturl()


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.ids, self.links, self.loads = set(), [], []
        self.feed(text)
        self.links, self.loads = [own(x) for x in self.links], [own(x) for x in self.loads]

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        if tag == "a" and attrs.get("href"):
            self.links.append(attrs["href"])
        for key in ("src",) + (("href",) if tag == "link" else ()):
            if key in attrs:
                self.loads.append(attrs[key] or "")


def local(public, page, link):
    """The site path a tag of this page names, or "" for another host."""
    url = urlsplit(urljoin("/" + page.relative_to(public).as_posix(), link))
    return "" if url.scheme or url.netloc else unquote(url.path)


def start_page(public, pages):
    """Only the start page animates, and it stays light. Sizes are uncompressed
    except for the script's own limit."""
    errors = []
    start = public / "index.html"
    for path, page in pages.items():
        if path != start and "/hero.js" in [local(public, path, load) for load in page.loads]:
            errors.append(f"{path}: only the start page takes the animation")
    script = public / "hero.js"
    if script.is_file() and len(gzip.compress(script.read_bytes())) > 5000:
        errors.append(f"{script}: more than 5 kB gzipped")
    if start in pages:
        weight = start.stat().st_size
        for load in (local(public, start, link) for link in pages[start].loads):
            if "mermaid" in load:
                errors.append(f"{start}: the start page takes no diagram script")
            target = public / load.lstrip("/")
            if load and not load.startswith("/images/") and target.is_file():
                weight += target.stat().st_size
                # A stylesheet or script could fetch what no tag names.
                if REMOTE.search(target.read_text(errors="replace")):
                    errors.append(f"{target}: refers to another host")
        if weight > 100_000:
            errors.append(f"{start}: more than 100 kB without pictures")
    return errors


def markdown(public, pages, deny):
    """Every page has its Markdown file, llms.txt lists them all, and the links
    of both lead somewhere."""
    errors = []
    llms = public / "llms.txt"
    listed = set()
    sources = {p.with_suffix(".md") for p in pages if p.name == "index.html"}
    sources = {p for p in sources if not p.is_relative_to(public / "demo")}
    errors += [f"{p}: missing" for p in sorted(sources | {llms}) if not p.is_file()]
    for path in sorted(p for p in sources | {llms} if p.is_file()):
        errors += lines(path, deny)
        text = CODE.sub("", path.read_text())
        for link in (own(x) for x in LINK.findall(text)):
            url = urlsplit(link)
            if url.scheme or url.netloc:
                continue
            here = "/" + path.relative_to(public).as_posix()
            target = public / unquote(urlsplit(urljoin(here, link)).path).lstrip("/")
            if target.is_dir():
                target = target / "index.html"
            if path == llms:
                listed.add(target)
            html = pages.get(target.with_suffix(".html"))
            if not target.is_file():
                errors.append(f"{path}: broken link: {link}")
            elif url.fragment and html and unquote(url.fragment) not in html.ids:
                errors.append(f"{path}: broken anchor: {link}")
    if llms.is_file():
        errors += [f"{llms}: does not list {p}" for p in sorted(sources - listed)]
    return errors


def site(public, deny):
    errors = []
    pages = {p: Page(p.read_text()) for p in sorted(public.rglob("*.html"))}
    if not pages:
        return [f"{public}: no page"]
    # Pictures with text in them: the denied words only.
    for path in sorted(public.rglob("*.svg")):
        errors += lines(path, deny, punctuation=False)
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
    # The review page is another project's, and no tag names what its files fetch.
    for path in sorted(public.glob("demo/**/*")):
        if path.suffix in (".css", ".js") and REMOTE.search(path.read_text(errors="replace")):
            errors.append(f"{path}: refers to another host")
    return errors + markdown(public, pages, deny) + start_page(public, pages)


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
