"""Regression tests for the ChatGPT edition. No credentials or image calls."""
import json
import re
import tempfile
import unittest
from pathlib import Path

import export_chatgpt as chat
import package_skills as packages


class ChatGPTExport(unittest.TestCase):
    def setUp(self):
        self.files = chat.build()
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.dest = Path(temp.name)

    def test_validators_and_resolvable(self):
        entry = self.files["SKILL.md"]
        links = set(re.findall(r"\]\((references/[^)]+)\)", entry))
        self.assertIn("references/prompt-rules.md", links)
        self.assertIn("references/retry-policy.md", links)
        self.assertNotIn("https://github.com/", entry)
        self.assertIn("Package revision `" + chat.package_commit() + "`", entry)
        for path in list(links):
            links.update("references/" + name for name in
                         re.findall(r"\]\(([^)]+)\)", self.files[path]))
        scripts = {s for s in packages.SHARED if s.endswith(".py")}
        self.assertEqual(links | scripts | {"SKILL.md"}, set(self.files))
        for rel in scripts | {"references/preflight.md"}:
            self.assertEqual(self.files[rel], chat.source("skills/draconia-illustration/" + rel))
        self.assertEqual(chat.ENTRY, "draconia-illustration")
        self.assertIn("name: " + chat.ENTRY + "\n", entry)
        self.assertIn(chat.PIN, entry)
        self.assertIn("edition " + packages.VERSION, entry)
        self.assertIn("native image tool", entry)
        self.assertIn("One call means no retries", entry)

    def test_same_masters_benchmarks_and_receipt(self):
        portable = packages.render({k: chat.source(k) for k in packages.inputs()}, "a"*40)
        for slug, name in zip(packages.STYLES, packages.MODULES):
            style = self.files["references/" + slug + ".md"]
            direct = portable[name]["SKILL.md"]
            self.assertEqual(re.findall("^> .+$", style, re.M), re.findall("^> .+$", direct, re.M))
            self.assertEqual(style.count("_v01.png") + style.count("_v01.webp"), 4)
            self.assertEqual(re.findall(r"Style_\w+\.png", style), re.findall(r"Style_\w+\.png", direct))
        receipt = "references/style-review-receipt.json"
        self.assertEqual(self.files[receipt], portable[packages.PARENT][receipt])
        self.assertEqual(json.loads(self.files[receipt])["policy_version"], packages.POLICY)

    def test_same_installed_prompt_and_retry_rules(self):
        for name in ("hand-review", "prompt-rules", "retry-policy", "style-consistency-protocol"):
            rel = "references/" + name + ".md"
            self.assertEqual(self.files[rel], chat.source("skills/draconia-illustration/" + rel))
        with self.assertRaises(ValueError):
            chat.package_commit("invalid")

    def test_changed_master_blocks_export(self):
        with self.assertRaisesRegex(ValueError, "drift"):
            chat.build(lambda k: chat.source(k).replace("refined theatrical anime", "changed"))

    def test_detect_edits_without_rewriting(self):
        chat.write(self.files, self.dest)
        chat.verify(self.files, self.dest)
        target = self.dest / "SKILL.md"
        target.write_text("local change")
        with self.assertRaises(ValueError):
            chat.verify(self.files, self.dest)
        with self.assertRaises(ValueError):
            chat.write(self.files, self.dest)
        self.assertEqual(target.read_text(), "local change")

    def test_export_budget_and_identifier(self):
        portable = packages.render({k: chat.source(k) for k in packages.inputs()}, "a"*40)
        for edition in [self.files, *portable.values()]:
            for path, content in edition.items():
                if path.endswith(".md"):
                    self.assertNotRegex(content, r"0 of 4 calls|three retries|four submissions|1–4|A second refusal stops")
                if path.endswith("check_preflight.py"):
                    self.assertIn("name: " + chat.ENTRY, content)

class WatercolorRelease(unittest.TestCase):
    def test_watercolor_scope(self):
        files = chat.build()
        page = files["references/watercolor-ink-anime.md"]
        self.assertIn("Default to Cinematic Anime", files["SKILL.md"])
        self.assertIn("watercolor-ink-anime@1.0", files["scripts/validate_style_receipt.py"])
        self.assertIn("Ignore the forked scar", page)
        self.assertIn("Optional portrait (01)", page)
        self.assertIn("Faces (02)", page)
        self.assertIn("Settings (03)", page)
        self.assertIn("Anchor_v01.webp", page)
