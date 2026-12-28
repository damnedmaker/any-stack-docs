"""Needs yq, kubeconform and the network, for the pinned CRDs."""

import pathlib
import tempfile
import unittest

import manifests

ROOM = """apiVersion: any-agents.io/v1alpha1
kind: AgentMatrixRoom
metadata: {name: r, namespace: sessions}
spec:
  connectorRef: c
  roomID: "!abc:example.com"
  poolRef: p
"""


class Manifests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.directory = pathlib.Path(tmp.name)
        cls.kinds = manifests.schemas(cls.directory)

    def page(self, content, fence="```"):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = pathlib.Path(tmp.name)
        (root / "docs").mkdir()
        (root / "docs" / "a.md").write_text(f"# A\n\n{fence}yaml\n{content}{fence}\n")
        return manifests.check(root, self.kinds, self.directory)

    def test_good_manifest_passes(self):
        self.assertEqual(self.page(ROOM), ([], [], 1))

    def test_core_kind_is_reported_as_not_checked(self):
        errors, skipped, checked = self.page(f"{ROOM}---\napiVersion: v1\nkind: Secret\nmetadata: {{name: s}}\nnoSuchField: 1\n")
        self.assertEqual((errors, checked), ([], 1))
        self.assertIn("a.md:3: Secret", skipped[0])

    def test_bad_manifests_fail(self):
        cases = {
            "unknown field": (ROOM + "  noSuchField: 1\n", "noSuchField"),
            "no name": (ROOM.replace("name: r, ", ""), "metadata.name"),
            "unknown metadata field": (ROOM.replace("namespace:", "nmespace:"), "nmespace"),
            "missing field": (ROOM.replace("  poolRef: p\n", ""), "poolRef"),
            "bad value": (ROOM + "  trigger: Sometimes\n", "trigger"),
            "duplicate key": (ROOM + "  poolRef: q\n", "poolRef"),
            "unknown kind": (ROOM.replace("MatrixRoom", "MatrixHall"), "unknown kind"),
            "unknown group": (ROOM.replace("any-agents.io", "any-agent.io"), "unknown kind"),
            "group left out": (ROOM.replace("any-agents.io/v1alpha1", "v1"), "unknown kind"),
            "unknown version": (ROOM.replace("v1alpha1", "v9"), "AgentMatrixRoom"),
            "fragment": ("spec:\n  poolRef: p\n", "not a manifest"),
            "not YAML": ("a: [\n", "a.md:3"),
        }
        for name, (content, message) in cases.items():
            with self.subTest(name):
                self.assertIn(message, "\n".join(self.page(content)[0]))

    def test_manifest_outside_a_checked_block_fails(self):
        line = "apiVersion: any-agents.io/v1alpha1\n"
        cases = {
            "other language": f"```text\n{line}```\n",
            "braces": f"``` {{.yaml}}\n{line}```\n",
            "blockquote": f"> ```yaml\n> {line}> ```\n",
            "list marker line": f"- ```yaml\n  {line}  ```\n",
            "indented code": f"    ```yaml\n    {line}    ```\n",
        }
        for name, content in cases.items():
            with self.subTest(name):
                tmp = tempfile.TemporaryDirectory()
                self.addCleanup(tmp.cleanup)
                root = pathlib.Path(tmp.name)
                (root / "docs").mkdir()
                (root / "docs" / "a.md").write_text(content)
                self.assertIn("outside a checked", "".join(manifests.check(root, self.kinds, self.directory)[0]))
        self.assertEqual(list(manifests.blocks("    ```\n\n```yaml\na: 1\n```\n")), [(3, "a: 1\n")])

    def test_other_fences_are_seen(self):
        self.assertIn("noSuchField", "".join(self.page(ROOM + "  noSuchField: 1\n", "~~~")[0]))
        self.assertEqual(list(manifests.blocks("````text\n```yaml\na: 1\n```\n````\n")), [])
        self.assertEqual(list(manifests.blocks("- x\n\n  ```yml\n  a: 1\n  ```\n")), [(3, "a: 1\n")])
        self.assertEqual(list(manifests.blocks("```yaml\na: 1\n")), [(1, None)])


if __name__ == "__main__":
    unittest.main()
