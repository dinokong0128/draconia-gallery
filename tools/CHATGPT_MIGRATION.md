# ChatGPT skill rename: legacy draconia-art-review → draconia-illustration

Package version: 1.3.8

## Target

- Display name: Draconia Illustration
- Skill identifier: `draconia-illustration`
- Invocation: `@draconia-illustration`
- Portable package identifier: `draconia-illustration`

## Safe replacement

1. Export the ChatGPT edition from the reviewed v1.3.8 commit into a directory named `draconia-illustration`.
2. Verify the generated `SKILL.md` frontmatter says `name: draconia-illustration` and verify all managed files against the export.
3. Import or add the new `draconia-illustration` entry in ChatGPT.
4. Confirm the new entry appears and successfully responds to `@draconia-illustration`.
5. Only after that verification, retire the legacy entry. Do not delete the old entry before the new one is working.
6. Confirm only one active Draconia Illustration skill remains, with the new identifier and package commit recorded in the Project Index.

## Preservation requirements

- Preserve the full workflow, all four rendering presets, validators, retry rules, references and approved project constraints.
- This is an identifier rename, not a behavior rewrite.
- Do not create a second independent master or leave both identifiers active indefinitely.
- Updating GitHub or building an export does not update the account-level ChatGPT installation by itself.
- If the ChatGPT UI does not support in-place identifier edits, add and verify the new entry first, then retire the old entry.

## Legacy reference

The old identifier is retained only in this migration document as the source identifier. All current package metadata and invocation instructions use `draconia-illustration`.
