---
name: draconia-illustration
description: Plan, brief, render, revise, and review illustrations for the Draconia Chronicles or Draconia Patch project. Use for chapter and standalone artwork, reference preflight, style selection, renderer handoffs (including Grok), and candidate quality checks. Routes to one of four approved style subskills; default to Cinematic Anime.
---

# Draconia illustration

Apply the approved illustration workflow 1.2.0 across all four v1.0 presets. Check the live project policy for scope and approvals. Preserve the author's creative and visual decisions. This skill is a portable execution guide, not an approval, asset registry, manuscript, or publication authority.

## Load the workflow and select a style

1. Read [STYLE_GUIDELINES.md](../../STYLE_GUIDELINES.md) (remote fallback: fetch `STYLE_GUIDELINES.md` from the same immutable repository commit as this skill, never from an unpinned default branch). Confirm the applicable preset and immutable version against the live authoritative project Visual Guideline and Project Index, using authorized access. Do not assume a public snapshot supersedes live project decisions.
2. Resolve the request's intended installment, approved scene or standalone composition, visual identity, and scope. Consult the current authorized project records, including applicable previous artwork; distinguish proposals from approved material.
3. Select exactly one style module:

| Selection | Preset | Load |
| --- | --- | --- |
| Default, or explicitly Cinematic Anime | `cinematic-anime@1.0` | [draconia-cinematic-anime](../draconia-cinematic-anime/SKILL.md) |
| Explicitly Romantic Painterly Anime | `romantic-painterly-anime@1.0` | [draconia-romantic-painterly-anime](../draconia-romantic-painterly-anime/SKILL.md) |
| Explicitly Classical Fantasy | `classical-fantasy@1.0` | [draconia-classical-fantasy](../draconia-classical-fantasy/SKILL.md) |
| Explicitly Romantic Fantasy Realism | `romantic-fantasy-realism@1.0` | [draconia-romantic-fantasy-realism](../draconia-romantic-fantasy-realism/SKILL.md) |

   When accessing the repository remotely, open the corresponding module's path under `skills/` from the same revision of the repository. If a caller has already invoked a specific style module, perform this shared workflow with that module selected; do not recurse or load another module. A module selected internally is not author authorization of a non-default preset.

4. Read [style-consistency-protocol.md](references/style-consistency-protocol.md) before assembling inputs. Record the policy version and immutable repository commit; refuse mixed-revision module/guide reads. Keep the selected preset/version locked across the installment or illustration set, including revisions and different cast sizes, unless the author explicitly changes it. For an older approved set, honor its scoped style decision rather than automatically applying a new default.

## Shared workflow

### 1. Plan

- Resolve the exact approved manuscript revision and scene when applicable, using the project's stable installment ID and current source authority.
- For a new installment, plan ten distinct chronological scenes with exact manuscript dialogue or narration unless the author explicitly directs otherwise. For standalone artwork or comics, follow the specified composition and scope instead.
- Recommend a lead/cover where applicable, preserve chronological inline order, and obtain any required existing scene-selection and generation authorization. Do not infer final manuscript or artwork approval.

### 2. Resolve and verify inputs

- Retrieve and visually inspect the current approved original identity, occasion-specific wardrobe/accessory, environment, standalone style anchor (where applicable), and matching benchmark(s) for each depicted subject and moment. Resolve approval scope, not filename recency or cache availability alone; older scoped references may be correct for an earlier story moment.
- Record exact references, approval scope, role, revision/checksum when available, and intended renderer input mapping. Use the style module to choose the benchmark type. Reuse a suitable benchmark across the sequence and compare against applicable preset boundaries.
- Apply identity authorities to face, hair, eyes, maturity, proportions and distinct identities; costume and setting authorities to their own roles. Give standalone rendering anchors priority **only for the rendering medium**, not identity, costume, or narrative content.
- Verify that every required original is actually deliverable to the selected renderer. When input limits prevent delivery, use a verified alternative packaging method with explicit panel mapping or stop. Do not substitute generic designs, legacy assets, unsupported reference claims, or silent style/provider changes.
- If any required authoritative original cannot be resolved, opened, inspected or supplied, stop before rendering. Report the exact missing input or transfer limitation. Revalidate on every retry.

