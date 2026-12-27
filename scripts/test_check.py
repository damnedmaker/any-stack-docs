import datetime
import pathlib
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
        }
        for message, (name, text) in cases.items():
            with self.subTest(message):
                self.assertIn(message, self.source(name, text))

    def test_denied_word_fails_and_is_not_printed(self):
        errors = self.source("docs/a.md", "# A\n\nHidden-Word here\n", deny=["hidden-word"])
        self.assertIn("denied word", errors)
        self.assertNotIn("hidden-word", errors.lower().replace(tempfile.gettempdir(), ""))

    def test_old_comparison_only_warns(self):
        self.assertEqual(self.source("docs/compare/k.md", GOOD.replace("2026-12-01", "2020-01-01")), "")

    def test_site(self):
        ok = '<a href="/b/#t">b</a> <a href="https://example.com">x</a>'
        self.assertEqual(check.site(self.tree({"index.html": ok, "b/index.html": '<h2 id="t">t</h2>'}), []), [])
        for message, html in {
            "broken link": '<a href="/missing/">m</a>',
            "broken anchor": '<a href="#none">n</a>',
            "missing picture": '<img src="/images/none.png">',
            "another host": '<img src="https://example.com/a.png">',
        }.items():
            with self.subTest(message):
                self.assertIn(message, "\n".join(check.site(self.tree({"index.html": html}), [])))


if __name__ == "__main__":
    unittest.main()
