import os
import pathlib
import shutil
import subprocess
import tempfile
import unittest

SCRIPT = pathlib.Path(__file__).resolve().parent / "fetch.sh"


class Demo(unittest.TestCase):
    """The lines of images.lock, fetched from a throwaway repository instead of GitHub."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = pathlib.Path(tmp.name)
        self.env = dict(
            os.environ,
            GIT_CONFIG_GLOBAL=os.devnull,
            GIT_CONFIG_NOSYSTEM="1",
            GIT_CONFIG_COUNT="1",
            GIT_CONFIG_KEY_0=f"url.file://{self.tmp}/remote/.insteadOf",
            GIT_CONFIG_VALUE_0="https://github.com/damnedmaker/",
        )
        self.repo = self.tmp / "remote" / "r.git"
        self.site = self.tmp / "site"
        (self.site / "scripts").mkdir(parents=True)
        shutil.copy(SCRIPT, self.site / "scripts")

    def git(self, *args):
        base = ["git", "-C", str(self.repo), "-c", "user.name=t", "-c", "user.email=t@example.com"]
        return subprocess.run(base + list(args), env=self.env, check=True, capture_output=True, text=True).stdout.strip()

    def fetch(self, files):
        self.repo.mkdir(parents=True)
        self.git("init", "-q")
        self.git("config", "uploadpack.allowAnySHA1InWant", "true")
        for name, text in files.items():
            (self.repo / name).parent.mkdir(parents=True, exist_ok=True)
            (self.repo / name).write_text(text)
        self.git("add", ".")
        self.git("commit", "-q", "-m", "t")
        (self.site / "images.lock").write_text(f"r {self.git('rev-parse', 'HEAD')} demo/\n")
        command = [str(self.site / "scripts" / "fetch.sh"), "lock"]
        return subprocess.run(command, env=self.env, capture_output=True, text=True)

    def test_copies_the_folder(self):
        stale = self.site / "static" / "demo" / "old.html"
        stale.parent.mkdir(parents=True)
        stale.write_text("old")
        done = self.fetch({"LICENSE": "l", "docs/demo/index.html": "i", "docs/demo/static/app.css": "c"})
        self.assertEqual(done.returncode, 0, done.stderr)
        demo = self.site / "static" / "demo"
        found = {p.relative_to(demo).as_posix(): p.read_text() for p in demo.rglob("*") if p.is_file()}
        self.assertEqual(found, {"index.html": "i", "static/app.css": "c"})

    def test_missing_folder_fails(self):
        done = self.fetch({"LICENSE": "l"})
        self.assertEqual(done.returncode, 1)
        self.assertIn("no docs/demo", done.stderr)


if __name__ == "__main__":
    unittest.main()