- Reserve the standalone primary style anchor as its own attachment (primary matching benchmark when a separate anchor does not exist). If needed, pack other roles deterministically; do not merge the primary anchor into a board.
- For independent renders, prefer same-preset visual references. Describe optional cross-preset composition references in words instead of attaching them; never omit a required visual reference, exact edit source, or governing benchmark. Record any unavoidable cross-preset conditioning as a leakage risk.

### 3. Prepare the brief and execute

- Before submission, apply the authorization and attempt tracking in [retry-policy.md](references/retry-policy.md).

- Extract the selected preset's exact master rendering instruction from the guide. Keep it unchanged. Add separate scene-specific direction covering cast/position, action, framing, setting, lighting, wardrobe, and lettering space.
- Identify reference assignments by role and attachment order; do not assign numerical weights unless the renderer actually exposes them. Follow the project's prompt conventions while keeping the actual context accurate and observing renderer safety requirements; never disguise context to circumvent safeguards.
- For a Grok handoff, provide one complete copy-ready prompt embedding every required reference URL, with reference roles, exact approved scene direction, and preset instruction. Use only authorized reference URLs; do not add private asset links to this public repository.
- Use the explicitly selected provider/model. Record actual input-delivery evidence, available model/settings, exact prompt revision and output identifier. Mark inaccessible or unsupported settings honestly.
- Do not claim that a brief, link, intended attachment list or cached file proves generation or delivery.
- For multi-image work, dispatch exactly one representative pilot first. Do not dispatch the remainder until its actual image passes style and independent QA and a versioned lock is recorded per the protocol. Revalidate the lock after material conditioning changes. Standalone renders require candidate review, not a bulk lock.

### Unspecified rejection during generation

On the first unspecified rejection (including `other`), inspect the full provider response and request. If the request is compliant, the provider permits resubmission, no usable image was returned and the authorized budget allows it, automatically retry **once unchanged**. Reuse the exact prompt, provider, model, preset, settings and ordered reference bytes. Record both attempts. Do not guess a cause or invent a prompt edit. Stop on a second refusal, an explicit prohibition or an unresolved outcome. A returned image still needs the full style and scene checks.

Count this submission against the original illustration limit (at most four calls total, or fewer if directed). Compare the saved request with the outgoing request before sending. Preserve all attempts across restarts. A specific rejection requires its own permitted resolution. Never alternate correction and unchanged retries after repeat refusals.

### 4. Review and correct

- Read [style-compliance-checklist.md](references/style-compliance-checklist.md) before recommending a candidate. Apply both its shared checks and the selected module's style-specific checks against the actual approved references and nearest benchmark.
- Compare against adjacent illustrations using the locked preset, not solely against an attractive isolated output. Review every candidate, including edits and retries. Assess observable medium separately from identity and composition; record the six-dimensional score and hard-gate disposition from the protocol, with concrete evidence. A high score cannot override a critical medium mismatch or missing receipt.
- Flag style leakage, incorrect identity or maturity, anatomy, cast/blocking, costume, setting, and lettering discrepancies. Correct or report them. Do not silently accept a failed style render. Do not add a new author approval gate.
- Use exact approved manuscript wording and speaker attribution for balloons/narration. Verify placement, legibility and tails; post-production lettering is allowed.

### 5. Apply bounded automatic recovery

- Read [retry-policy.md](references/retry-policy.md) before the first call. Follow its loop for all four presets, including errors with no image. Reserve each attempt in the private record, then use [retry_decision.py](scripts/retry_decision.py) after each result. Record visual evidence for any score.
- Prepare the recommended action and run preflight automatically. Only submit on RETRY. Check both the per-illustration limit of up to three retries and any shared budget before dispatch. Respect tighter author limits, including no retries, and all provider stops. The first unspecified rejection gets one identical retry when eligible. Use `retry_unchanged` without a prompt correction. A specific permitted issue can receive one substantive correction. Stop on a second refusal of either kind.
- Keep the current pilot lock intact. Do not dispatch dependent scenes while a pilot fails or needs revalidation.

### 6. Preserve records and approvals

- Update the applicable authorized production records according to the live project policy. Record the receipt, exact policy commit, lock revision, per-candidate score/evidence and immutable output identity; keep calibration candidates separate from canonical benchmarks. Keep candidate, rejected, and explicitly approved versions distinct.
- Do not promote a reference, change an approved preset, amend a manuscript, approve artwork, or publish merely because this skill was invoked.
- If a required authoritative source is unavailable or conflicts with this public guide, report the blocker and stop the affected action rather than inventing a decision.
