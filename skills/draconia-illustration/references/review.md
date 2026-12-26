# Review each result

Keep ordered attempts with unique id, outcome, retry_authorized and max_calls (1–4, false for one). For no image log response, stage and request ID if available. Omit scores and receipt. Follow retry-policy.md.

Inspect each image and edit at useful detail against approved originals, standalone anchor, applicable same-preset benchmarks, lock and adjacent scenes. Check medium on characters. Use style-review-receipt.json with standalone (including single edits), pilot or batch mode. Record exact ID/hash, scope, versions, delivery, primary_anchor filename, benchmark_comparisons (reference and observation strings), corrections and next action. Keep full metadata privately. Score with integers and concrete observations for face/eyes (25), contours (20), shading/color (20), hair (15), proportions (10) and materials (10).

Check identity, maturity, chronology, cast, blocking, expression, scale, action, costumes, anatomy, props, setting, source preservation and exact legible lettering, speakers and tails. Post-production lettering is allowed. Then perform the separate [hand review](hand-review.md).

Missing evidence or uncertainty means BLOCKED. Never invent scores. With complete evidence, critical errors including wrong medium or style authority, mixed-cast drift, incompatible lock, independent QA failure or total below 80 mean FAIL. Otherwise 80–89 REVIEW and 90–100 PASS. Only the author can grant a documented exception for one exact candidate.

Run `python3 -B scripts/validate_style_receipt.py` on each receipt and attach it to its attempt. After every outcome run `python3 -B scripts/retry_decision.py` on the full job. For PREPARE follow retry-policy.md automatically within scope. Resubmit only on RETRY. Only READY_FOR_REVIEW permits recommendation. HOLD stops that assignment. Track transfers separately. Preserve approval and release gates. Pause dependent scenes until a valid lock.
