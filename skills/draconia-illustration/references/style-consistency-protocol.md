# Style consistency protocol — workflow 1.3.0

Scope: shared across the four unchanged presets. Workflow 1.3.0 was approved on 26 December 2026. Live project policy remains authoritative. No new creator approval gate, change to approved artwork, or automatic benchmark promotion.

## 1. Freeze the render inputs

Pin one repository commit, exact preset ID/version, unchanged master instruction, scoped subject/scene revision, provider/model, available rendering settings, prompt revision, reference IDs/revisions/checksums, role/order and actual delivery evidence. Do not invent weights, model names or seeds. Store actual receipts privately in the existing production record.

Reserve a standalone canonical primary rendering anchor first where provider permits; if the preset lacks a dedicated anchor, use its approved primary benchmark standalone. Do not tile or crop the primary anchor. Include all required same-preset benchmarks, identity, costume, setting and prop sources. If capacity is limited, pack non-primary-anchor roles in a losslessly verified board with panel map and source hashes, or stop if delivery cannot be established. Attachment order is a workflow preference, not proven weighting.

For standard new renders, avoid optional prior artwork in another preset. Extract composition/action into text while retaining every required authority. If a composition is itself approved as a required visual source, or for direct conversion/correction where the exact source is mandatory, attach it and state its locked staging/identity scope separately from target medium. Do not discard required evidence to make style stronger. Never condition on another style *as style*. Cross-preset outputs may be compared during review without sending them to the renderer.

## 2. Chapter lock

Before bulk render, choose a representative mixed-cast or typical lighting/shot scene and produce one pilot. For a single scene run the same review without a multi-image lock. Compare the pilot with primary anchor, matching benchmark(s), relevant same-preset approved comparables and applicable identity/scene refs. A style REVIEW, FAIL, BLOCKED or independent QA failure cannot establish a lock. Do not dispatch other scenes until a PASS with independent QA.

Record pilot exact output ID/hash and scene ID, preset/version, policy version/commit, provider/model/settings (unknown explicitly recorded), prompt/template revision, reference hashes, delivery and style review receipt. Pin this lock revision and reuse its same-preset style-only candidate as continuity input where required, without replacing canonical style authority. Revalidate after material changes in provider/model, governing settings, reference packing or style-relevant prompt, primary anchor or benchmark. Preserve prior lock and attempts. A lock is internal generation readiness, never final artwork approval.

## 3. Review actual medium separately

Inspect the full scene and face/hair/clothing at useful resolution. Compare against the target's actual approved style sources, nearest relevant same-preset benchmark, pilot and adjacent outputs. A detailed environment or spectacular effects are not evidence of character medium. Judge observable line/face/shadow/material handling, not whether the image is beautiful or the pose is consistent.

| Dimension | Max points | Observe |
| --- | ---: | --- |
| Facial construction and stylization | 25 | facial planes, eye proportions, rendering of features |
| Contours and linework | 20 | drawn boundaries, line visibility, edge softness |
| Shading and color treatment | 20 | cel shapes vs blended illustrative or realistic volume |
| Hair rendering | 15 | grouped locks vs strand-naturalism |
| Proportion consistency | 10 | consistent selected medium across character and shot scales |
| Environment/material treatment | 10 | surfaces and environments appropriate to chosen medium |

Use integer scores within each range and write a concrete observation for each (including reference comparison). Total is descriptive reviewer judgment, not calibrated model confidence. A score of 90–100 is PASS only with no critical violations; 80–89 REVIEW (resolve and revisit); below 80 FAIL. Critical wrong medium, incompatible lock, mixed-cast medium drift, or wrong style authority overrides the total. Missing required reference, output or inspection evidence is BLOCKED; do not fabricate a score. Identity, age/temporal scope, anatomy, continuity, props, lettering and applicable source preservation are independent checks; any failure prevents recommendation. Only author can approve a scoped exception, recorded against exact candidate with reason, without changing other approvals.

### Adjacent style boundaries

- Cinematic Anime: drawn contours, grouped locks, layered cel shadows; do not mistake realistic scenery for photographic character rendering.
- Romantic Painterly Anime: delicate drawn contours, blended shading with illustrative forms; must not collapse into the harder cel treatment or naturalistic portrait rendering.
- Classical Fantasy: illustrative oil-inspired dimensional modeling, painterly depth, natural eyes and texture; must not collapse into anime or glossy near-photographic treatment.
- Romantic Fantasy Realism: natural anatomy, near-invisible linework, optical depth and physically convincing materials; must not collapse into drawn/anime or oil-illustration treatment.

Use these review distinctions with the unchanged master instruction and actual canonical benchmarks; they are not alternate preset definitions.

## 4. Candidate receipt

Record scope and scene, version/commit, actual input evidence, required references compared, exact output ID/hash, lock revision, observed score components, critical failures, independent QA, disposition, correction and next revision as applicable. Complete the separate [hand review](hand-review.md) on this output before disposition. Use the [receipt template](style-review-receipt.json) as a portable starting point; fill in evidence from actual review, not hypothetical examples. Run `python3 skills/draconia-illustration/scripts/validate_style_receipt.py RECEIPT.json` from the pinned repository checkout when Python is available; if unavailable, perform the same checks manually. The validator checks declared evidence, score arithmetic and disposition, not actual image fidelity; it cannot replace visual review or author approval. Keep private record content outside the public repository. Write new receipts with `policy_version` set to `1.3.0`. Keep historical records unchanged and replay them with the validator from their recorded commit.

## 5. Regression calibration when separately authorized

Freeze the baseline comparison with exact output hashes, prompts, roles and source revision. Treat all four outputs as experimental, not new governing benchmarks. First test one contrast pair with same scene, same renderer where feasible, same necessary identity/costume/environment refs, same canonical anchors and exact presets. Use a fresh matched control under the same anchor-first packaging (including the optional cross-preset staging image) and a treatment that removes only that optional image; express the same staging in text in both. Do not treat the older anchor-last baseline as a clean control for attribution. Keep all other role/ordering, prompt, provider and available settings as stable as possible; log any unavoidable packing/slot changes as confounders. Independent generation is stochastic, not pixel locked. Do not claim causality from one sample. Assess medium separately from story and identity; preserve and score both conditions at comparable scale. If improvement is promising, repeat across a dialogue or ensemble and a dramatic scene before approving production adoption. No regeneration of existing approvals or silent preset version changes.

Maintain a coverage index of actual approved same-preset supplemental comparables by scene type (portrait/dialogue/ensemble/daylight/interior/action); do not invent coverage or promote a test image.

## 6. Recovery after each attempt

Use the [shared retry policy](retry-policy.md) for every outcome. Inspect the actual candidate again after correction. Record provider failures without inventing an image receipt or score. Keep the entire history under the same attempt budget across restarts. A valid receipt can represent a failed image. Use the recovery decision to determine the next action.
