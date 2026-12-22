"""Export the text-only ChatGPT edition from the pinned Draconia gallery.

Run python3 tools/export_chatgpt.py DESTINATION from a checkout containing
the policy history. DESTINATION is an existing skill directory or an empty
output directory. Rebuild only the managed Markdown and receipt files.
"""
import argparse
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
PIN = "7d60dfb0cf76b384bf16e392dc679869db36ed01"
ENTRY = "draconia-art-review"


def source(path):
    return subprocess.check_output(["git", "show", PIN + ":" + path], cwd=ROOT).decode()


def build(read=source):
    guide = read("STYLE_GUIDELINES.md")
    items = re.findall(r"^### (.*?) — `([a-z-]+)@1.0`\n\n(.*?)\n\n"
                       r"\*\*Master rendering instruction:\*\*\n\n(> .+)$", guide, re.M)
    if len(items) != 4 or len({s for _, s, _, _ in items}) != 4:
        raise ValueError("Check approved style catalogue")
    files, routes = {}, []
    for title, slug, anchor, master in items:
        page = read(f"skills/draconia-{slug}/SKILL.md")
        if f"`{slug}@1.0`" not in page:
            raise ValueError(slug)
        _, details = page.split("## Anchor and benchmark selection")
        details, _ = details.split("Apply the shared [style consistency protocol]")
        if details.count("_v01.png") != 4:
            raise ValueError("Check benchmark set " + slug)
        ref = f"references/{slug}.md"
        files[ref] = (f"# {title} · {slug}@1.0\n\n{anchor}\n\n"
                      f"## Approved style wording\n\n{master}\n\n"
                      f"## Visual comparisons\n\n{details.strip()}\n")
        routes.append(f"- [{title}]({ref})")
    receipt = "references/style-review-receipt.json"
    files[receipt] = read("skills/draconia-illustration/" + receipt)
    if json.loads(files[receipt])["policy_version"] != "1.2.0":
        raise ValueError("Check receipt version")
    template = Path(__file__).with_name("chatgpt-illustration.md").read_text(encoding="utf-8")
    files["SKILL.md"] = template.replace("{{PIN}}", PIN).replace("{{ROUTES}}", "\n".join(routes))
    if "{{" in files["SKILL.md"] or f"name: {ENTRY}\n" not in files["SKILL.md"]:
        raise ValueError("Check template")
    return files


def write(files, dest):
    if dest.is_symlink() or (dest / "references").is_symlink():
        raise ValueError("Choose a real directory")
    entry = dest / "SKILL.md"
    if dest.exists() and any(dest.iterdir()) and (
            not entry.is_file() or f"name: {ENTRY}\n" not in entry.read_text(encoding="utf-8")):
        raise ValueError("Use the matching skill directory or an empty destination")
    if any((dest / f).is_symlink() for f in files):
        raise ValueError("Unexpected linked destination")
    for rel, content in files.items():
        path = dest / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content.encode())


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("destination", type=Path)
    write(build(), cli.parse_args().destination)
