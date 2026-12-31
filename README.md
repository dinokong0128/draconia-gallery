# draconia-gallery
Image albums for the Draconia Patch fan fiction (embedded in Notion).

## Illustration skills 1.3.9

The [prompt rules](skills/draconia-illustration/references/prompt-rules.md) are the shared source for every prompt review. Edit them once here and redeploy both editions. The live project index selects the release. Match the installed package version and package commit, then use the installed files for routine work, including retries. Keep reading current project records for scope and assets. Use GitHub for maintenance and recovery of missing, stale or unverifiable files. A mismatch requires refreshing the complete package or using one verified source revision, without mixing files.

After the one unchanged retry, debug the prompt on each further unspecified rejection. Document a genuine ambiguity or conflict and make a substantive, compliant prompt change before using another remaining call. Never repeat a prior prompt at this stage. Hold if no such edit is available, the provider disallows revision, a specific refusal recurs or the outcome is uncertain. Never bypass restrictions. Prompt edits do not reset budgets. Each assignment allows up to five total calls. An authorized provider switch or explicit user correction to an existing generated candidate creates one linked new assignment at 0/5. Preserve predecessor history and explicit shared budgets; never use a new assignment to evade an unresolved safety refusal. Ordinary retries, agent prompt edits, restarts and duplicate messages do not reset the count.

Version 1.3.9 ships the same three validators in both editions. Run them for every submission and review. Preserve private evidence for each prompt check, physical file and retry. Reconcile unfinished records before continuing. Missing evidence cannot be inferred from past results.

Version 1.3.4 introduced a [separate hand review](skills/draconia-illustration/references/hand-review.md) on each candidate and edit. The validator checks the observations and candidate hash. A reviewer must inspect the pixels. Revalidate active pilots before resuming a batch on this version. Keep historical receipts with their original validator. No changes to preset wording or retry budgets.

The [handoff rules](skills/draconia-illustration/references/retry-policy.md) scope the existing 1.3.0 review checks to each receiving assignment. Rebuild both editions after changing these rules.

The package version tracks distribution. The [style guide](STYLE_GUIDELINES.md) still defines all four v1.0 presets. The approved workflow, retry decisions and receipt format use version 1.3.0. Use the private Notion Visual Asset Registry linked in the Project Index for current references and scope. Original files remain in Drive. Live project sources govern authorization and limits.

### ChatGPT

Use **Draconia Illustration** with the `@draconia-illustration` shortcut. The ChatGPT identifier now matches the portable package name. Ask for an image to render, a brief to plan, or a critique to review. One entry covers all four styles. The host supplies image generation and editing. The instructions require manual checks of references, review evidence, retry decisions and remaining budgets. They cannot enforce budgets across separate conversations or grant access to assets. Use the private production record for continuity.

Rebuild the fourteen managed files from a clean checkout with Python 3.9+. The ChatGPT entry is now named `draconia-illustration`. For a reviewed source archive add `--commit <full-sha>` to both commands. The installed package revision identifies this release. The historical style baseline is only for verifying those assets. Use an empty folder for the first export. The exporter checks the style pages and receipt against a fingerprint of the approved sources.

```sh
python3 -B tools/export_chatgpt.py ./dist/draconia-illustration
python3 -B tools/export_chatgpt.py --check ./dist/draconia-illustration
```

The second command is read-only and can also check an existing installed copy. The first writes the fourteen managed files under the new `draconia-illustration` identifier. For the ChatGPT rename, import the new entry, verify it is available as `@draconia-illustration`, then retire the legacy entry only after successful invocation. Do not keep both active as parallel masters. See [the migration procedure](tools/CHATGPT_MIGRATION.md). The export excludes private data and host-managed display settings. Updating this repository does not update the account-level skill by itself.

### Portable agents

- [Draconia illustration](skills/draconia-illustration/SKILL.md) selects one style. Install just this package for the smallest discovery list. Its export contains all four styles and loads one at a time.
- The four named styles also build as standalone skills for direct selection. Each includes the shared checks. They work without a sibling package.
- For remote recovery, resolve one reviewed full Git commit and fetch the parent, selected style, indicated guide lines and applicable references from that same commit. Use the original guide if line selection is unavailable. Keep the pin across revisions. Avoid loading other styles, test code or all reference documents on a normal pass.

### Build or install

For agents that can run local Python scripts, use Python 3.9+ and a Git checkout at the reviewed revision. Run these commands from the repository root after checking the commit against the revision you intend to deploy. The builder reads an allowlist, checks it against Git, and never contacts a service. Use a fresh output folder.

```sh
pin=$(git rev-parse HEAD)
python3 -B tools/package_skills.py build --commit "$pin" --dest ./dist
python3 -B tools/package_skills.py install --commit "$pin" --dest ./local-skills
python3 -B tools/package_skills.py verify --commit "$pin" --dest ./local-skills
```

Replace `./local-skills` with a supported agent skills directory for deployment. Append `--only draconia-illustration` to each command for the parent alone or specify any style folder name. Reload the agent as needed. For ZIP imports, use the individual archive supported by your host. Installation does not grant access to private assets or image providers.

To update or roll back, check out the desired reviewed commit, confirm the new pin, rerun install with `--update`, then verify. Close active users of the destination while updating. The installer checks managed files before replacement and rolls back ordinary move failures. Keep local edits, caches and private records outside these folders. Run scripts with `python3 -B` to avoid bytecode caches. A manifest detects drift against a trusted source checkout. It does not authenticate a downloaded archive.

### Validate

```sh
python3 -B -m unittest discover -s skills/draconia-illustration/scripts
python3 -B -m unittest discover -s tools
python3 -B tools/measure_skills.py
```

Measurement uses the historical baseline in local Git history. It includes prompt review and the receipt template, and excludes recovery and provider calls. It estimates character counts only.

The portable preflight helper checks declared scope, budgets, required references, pilot compatibility, both prompt reviews, the reviewed text and reference digest, and common age or name patterns. Operators verify meaning, authorization, visible content and actual delivery. ChatGPT uses the same checks with Python 3.9+. Keep live records private.

Record authorized corrections and switches even when dispatch is blocked. A new budget does not authorize submission or transfer. Preserve the active predecessor, all relevant provider decisions, shared limits and author stops. Never use an older candidate to omit later attempts. Follow the shared retry policy for clearance.

## Production asset lifecycle

Keep one authoritative full-resolution original for each approved asset. Promote selected files in place when possible; retain stable IDs, hashes, order, scope and required manifests rather than storing additional permanent copies. A duplicate checksum is necessary but not sufficient for removal: preserve locked and published originals, scoped references, active dependencies and every unique production record. Treat handoff ZIPs and review/transport derivatives as temporary after verified closure. Inspect archive members and preserve any unique required evidence before removal. Superseded candidates may be removed only after the approved replacement or retirement and dependency checks are recorded. Record the decision and actual result in the private authorized project audit trail; use recoverable trash rather than automatic permanent deletion. Consult the live project retention policy for exact scope and operational safeguards. This storage policy does not change the rendering, approval, review, retry or safety workflow, nor does it authorize changes to pinned skill releases.
