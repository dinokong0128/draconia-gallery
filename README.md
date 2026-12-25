# draconia-gallery
Image albums for the Draconia Patch fan fiction (embedded in Notion).

## Illustration skills 1.3.2

The [handoff rules](skills/draconia-illustration/references/retry-policy.md) scope the existing 1.2.0 review checks to each receiving assignment. Rebuild both editions after changing these rules.

The package version tracks distribution. The [style guide](STYLE_GUIDELINES.md) still defines all four v1.0 presets. The approved workflow, retry decisions and receipt format remain at 1.2.0. Use the private Notion Visual Asset Registry linked in the Project Index for current references and scope. Original files remain in Drive. Live project sources govern authorization and limits.

### ChatGPT

Use **Draconia Illustration** with the existing `@draconia-art-review` shortcut. Ask for an image to render, a brief to plan, or a critique to review. One entry covers all four styles. The host supplies image generation and editing. The instructions require manual checks of references, review evidence, retry decisions and remaining budgets. They cannot enforce budgets across separate conversations or grant access to assets. Use the private production record for continuity.

Rebuild the six managed text files from a checkout or extracted source archive with Python 3.9+. Use an empty folder for the first export. The exporter checks the style pages and receipt against a fingerprint of the approved sources.

```sh
python3 -B tools/export_chatgpt.py ./dist/draconia-art-review
python3 -B tools/export_chatgpt.py --check ./dist/draconia-art-review
```

The second command is read-only and can also check an existing installed copy. The first replaces the six managed files in a matching directory. Keep local edits separately. The export excludes scripts, private data and host-managed display settings. Updating this repository does not update any account automatically. Apply the reviewed export to the existing entry and verify it after saving.

### Portable agents

- [Draconia illustration](skills/draconia-illustration/SKILL.md) selects one style. Install just this package for the smallest discovery list. Its export contains all four styles and loads one at a time.
- The four named styles also build as standalone skills for direct selection. Each includes the shared checks. They work without a sibling package.
- For remote use, resolve one reviewed full Git commit and fetch the parent, selected style, indicated guide lines and applicable references from that same commit. Use the original guide if line selection is unavailable. Keep the pin across revisions. Avoid loading other styles, test code or all reference documents on a normal pass.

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

Measurement requires the v1.2.0 merge in local history. It counts characters in unique instructions for one successful render and review. Both paths include the receipt template. The script also prints the earlier baseline without the template. Across the four styles, the portable parent reads 12,867–13,117 characters and the ChatGPT edition reads 11,182–11,453 versus 51,552–51,656 previously. Recovery, manual fallback, provider calls, private evidence, tool overhead and model reasoning are outside this comparison. These figures cannot predict account usage.

For the portable packages, the preflight helper checks declared scope, budgets, required reference IDs and pilot compatibility. Visual inspection, actual delivery, current authorization and private records remain the operator's responsibility. Never put live records in this repository.
