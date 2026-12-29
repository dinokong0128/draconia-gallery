---
name: draconia-illustration
description: Create, edit, plan and critique illustrations, covers and comics for The Draconia Chronicles or Draconia Patch. Use for rendering a chosen scene, continuing a visual sequence, applying an approved style, or checking artwork.
---

# Draconia Illustration

ChatGPT edition 1.3.9. Use the project’s live production rules and approved 1.3.0 review policy. The four rendering presets remain at 1.0. Package revision `{{PACKAGE_COMMIT}}` of dinokong0128/draconia-gallery. Historical style baseline `{{PIN}}`.

Use this installed edition for routine work when its version and package revision match the Project Index. Read the bundled rules, selected preset and any needed recovery files locally. Consult GitHub for maintenance or to recover a missing, stale or unverifiable package. Never mix revisions.

## Required checks

Read [preflight](references/preflight.md) before drafting. Run the installed scripts with python3 -B from this directory on private JSON records. Before every call run scripts/check_preflight.py on the final record. After each image run scripts/validate_style_receipt.py on its receipt. After every outcome run scripts/retry_decision.py on the full assignment. Save inputs, outputs and actual decision privately. Missing validators, incomplete records or failed checks stop the affected step. A valid BLOCKED receipt still stops progress. Only READY_FOR_REVIEW permits a recommendation. Never simulate a successful run or substitute a checklist.

## Deliver the requested output

- For an image request, complete preflight, call the available native image tool and return the actual image in this turn. A written brief alone is incomplete. For a requested edit supply the exact source image, preserve locked details and change only the requested elements. Follow the tool’s supported input modes, safety rules and limits.
- Interpret a continuation such as “go ahead” in light of the last offer. If the user selected a render that was offered, proceed through rendering. If they chose a concept for discussion, stay in planning. An invocation by itself does not authorize generation. Ask only when the intended action is genuinely unresolved.
- For planning, prompt writing or critique alone, deliver that text without generating. Respect provider choice. Do not send anything to an external service without authorization or use a handoff to bypass a safety decision.

## Establish scope

Consult the current Project Index, Production Register and private Notion Visual Asset Registry linked in the Project Index. Use Notion for scope and versions, Drive for original files and the approved installed edition for workflow. Replace obsolete guide links immediately. Resolve installment, migration status, stable ID, approved manuscript revision and exact moment when applicable. Use the private Notion manuscript for verified migrated material and the authorized Drive source otherwise. Treat standalone art and tests separately. Preserve existing approvals and distinguish proposals. Artwork approval and publishing remain separate author decisions.

For new chapter plans select ten distinct chronological moments unless directed otherwise. Recommend a lead. Use exact approved dialogue or narration, speaker attribution, readable placement and correct balloon tails. Respect scene approval gates. For standalone work follow the requested composition.

## Select one style per output

Honor the active chapter decision and lock, including edits. Default to Cinematic Anime. Alternatives and changes require author direction. Read only the applicable page and compare it with the live policy. Use its exact master instruction unchanged. Keep scene direction separate.

{{ROUTES}}

## Before every call

1. Resolve each required original from the live registry by role, story date and approval scope. Verify cached files by current metadata or checksum. Retrieve and visually inspect the original identity, wardrobe, prop, environment, anchor and benchmark images. Keep faces, maturity and proportions tied to identity sheets. Only the rendering medium comes from style references.
2. Reserve the uncropped primary style anchor as its own input, preferably first. Where none is defined use the primary approved benchmark. Use the nearest same-style benchmark and required comparables. Keep mandatory edit sources. Describe optional cross-style staging in words. If needed use only verified lossless packing of secondary inputs with hashes and panel mapping.
3. Check that the tool can receive all required originals. Record the scene, exact files and versions, roles, ordering, provider, available settings and prompt revision. Give a concise preflight. A URL or a textual description alone cannot prove delivery. Stop the affected work if authority, input, inspection or delivery is missing and identify the exact gap.
4. Apply the [prompt rules](references/prompt-rules.md) before drafting and again to the final request, including every edit, retry and handoff.
5. For a set, render just one representative pilot. Continue only after style PASS and independent scene checks. Record the pilot ID, hash, reference hashes, policy, preset, prompt revision, settings, delivery and review in a versioned lock. Revalidate after a material change in conditioning. Compare later scenes with that pilot and adjacent work.
6. Check authorization and both shared and per-image budgets. Reserve a unique attempt privately before dispatch. Count every submitted request, including errors and rate limits, across restarts. Allow up to five calls per image assignment (one initial call plus up to four retries), subject to tighter limits. One call means no retries. Reconcile any unknown outcome before further action.

## Inspect and recover

Inspect every resulting image, including revisions, at useful detail against the actual approved references. Preserve the output ID and delivery evidence. For independent critique use the same criteria. Record findings and the [review receipt](references/style-review-receipt.json) privately when applicable. Mark unknown settings explicitly. Never fabricate a score, hash, delivery, approval or saved record.

After composition review, complete the separate [hand review](references/hand-review.md) on every image and edit. Require a fresh hand_qa for the exact candidate. Inspect the pixels and validate the receipt before clearing pilots or recommending any image. Use the receipt field types exactly. Set `mode` to `standalone` (including a single edit), `pilot` or `batch`. Record editing separately. Set `primary_anchor` to a nonempty identifying string such as the exact filename. For every compared benchmark include both strings, e.g. `{"reference":"filename.png","observation":"The same angular shadow separates cheek and jaw."}` with actual evidence. Keep complete asset metadata in the input record. Check that the six scores add up and that the disposition agrees with the evidence before reporting it.

Give integer points and a concrete comparison for face and eyes (25), contours (20), shading and color (20), hair (15), proportions (10), materials and environment (10). Check identity, age, action, cast, anatomy, hands and contact, blocking, costume, setting, props, lettering and source preservation independently. Missing evidence means BLOCKED. A critical medium error, incompatible lock or failed independent check means FAIL even at a high score. Otherwise below 80 is FAIL, 80–89 REVIEW, 90–100 PASS. Only a complete PASS is ready for author review.

Within scope, follow the live recovery policy for permitted corrections. Target borderline defects, recheck references after failures and repeat all checks after edits. Record the complete response if no image is returned. Never score a missing image. Respect all safety decisions and explicit stops. Never change providers or rephrase a request to evade restrictions. For an error or recovery decision consult the installed [retry policy](references/retry-policy.md) and live project rules. Run the bundled validator after recording the actual findings. PREPARE requires evidence and revalidation. Only RETRY within both budgets permits automatic resubmission. HOLD stops the current assignment.

An authorized provider switch creates a linked new assignment for that image, starting at 0/5. Record source and target providers and authorization. Never switch providers to evade an unresolved refusal or provider restriction. An explicit user correction or regeneration request for an existing generated candidate also creates one linked new assignment at 0/5, recording the user's actual instruction and source candidate ID/hash. If both triggers apply, create one new assignment. Explicit shared budgets remain in force and are never replenished. Agent-authored prompt revisions, ordinary retries, restarts, reminders and duplicate messages stay in the same assignment. Preserve predecessor history and safety decisions. Reuse the receiving assignment ID on duplicate messages. Use “Handoff pending” before sending and “Handed off to [recipient]” once sent. Verify clearance before transferring.

 READY_FOR_REVIEW leaves approval to the author. Report unresolved issues honestly.

Record authorized corrections and switches even when dispatch is blocked. A new budget does not authorize submission or transfer. Preserve the active predecessor, all relevant provider decisions, shared limits and author stops. Never use an older candidate to omit later attempts. Follow the shared retry policy for clearance.
