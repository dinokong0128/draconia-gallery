# Draconia Chronicles — Illustration Style Guidelines

Public, portable rendering guide for the Draconia Patch illustration series.

**Catalogue:** five approved v1.0 presets (1 January 2027).  
**Guide snapshot:** 1 January 2027.

**Workflow policy:** 1.3.0 — approved 26 December 2026. The frozen 1.0.0 baseline is commit `38ad34e861743be70ffdb5eb4469a018a5191cf6`. All five preset definitions remain at v1.0.

This file contains rendering instructions and style-consistency rules. It is not an asset registry, manuscript, approval record, or release authorization. The project's current approved visual references and scoped creative decisions remain authoritative for character identity, costumes, settings, and story continuity.

## Preset selection and chapter consistency

- Default to **Cinematic Anime**. Select another preset only on explicit author direction.
- Record the exact preset name and version before rendering an installment or illustration set. Keep that preset consistent across the sequence, including revisions, unless the author explicitly changes it.
- Apply one consistent rendering medium to all characters in a scene. Do not switch styles because of mood, cast size, framing, setting, renderer, or the rendering medium of a character-reference sheet.
- Apply the [prompt rules](skills/draconia-illustration/references/prompt-rules.md) to every illustration using the installed edition.
- Changes to a master rendering instruction or its governing benchmark set require a new preset version and author approval.

## Approved rendering presets

### Cinematic Anime — `cinematic-anime@1.0`

**Default.** Use the standalone anime rendering anchor and an appropriate dramatic or ensemble benchmark. At review, compare against both dramatic and ensemble boundaries.

**Master rendering instruction:**

> refined theatrical anime, clearly drawn facial contours, expressive stylized eyes, simplified but recognizable facial planes, deliberate layered cel shadows with selective soft gradients, clean grouped hair locks and fine accent strands, carefully drawn fabric and hands. Cinematic framing, atmospheric depth and rich environment detail may be realistic without changing the character medium. Maintain episode-specific facial proportions across wide ensemble scenes and close-ups. Avoid continuous realistic facial modeling, oil-painted faces, photoreal skin and exaggerated chibi anatomy.

### Romantic Painterly Anime — `romantic-painterly-anime@1.0`

**Explicit selection required.** Use the matching painterly-anime benchmark.

**Master rendering instruction:**

> refined romantic illustrated-novel anime, moderately stylized facial proportions and eyes, delicate drawn contours, soft blended skin shading supported by visible illustrative shapes, fine hair strands and richly rendered knitwear and fabric. Preserve recognizable anime identity and apparent maturity. Use gently modeled facial planes, not photographic skin, oil portrait realism or hard theatrical cel shadows. Lighting and atmosphere follow the scene; romance is not a mandatory subject.

### Classical Fantasy — `classical-fantasy@1.0`

**Explicit selection required.** Use applicable portrait rendering anchors and the matching ensemble benchmark.

**Master rendering instruction:**

> cinematic painterly fantasy realism combining classical oil portraiture and high-end digital fantasy illustration. Refined semi-realistic facial anatomy, subtly idealized features, expressive natural eyes, individually rendered hair strands, delicate dimensional skin shading, richly textured fabrics and intricate environments. Old Master-inspired composition, atmospheric lighting, dimensional soft shadows, sophisticated color harmony and immersive depth. Illustrative rather than photographic; avoid exaggerated anime features, heavy outlines, plastic CGI and excessive smoothing. Lighting and mood follow the scene; candlelight is not mandatory.

### Romantic Fantasy Realism — `romantic-fantasy-realism@1.0`

**Explicit selection required.** Use the matching realism benchmark.

**Master rendering instruction:**

> idealized near-photoreal cinematic fantasy illustration, natural facial anatomy and expressive eyes, virtually invisible drawn contours, nuanced realistic light on skin and hair, physically convincing velvet, lace and metals, optical depth and cinematic lens aesthetics. Preserve identity and episode-specific proportions; no face redesign, adultification, plastic CGI, beauty-filter smoothing or anime cel shadows. Photographic sophistication without requiring a literal photograph. Lighting, wardrobe and composition follow the scene.

### Watercolor Ink Anime — `watercolor-ink-anime@1.0`

**Explicit selection required.** Use the watercolor anchor for technique, 02 for faces and 03 for environments. Reserve 01 for explicitly requested realistic portraits.

**Master rendering instruction:**

> Refined, abstract watercolor-and-ink anime illustration. Delicate facial contours, finely drawn hair strands, expressive almond-shaped eyes and softly modeled facial features contrast with loose, mottled watercolor washes, translucent pigment blooms, wet-on-wet bleeding edges, granulation and expressive ink splatters. Use visible natural paper grain, selective detail and organic variation in pigment density. Favor a restrained dark academia palette with charcoal, muted emerald, warm parchment and dusty rose. Preserve the approved character identity, apparent age, anatomy, costume and scene composition. The result should resemble an expressive hand-painted illustration on artist's paper rather than a digitally filtered anime image.

