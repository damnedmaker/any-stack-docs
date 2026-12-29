import datetime
import pathlib
import random
import tempfile
import unittest

import check

TODAY = datetime.date(2026, 12, 27)
GOOD = "# K\n\nChecked on 2026-12-01, against version 1.0\n\n| a | b |\n|---|---|\n| x | [s](https://example.com) |\n"


class Checks(unittest.TestCase):
    def tree(self, files):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = pathlib.Path(tmp.name)
        for name, text in files.items():
            (root / name).parent.mkdir(parents=True, exist_ok=True)
            (root / name).write_text(text)
        return root

    def source(self, name, text, deny=()):
        root = self.tree({name: text, "scripts/claims-allow.txt": "stable release\n"})
        return "\n".join(check.sources(root, list(deny), TODAY))

    def test_good_sources_pass(self):
        self.assertEqual(self.source("docs/compare/k.md", GOOD), "")
        self.assertEqual(self.source("docs/a.md", "# A\n\nThe newest stable release.\n"), "")

    def test_bad_sources_fail(self):
        cases = {
            "dash": ("docs/a.md", "# A\n\na \u2014 b\n"),
            "arrow": ("layouts/a.html", "a \u2192 b\n"),
            "first line": ("docs/a.md", "text\n"),
            "no diagram": ("docs/_index.md", "# A\n\n```mermaid\n```\n"),
            "unsupported claim": ("docs/a.md", "# A\n\nIt is production-ready.\n"),
            "Checked on": ("docs/compare/k.md", "# K\n"),
            "row without a link": ("docs/compare/k.md", GOOD + "| y | none |\n"),
            "k.md:11: table row without a link": ("docs/compare/k.md", GOOD + "\na | b\n--|--\ny | none\n"),
            "in the future": ("docs/compare/k.md", GOOD.replace("2026-12-01", "2027-01-01")),
            "is not a date": ("docs/compare/k.md", GOOD.replace("2026-12-01", "2026-13-01")),
            "a.md:3: unsupported": ("docs/a.md", "# A\n\nIt is secure by\n> default.\n"),
            "takes no title": ("docs/a.md", '# A\n\n[b](b.md "B")\n'),
            "listed twice": ("images.lock", "r abc a.png\nr def a.png\n"),
        }
        for message, (name, text) in cases.items():
            with self.subTest(message):
                self.assertIn(message, self.source(name, text))

    def test_titles_that_pass(self):
        text = '# A\n\n[x](https://example.com "X") [b](b.md) `[c](c.md "C")`\n'
        self.assertEqual(self.source("docs/a.md", text), "")

    def test_denied_word_fails_and_is_not_printed(self):
        errors = self.source("docs/a.md", "# A\n\nHidden-Word here\n", deny=["hidden-word"])
        self.assertIn("denied word", errors)
        self.assertNotIn("hidden-word", errors.lower().replace(tempfile.gettempdir(), ""))

    def built(self, files):
        """A built site: the Markdown files and llms.txt that its pages need."""
        pages = [n[: -len(".html")] + ".md" for n in files if n.endswith("index.html") and not n.startswith("demo/")]
        llms = "".join(f"[p](/{n})\n" for n in pages)
        return self.tree({**dict.fromkeys(pages, ""), "llms.txt": llms, **files})

    def test_markdown(self):
        files = {"index.html": "", "b/index.html": '<h2 id="t">t</h2>'}
        own = f"https://{check.HOST}"
        ok = f"[b]({own}/b/index.md#t) [x](https://example.com)\n\n```\n[c](/none)\n```\n"
        self.assertEqual(check.site(self.built({**files, "index.md": ok}), []), [])
        for message, extra in {
            "index.md: broken link: /none": {"index.md": "[n](/none)"},
            "index.md: broken anchor": {"index.md": f"[n]({own}/b/index.md#none)"},
            "llms.txt: broken link": {"llms.txt": "[i](/index.md) [b](/b/index.md) [n](/none.md)"},
            "does not list": {"llms.txt": "[i](/index.md)"},
        }.items():
            with self.subTest(message):
                self.assertIn(message, "\n".join(check.site(self.built({**files, **extra}), [])))
        errors = "\n".join(check.site(self.tree({"index.html": ""}), []))
        self.assertIn("index.md: missing", errors)
        self.assertIn("llms.txt: missing", errors)

    def test_denied_word_in_a_picture(self):
        public = self.built({"index.html": "", "a.svg": "<text>Hidden-Word \u2192</text>"})
        errors = check.site(public, ["hidden-word"])
        self.assertEqual(len(errors), 1)
        self.assertIn("a.svg:1: denied word", errors[0])

    def test_old_comparison_only_warns(self):
        self.assertEqual(self.source("docs/compare/k.md", GOOD.replace("2026-12-01", "2020-01-01")), "")

    def test_site(self):
        ok = '<a href="/b/#t">b</a> <a href="https://example.com">x</a>'
        self.assertEqual(check.site(self.built({"index.html": ok, "b/index.html": '<h2 id="t">t</h2>'}), []), [])
        own = f"https://{check.HOST}"
        absolute = f'<a href="{own}">s</a> <a href="{own}/b/#t">b</a>'
        self.assertEqual(check.site(self.built({"index.html": absolute, "b/index.html": '<h2 id="t">t</h2>'}), []), [])
        for message, html in {
            "broken link": '<a href="/missing/">m</a>',
            "broken link or missing picture: /gone/": f'<a href="{own}/gone/">g</a>',
            "broken anchor": '<a href="#none">n</a>',
            "missing picture": '<img src="/images/none.png">',
            "another host": '<img src="https://example.com/a.png">',
        }.items():
            with self.subTest(message):
                self.assertIn(message, "\n".join(check.site(self.built({"index.html": html}), [])))

    def test_review_page_files(self):
        ok = {"index.html": "", "demo/static/app.css": 'a { src: url("f.woff2") }', "demo/static/a.js": "// x"}
        self.assertEqual(check.site(self.built(ok), []), [])
        for name, text in {
            "demo/static/app.css": "a { background: url(//example.com/a.png) }",
            "demo/static/a.js": 'fetch("https://example.com")',
        }.items():
            with self.subTest(name):
                errors = check.site(self.built({**ok, name: text}), [])
                self.assertIn(f"{name}: refers to another host", "\n".join(errors))

    def test_start_page(self):
        script = '<script src="/hero.js"></script>'
        self.assertEqual(check.site(self.built({"index.html": script, "hero.js": "// x"}), []), [])
        noise = random.Random(0).randbytes(6000).hex()
        for message, files in {
            "only the start page": {"index.html": "", "a/index.html": script, "hero.js": ""},
            "a/index.html: only the start page": {"index.html": "", "a/index.html": '<script src="../hero.js"></script>', "hero.js": ""},
            "b/index.html: only the start page": {"index.html": "", "b/index.html": '<script src="/hero.js?v=1"></script>', "hero.js": ""},
            "hero.js: refers to another host": {"index.html": '<script src="hero.js?v=1"></script>', "hero.js": 'fetch("//example.com")'},
            "5 kB": {"index.html": script, "hero.js": noise},
            "no diagram": {"index.html": '<script src="/mermaid.js"></script>', "mermaid.js": ""},
            "another host": {"index.html": script, "hero.js": 'fetch("https://example.com")'},
            "100 kB": {"index.html": "x" * 100_001},
        }.items():
            with self.subTest(message):
                self.assertIn(message, "\n".join(check.site(self.built(files), [])))


if __name__ == "__main__":
    unittest.main()
