"""Export the ChatGPT edition from the pinned Draconia gallery.

Run python3 tools/export_chatgpt.py DESTINATION from the gallery source tree.
For source archives pass --commit with the reviewed revision. No network access required. DESTINATION is an existing skill directory or an empty
output directory. Rebuild only the managed Markdown, receipt and validator files.
"""
import argparse
import json
from pathlib import Path
import re
import hashlib
import subprocess

ROOT = Path(__file__).resolve().parents[1]
# Historical style baseline only. Never use this as the package revision.
PIN = "25eeb163694770207ae5279c0ea8fc727b63230e"
ENTRY = "draconia-illustration"
# Fingerprint of the five approved style pages and the 1.3.0 receipt from the policy source.
# Update both together only after reviewing a new policy source.
REFERENCE_HASH = "240a7f1f8b10349091d6055c9b96013c4b9947ad2a8009ed24b92e8426bb9616"


def source(path):
    return (ROOT / path).read_text(encoding="utf-8")


def package_commit(explicit=None):
    if (ROOT / ".git").exists():
        head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
        if explicit and explicit != head:
            raise ValueError("Checkout does not match package revision")
        return head
    if not re.fullmatch("[0-9a-f]{40}", explicit or ""):
        raise ValueError("Supply --commit with the reviewed source archive revision")
    return explicit


def build(read=source, commit=None):
    guide = read("STYLE_GUIDELINES.md")
    items = re.findall(r"^### (.*?) — `([a-z-]+)@1.0`\n\n(.*?)\n\n"
                       r"\*\*Master rendering instruction:\*\*\n\n(> .+)$", guide, re.M)
    if len(items) != 5 or len({s for _, s, _, _ in items}) != 5:
        raise ValueError("Check approved style catalogue")
    files, routes = {}, []
    for title, slug, anchor, master in items:
        page = read(f"skills/draconia-{slug}/SKILL.md")
        if f"`{slug}@1.0`" not in page:
            raise ValueError(slug)
        _, details = page.split("## Anchor and benchmark selection")
        details = details.split("Apply the shared [style consistency protocol]", 1)[0]
        if details.count("_v01.png") + details.count("_v01.webp") != 4:
            raise ValueError("Check benchmark set " + slug)
        ref = f"references/{slug}.md"
        files[ref] = (f"# {title} · {slug}@1.0\n\n{anchor}\n\n"
                      f"## Approved style wording\n\n{master}\n\n"
                      f"## Visual comparisons\n\n{details.strip()}\n")
        routes.append(f"- [{title}]({ref})")
    receipt = "references/style-review-receipt.json"
    files[receipt] = read("skills/draconia-illustration/" + receipt)
    if json.loads(files[receipt])["policy_version"] != "1.3.0":
        raise ValueError("Check receipt version")
    if hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest() != REFERENCE_HASH:
        raise ValueError("Style or receipt drift from the reviewed export fingerprint")
    for name in ("hand-review", "prompt-rules", "retry-policy", "style-consistency-protocol"):
        ref = "references/" + name + ".md"
        files[ref] = read("skills/draconia-illustration/" + ref)
    for name in ("check_preflight", "validate_style_receipt", "retry_decision"):
        rel = "scripts/" + name + ".py"
        files[rel] = read("skills/draconia-illustration/" + rel)
    rel = "references/preflight.md"
    files[rel] = read("skills/draconia-illustration/" + rel)
    template = source("tools/chatgpt-illustration.md").replace("{{PACKAGE_COMMIT}}", package_commit(commit))
    files["SKILL.md"] = template.replace("{{PIN}}", PIN).replace("{{ROUTES}}", "\n".join(routes))
    if "{{" in files["SKILL.md"] or f"name: {ENTRY}\n" not in files["SKILL.md"]:
        raise ValueError("Check template")
    return files


def write(files, dest):
    if dest.is_symlink() or any((dest / sub).is_symlink() for sub in ("references", "scripts")):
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


def verify(files, dest):
    """Compare managed files only. Hosts may add their own UI metadata."""
    for rel, content in files.items():
        path = dest / rel
        if path.is_symlink() or not path.is_file() or path.read_bytes() != content.encode():
            raise ValueError("Missing or modified file: " + rel)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("destination", type=Path)
    cli.add_argument("--commit", help="Reviewed package revision (required for source archives)")
    cli.add_argument("--check", action="store_true", help="Check without writing")
    args = cli.parse_args()
    if (ROOT / ".git").exists():
        status = subprocess.check_output(
            ["git", "status", "--porcelain", "--", "skills", "STYLE_GUIDELINES.md", "tools"],
            cwd=ROOT, text=True)
        if status:
            raise ValueError("Export from a clean, reviewed checkout")
    contents = build(commit=args.commit)
    if not args.check:
        write(contents, args.destination)
    verify(contents, args.destination)
    print("Verified", len(contents), "managed files for", ENTRY)
