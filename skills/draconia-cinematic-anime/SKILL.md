---
name: draconia-cinematic-anime
description: Apply and evaluate the Cinematic Anime preset for Draconia Chronicles artwork, including default narrative scenes, wide ensembles, comedic comics, close-ups, and revisions.
---

# Cinematic Anime

**Preset:** `cinematic-anime@1.0`.

Default Draconia narrative illustration style; select automatically when no other approved preset is explicitly chosen, subject to existing scoped decisions.

## Shared workflow

If invoked directly, read and apply [draconia-illustration](../draconia-illustration/SKILL.md) (remote fallback: fetch `skills/draconia-illustration/SKILL.md` from this module's exact repository commit) with this module selected; do not reroute to another style. If loaded by the parent skill, continue its shared workflow.

Read [STYLE_GUIDELINES.md](../../STYLE_GUIDELINES.md) (remote fallback: fetch `STYLE_GUIDELINES.md` from that same commit). Locate the **Cinematic Anime — `cinematic-anime@1.0`** entry. Extract its exact master rendering instruction unchanged. Append scene-specific direction separately. Do not copy the master text into this skill or change it without author-approved versioning.

Verify that the current authoritative Visual Guideline still matches this preset version. Preserve scoped approvals, sequence lock, asset authority, and all shared preflight and review checks.

## Anchor and benchmark selection

Use the approved standalone anime rendering anchor for medium and an approved matching dramatic or ensemble/comedy benchmark. Choose the nearest composition benchmark; evaluate against both dramatic and ensemble boundaries. Preserve anchor priority for character rendering even when backgrounds are detailed or other identity sheets are painterly.

For quiet indoor portraits, retrieve `Style_Cinematic_Anime_Benchmark_A_Quiet_Afternoon_v01.png` from the live registry as a secondary comparison alongside the existing references. Compare the facial outline, grouped hair locks and distinct shadow shapes on the robe.

For indoor portraits of Pansy and seated chess scenes, use `Style_Cinematic_Anime_Benchmark_Pansys_Move_v01.png` from the live registry as a secondary style comparison. Compare the grouped bob, sharp eye contours and shadows on the robe. Keep the character sheets authoritative for both players and follow the new scene for pose and action.

For outdoor groups compare `Style_Cinematic_Anime_Benchmark_Champions_Picnic_Front_Row_v01.png`. For large ensembles compare `Style_Cinematic_Anime_Benchmark_Champions_Picnic_Eight_v01.png`. Use these secondary examples to check that the same rendering treatment holds across near and distant faces.

## Style-specific review

Compare the actual candidate to the selected benchmark(s) and approved identity references:

- Clearly drawn facial contours; expressive stylized eyes and simplified, recognizable facial planes.
- Deliberate layered cel shadows with selective gradients, clean grouped hair locks and fine accent strands; drawn fabric and hands.
- Preserve episode-specific faces and proportions at every shot scale. Reject continuous realistic facial modeling, oil-painted faces, photoreal skin or exaggerated chibi anatomy.
- Realistic atmospheric depth and intricate environments are allowed; they must not turn the characters into a different medium.

Apply the shared [style consistency protocol](../draconia-illustration/references/style-consistency-protocol.md), including anchor-first packaging, the pilot lock where applicable, and separate medium review. Complete the [shared style compliance checklist](../draconia-illustration/references/style-compliance-checklist.md). Flag deviations before recommending the candidate; revise using the locked preset instead of silently switching styles. Do not treat internal review as author approval.
