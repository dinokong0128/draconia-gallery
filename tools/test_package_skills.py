import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import package_skills as pkg


class TestPackage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = {p: (pkg.ROOT / p).read_text(encoding="utf-8") for p in pkg.inputs()}
        cls.packages = pkg.render(cls.data, "a" * 40)

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.dest = Path(temp.name)

    def test_self_contained(self):
        self.assertEqual(set(self.packages), {pkg.PARENT, *pkg.MODULES})
        for name, files in self.packages.items():
            self.assertIn("name: " + name + "\n", files["SKILL.md"])
            self.assertIn("a" * 40, files["SKILL.md"])
            for path, content in files.items():
                if path.endswith(".md"):
                    for link in re.findall(r'\]\(([^)]+)\)', content):
                        self.assertIn((Path(path).parent / link).as_posix(), files)
                if path.endswith(".py"):
                    self.assertEqual(content, self.data[f"skills/{pkg.PARENT}/{path}"])

    def test_master_and_budget(self):
        for slug, name in zip(pkg.STYLES, pkg.MODULES):
            _, block = pkg.section(self.data["STYLE_GUIDELINES.md"], slug)
            direct = self.packages[name]["SKILL.md"]
            style = self.packages[pkg.PARENT][f"references/{slug}.md"]
            for content in (direct, style):
                self.assertEqual(content.count("**Master rendering instruction:**"), 1)
                self.assertIn(block, content)
                self.assertEqual(content.count("_v01.png") + content.count("_v01.webp"), 4)
            parent = self.packages[pkg.PARENT]
            gates = sum(len(parent[f"references/{s}.md"]) for s in ("preflight", "prompt-rules", "review", "hand-review"))
            self.assertLess(max(len(direct), len(parent["SKILL.md"]) + len(style))
                            + gates + len(parent["references/style-review-receipt.json"]), 20000)

    def test_stale_source(self):
        with self.assertRaises(ValueError):
            pkg.render({**self.data, "STYLE_GUIDELINES.md": "\n" + self.data["STYLE_GUIDELINES.md"]}, "a"*40)

    def test_reproducible_archives(self):
        with patch("builtins.print"):
            for root in ("a", "b"):
                pkg.archive(self.packages, self.dest / root)
        for path in (self.dest / "a").glob("*.zip"):
            self.assertEqual(path.read_bytes(), (self.dest / "b" / path.name).read_bytes())

    def test_update(self):
        pkg.install(self.packages, self.dest)
        with self.assertRaises(FileExistsError):
            pkg.install(self.packages, self.dest)
        updated = pkg.render(self.data, "b" * 40)
        pkg.install(updated, self.dest, update=True)
        for name in updated:
            pkg.verify(self.dest / name, name, updated[name])

    def test_protect_existing_data(self):
        pkg.install(self.packages, self.dest)
        for path in ("SKILL.md", "private.txt"):
            file = self.dest / pkg.PARENT / path
            file.write_text("local edit")
            with self.assertRaises(ValueError):
                pkg.install(self.packages, self.dest, update=True)
            self.assertEqual(file.read_text(), "local edit")
            if path == "SKILL.md":
                file.write_bytes(self.packages[pkg.PARENT][path].encode())

    def test_rollback(self):
        pkg.install(self.packages, self.dest)
        original = Path.rename
        def fail(path, dest):
            if path.name == pkg.MODULES[1] and path.parent != self.dest and dest.parent == self.dest:
                raise OSError("injected failure")
            return original(path, dest)
        with patch.object(Path, "rename", fail), self.assertRaises(OSError):
            pkg.install(pkg.render(self.data, "b" * 40), self.dest, update=True)
        for name in self.packages:
            pkg.verify(self.dest / name, name, self.packages[name])

    def test_reject_symlinks(self):
        (self.dest / pkg.PARENT).symlink_to(self.dest)
        with self.assertRaises(ValueError):
            pkg.install(self.packages, self.dest, update=True)