## Reference hierarchy and application

Resolve and use the applicable current approved original references for every new render or revision. Each reference must have an explicit role:

| Reference role | Governs | Does not govern |
| --- | --- | --- |
| Standalone style anchor | Rendering medium, facial contour treatment, shading, eye stylization, hair and fabric rendering | Character identity, pose, costume, story event, incidental text |
| Matching style benchmark | Preset fidelity and visual boundaries for a comparable composition | New character or story decisions |
| Character identity sheet | Distinct face, hair, eyes, build, apparent maturity, proportions and relative scale | The medium of a mixed-cast narrative image |
| Costume/accessory reference | Approved wardrobe, event-specific appearance and props | Unrelated identity or style changes |
| Environment reference | Architecture, layout, atmosphere and continuity as applicable | Character rendering medium |

A standalone rendering anchor takes priority for the *medium* when a character, costume, or environment reference was rendered differently. The identity sheet still controls the character's identity and episode-specific proportions. Never replace an approved face with that of a style-anchor subject or copy incidental poses, decorations, backgrounds or labels.

Prioritize character rendering fidelity even when the environment is richly realistic. Reuse a suitable approved benchmark across the chapter, selecting the nearest composition benchmark where appropriate. When more than one benchmark defines the preset's boundaries, compare the result against all applicable examples during review.

### Everyday indoor portrait comparison

For a quiet, single-character indoor portrait, use the matching **A Quiet Afternoon v01** image from the current project registry as a secondary rendering comparison. Each style module identifies its own file. Keep the primary anchor and existing governing benchmarks in place. Compare the treatment of faces, hair, cloth and light without copying the subject, pose, props, setting or color cast. Keep identity and costume tied to their approved references. For other scene types, choose the closest applicable benchmark.

### Seated chess scenes and Pansy portraits

Use the matching **Pansy’s Move v01** portrait from the current registry as a secondary rendering comparison for indoor portraits of Pansy and seated chess scenes. For two players, check that both faces and uniforms share the selected medium. Preserve the original style anchors and governing examples. The scene brief controls expression, pose and piece placement. The portrait does not specify a game position.

### Outdoor groups and large ensembles

Use the matching **The Champions’ Picnic v01** secondary comparison from the live registry. Use the front row for outdoor groups and eight friends for large ensembles. Compare faces, hair and clothing at each distance. The approved identity sheets and scene brief still govern accessories, blocking and gestures.

## Pre-render checklist

1. Lock the intended preset and version for the illustration set.
2. Resolve the correct identity, costume, environment, style anchor and matching benchmark for the depicted moment. Retrieve and visually inspect their actual approved originals.
3. Identify the role of every reference. Verify that the selected renderer receives every required image; a link in a prompt or file access alone does not establish delivery.
4. If reference limits prevent delivery, use a verified alternative packaging method with a documented panel mapping or stop. Never omit a required reference, silently change the provider or preset, or substitute a generic design. Do not infer numeric reference weights from order or file count.
5. Use the unchanged master rendering instruction alongside the scene-specific brief. Preserve episode-specific visual continuity and the individual identities of all featured characters.
6. Record the preset/version, reference roles, actual inputs, available renderer settings, prompt revision and output identifier. Mark unavailable or unsupported settings rather than inventing them.

## Unspecified rejection during generation

On the first unspecified rejection (including `other`), inspect the full provider response and request. If the request is compliant, the provider permits resubmission, no usable image was returned and the authorized budget allows it, automatically retry **once unchanged**. Reuse the exact prompt, provider, model, preset, settings and ordered reference bytes. Record both attempts. Do not guess a cause or invent a prompt edit. After the one unchanged retry, debug the prompt on each further unspecified rejection. Document a genuine ambiguity or conflict and make a substantive, compliant prompt change before using another remaining call. Never repeat a prior prompt at this stage. Hold if no such edit is available, the provider disallows revision, a specific refusal recurs or the outcome is uncertain. Never bypass restrictions. Prompt edits do not reset budgets. A returned image still needs the full style and scene checks. Count the retry against the existing call limit. Follow the [shared illustration workflow](skills/draconia-illustration/SKILL.md) for every preset.

## Mandatory post-render style compliance

Before recommending a candidate, visually compare it with the selected preset's actual rendering anchor and benchmark(s), and with the applicable approved identity references.

- **Face and eyes:** appropriate facial anatomy, apparent maturity, recognition and degree of eye stylization.
- **Contours and shadows:** the selected preset's intended line treatment, facial planes, shadow shapes and gradients.
- **Surfaces and detail:** skin, hair, fabric and material rendering match the selected medium.
- **Within-image consistency:** every character belongs to the same visual medium; complex ensemble scenes do not become more realistic merely because they contain more characters.
- **Across-sequence consistency:** adjacent illustrations retain the same visual language, identity and episode-specific wardrobe continuity. Compare with the locked benchmark and already approved comparable artwork, not merely an isolated attractive result.
- **Composition and anatomy:** check the scene's action, character count, blocking, scale, expressions, hands, anatomy, props and setting against the intended moment.

