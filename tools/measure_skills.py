"""Measure unique text in one successful fresh render and review (no recovery)."""
import subprocess

from export_chatgpt import build, PIN
from package_skills import ROOT, MODULES, PARENT, STYLES, inputs, render, section

BASE = PIN


def measure(data, baseline):
    chat = build(data.__getitem__)
    packages = render(data, "0" * 40)
    parent = packages[PARENT]
    prefix = f"skills/{PARENT}/"
    for slug, name in zip(STYLES, MODULES):
        module = f"skills/{name}/SKILL.md"
        common = ("STYLE_GUIDELINES.md", prefix + "SKILL.md", module,
                  prefix + "references/style-consistency-protocol.md",
                  prefix + "references/retry-policy.md",
                  prefix + "references/style-compliance-checklist.md")
        template = "references/style-review-receipt.json"
        old = sum(len(baseline(k)) for k in common) if slug != "watercolor-ink-anime" else None
        base = old + len(baseline(prefix + template)) if old is not None else None
        gates = sum(len(parent[k]) for k in
                    ("references/preflight.md", "references/prompt-rules.md", "references/review.md", "references/hand-review.md", template))
        _, block = section(data["STYLE_GUIDELINES.md"], slug)
        remote = len(data[prefix + "SKILL.md"]) + len(data[module]) + len(block) + gates
        router = len(parent["SKILL.md"]) + len(parent[f"references/{slug}.md"]) + gates
        direct = len(packages[name]["SKILL.md"]) + gates
        chat_size = sum(len(chat[k]) for k in ("SKILL.md", f"references/{slug}.md", "references/prompt-rules.md", "references/hand-review.md", template))
        if base is None:
            print(slug, "new new", remote, router, direct, chat_size, "n/a n/a")
            continue
        print(slug, old, base, remote, router, direct, chat_size,
              f"{100*(1-router/base):.1f}%", f"{100*(1-chat_size/base):.1f}%")


if __name__ == "__main__":
    def baseline(path):
        return subprocess.check_output(["git", "show", BASE + ":" + path], cwd=ROOT).decode()
    print("style old_without_template old_with_template remote router direct chatgpt router_saving chatgpt_saving")
    measure({p: (ROOT / p).read_text(encoding="utf-8") for p in inputs()}, baseline)
