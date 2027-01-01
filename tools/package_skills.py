"""Build portable Draconia packages from a reviewed checkout. No network access."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
VERSION = "1.4.0"
POLICY = "1.3.0"
PARENT = "draconia-illustration"
STYLES = ("cinematic-anime", "romantic-painterly-anime", "classical-fantasy",
          "romantic-fantasy-realism", "watercolor-ink-anime")
MODULES = tuple("draconia-" + s for s in STYLES)
SHARED = ("references/hand-review.md", "references/prompt-rules.md", "references/preflight.md", "references/review.md",
          "references/retry-policy.md", "references/style-compliance-checklist.md",
          "references/style-consistency-protocol.md", "references/style-review-receipt.json",
          "scripts/check_preflight.py", "scripts/validate_style_receipt.py", "scripts/retry_decision.py")
MANIFEST = "package.json"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def inputs():
    return ["STYLE_GUIDELINES.md", "tools/package_skills.py",
            *(f"skills/{m}/SKILL.md" for m in (PARENT, *MODULES)),
            *(f"skills/{PARENT}/{p}" for p in SHARED)]


def checkout(pin):
    if not re.fullmatch("[a-f0-9]{40}", pin):
        raise ValueError("Supply the reviewed full Git commit")
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=ROOT).strip().decode()
    if git("rev-parse", "HEAD") != pin:
        raise ValueError("Checkout does not match pin")
    data = {}
    for key in inputs():
        path = ROOT / key
        if path.is_symlink() or not path.is_file():
            raise ValueError("Missing or linked input " + key)
        raw = path.read_bytes()
        oid = hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest()
        if git("rev-parse", pin + ":" + key) != oid:
            raise ValueError("Input differs from pinned commit " + key)
        data[key] = raw.decode("utf-8")
    return data


def section(guide, slug):
    lines = guide.splitlines()
    marker = f" — `{slug}@1.0`"
    start, = [i for i, line in enumerate(lines)
              if line.startswith("### ") and line.endswith(marker)]
    block = lines[start:start + 7]
    if (len(block) != 7 or block[4] != "**Master rendering instruction:**"
            or not block[6].startswith("> ") or not block[6][2:].strip()
            or any(lines[start + 7:start + 8])):
        raise ValueError("Check master format for " + slug)
    return start + 1, "\n".join(block)


def render(data, pin):
    """Only allowlisted UTF-8 files can enter a package."""
    prefix = f"skills/{PARENT}/"
    parent = data[prefix + "SKILL.md"]
    if not re.fullmatch("[a-f0-9]{40}", pin):
        raise ValueError("Invalid revision")
    shared = {}
    for rel in SHARED:
        content = data[prefix + rel]
        if rel.endswith(".md"):
            content = (content.replace("python3 " + prefix + "scripts/", "python3 -B scripts/")
                       .replace("from the pinned repository checkout", "from the package root")
                       .replace("from the pinned checkout", "from the package root"))
        shared[rel] = content
    if json.loads(shared["references/style-review-receipt.json"])["policy_version"] != POLICY:
        raise ValueError("Receipt policy mismatch")
    pin_text = f"\nInstalled from `dinokong0128/draconia-gallery` at `{pin}`. Use this commit for receipts.\n"
    parent = parent.replace("# Draconia illustration\n", "# Draconia illustration\n" + pin_text)
    before, routes = parent.split("<!-- routes -->")
    routes, after = routes.split("<!-- end routes -->")
    packaged = {}
    router = dict(shared)
    for slug, name in zip(STYLES, MODULES):
        child = data[f"skills/{name}/SKILL.md"]
        line, block = section(data["STYLE_GUIDELINES.md"], slug)
        if f"#L{line}-L{line+6}" not in child or f"`{slug}@1.0`" not in child:
            raise ValueError("Stale master reference in " + name)
        intro, tail = child.split("<!-- source -->")
        _, tail = tail.split("<!-- end source -->")
        style = (intro.split("---\n", 2)[2] + "Use the following master instruction verbatim.\n\n"
                 + block + "\n" + tail)
        ref = "references/" + slug + ".md"
        router[ref] = style
        link = "../" + name + "/SKILL.md"
        if routes.count(link) != 1:
            raise ValueError("Missing or duplicate route " + name)
        routes = routes.replace(link, ref)
        direct = (intro.rsplit("---\n", 1)[0]
                  + "---\n" + before.split("---\n", 2)[2] + style + after)
        packaged[name] = {**shared, "SKILL.md": direct}
    router["SKILL.md"] = before + routes + after
    packaged[PARENT] = router
    for name, files in packaged.items():
        hashes = {p: digest(s.encode()) for p, s in files.items()}
        manifest = dict(name=name, package_version=VERSION, policy_version=POLICY,
                        repository_commit=pin, sha256=hashes)
        files[MANIFEST] = json.dumps(manifest, sort_keys=True, indent=2) + "\n"
    return packaged


def write_files(root, files):
    for rel, content in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content.encode())


def verify(root, name, expected=None):
    if root.is_symlink() or not root.is_dir():
        raise ValueError("Expected a managed directory " + str(root))
    actual = {}
    for p in root.rglob("*"):
        if p.is_symlink() or not (p.is_dir() or p.is_file()):
            raise ValueError("Unexpected link or special file " + str(p))
        if p.is_file():
            actual[p.relative_to(root).as_posix()] = p.read_bytes()
    meta = json.loads(actual.pop(MANIFEST, b"{}"))
    hashes = {p: digest(data) for p, data in actual.items()}
    if (meta.get("name") != name or "SKILL.md" not in actual or
            hashes != meta.get("sha256") or
            (expected is not None and meta != json.loads(expected[MANIFEST]))):
        raise ValueError("Unmanaged, stale or modified installation " + name)


def install(packages, dest, update=False):
    """Precheck the whole selection. Roll back replacements on a failed move."""
    dest.mkdir(parents=True, exist_ok=True)
    existing = set()
    for name in packages:
        target = dest / name
        if target.is_symlink():
            raise ValueError("Linked target " + name)
        if target.exists():
            if not update:
                raise FileExistsError("Use --update for managed installations")
            verify(target, name)
            existing.add(name)
    with tempfile.TemporaryDirectory(dir=dest, prefix=".draconia-") as temp:
        stage = Path(temp)
        for name, files in packages.items():
            write_files(stage / name, files)
            verify(stage / name, name, files)
        moved = []
        try:
            for name, files in packages.items():
                target = dest / name
                if name in existing:
                    target.rename(stage / ("old-" + name))
                moved.append(name)
                (stage / name).rename(target)
                verify(target, name, files)
        except BaseException:
            for name in reversed(moved):
                target = dest / name
                old = stage / ("old-" + name)
                if target.exists():
                    target.rename(stage / ("failed-" + name))
                if old.exists():
                    old.rename(target)
            raise


def archive(packages, dest):
    dest.mkdir(parents=True, exist_ok=True)
    for name, files in packages.items():
        path = dest / f"{name}-{VERSION}.zip"
        with zipfile.ZipFile(path, "x") as z:
            for rel, content in sorted(files.items()):
                z.writestr(zipfile.ZipInfo(name + "/" + rel), content.encode())
        print(path.name, digest(path.read_bytes()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("build", "install", "verify"))
    parser.add_argument("--commit", required=True)
    parser.add_argument("--dest", type=Path, required=True)
    parser.add_argument("--only", choices=(PARENT, *MODULES))
    parser.add_argument("--update", action="store_true")
    args = parser.parse_args()
    if args.update and args.action != "install":
        parser.error("--update requires install")
    packages = render(checkout(args.commit), args.commit)
    if args.only:
        packages = {args.only: packages[args.only]}
    if args.action == "build":
        archive(packages, args.dest)
    elif args.action == "install":
        install(packages, args.dest, args.update)
    else:
        for name, files in packages.items():
            verify(args.dest / name, name, files)
    print(args.action, VERSION, args.commit, len(packages), "packages")


if __name__ == "__main__":
    main()