Flag style leakage or drift and correct it before recommending a candidate. An attractive image produced in the wrong preset is not a successful render. A deliberately author-selected alternative is different from an unintended style deviation.

The style check is part of ordinary internal artwork review; it does not create a separate author approval gate or replace explicit approval of the exact final artwork.

## Style consistency safeguards (workflow 1.3.0)

Apply these safeguards across all five presets. The live project rules govern scope, approvals and any tighter attempt limits. Record the exact repository commit and use receipt version `1.3.0`.

1. Reserve a dedicated standalone primary rendering anchor attachment; if no dedicated anchor is defined, use the approved primary benchmark. Prefer it first and never tile it into an identity or environment board. Keep required style, identity, costume, and setting inputs; pack non-anchor inputs only with verified mapping and delivery. No implied numeric weights.
2. Use the nearest authorized **same-preset** benchmark. Avoid optional cross-preset illustration references for independent generation: describe their required staging in words instead. If a source image is mandatory (including direct conversion/correction), explicitly assign its staging-only role, preserve it, and check for medium leakage; do not omit required references.
3. Before bulk generation, produce one representative pilot and require an internal style PASS plus all ordinary scene/identity checks. Pin the pilot hash, style/policy versions, provider, governing settings and references, then gate the remaining scenes against that lock. Material changes require pilot revalidation. Standalone work uses the same candidate checks, without a bulk lock.
4. Assess actual medium independently of identity or composition. Compare character face/contours/shading/hair/materials at useful detail against the canonical anchor, nearest benchmark, locked pilot and adjacent same-preset work. Use the selected subskill's distinguishing criteria against adjacent presets. Record evidence and dispositions; a beautiful but wrong-medium image is not a PASS.
5. Use the shared [style consistency protocol](skills/draconia-illustration/references/style-consistency-protocol.md) and [compliance checklist](skills/draconia-illustration/references/style-compliance-checklist.md) for preflight, scored review, pilot lock and versioned provenance. After composition review, perform the [hand review](skills/draconia-illustration/references/hand-review.md) for every image and revision. A visual reviewer supplies the assessment; mechanical validation never certifies visual fidelity.
6. Treat test outputs as supplemental calibration evidence only, not canonical benchmarks or approved production assets. Keep production records and private refs in the authorized workspace.
7. Treat an authorized cross-model handoff as a new assignment per image. Tell the recipient to start at 0 of 5 calls (one initial call and up to four retries unless the author sets a tighter limit). Count only the new assignment’s submissions against its own limit. Keep them linked in the same private scene record. Preserve approved inputs, scope, explicit stops and shared limits. Recheck provider requirements independently. Never transfer work to evade a restriction. Reuse the receiving assignment ID on duplicate messages, restarts and prompt changes. Use “Handoff pending” before sending and “Handed off to [recipient]” once sent. Verify clearance before transferring. Apply the [shared retry policy](skills/draconia-illustration/references/retry-policy.md). Within the authorized budget of up to four retries per assignment (five total calls), the first unspecified rejection gets one identical resubmission after compliance and no-output checks. A specific refusal requires a permitted substantive correction. Further unspecified rejections require a newly debugged, distinct prompt for each permitted call. Stop on repeated or mixed specific refusals. A single-attempt instruction disables retries. Count each submission against both the assignment limit and any shared limit. An explicit user correction to an existing generated candidate starts a linked new assignment at 0/5; an authorized provider switch also starts a linked new assignment at 0/5. Preserve explicit shared budgets and all predecessor records. Agent prompt edits, retries, restarts and duplicate messages never reset a count. Never switch providers or start a new assignment to evade an unresolved safety refusal.

## Narrative illustration and lettering

For new installment illustration sets, plan ten distinct manuscript scenes in chronological order unless the author directs otherwise. Use readable dialogue balloons and/or narration boxes with exact approved manuscript wording and correct speaker attribution. Reserve space for lettering during composition, checking text, balloon tails and readability in the final artwork. Post-production lettering is acceptable. Recommend a lead or cover image while preserving chronological story order for inline illustrations.

Existing approved work is not retroactively changed by this guide.

## Scope and portability

These rules describe visual targets, not a guarantee that different rendering providers will behave identically. Model settings and reference-conditioning capabilities vary. Verify actual outputs against the approved benchmarks instead of assuming equivalent results from identical prompt text.

This public file deliberately excludes private asset links, original character-reference files, internal production records, unpublished manuscripts, and release details. Use separately authorized, current project assets when applying the guide.

Record authorized corrections and switches even when dispatch is blocked. A new budget does not authorize submission or transfer. Preserve the active predecessor, all relevant provider decisions, shared limits and author stops. Never use an older candidate to omit later attempts. Follow the shared retry policy for clearance.
