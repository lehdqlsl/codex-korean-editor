---
name: polish-diff
description: Polish Korean prose in the current Git working tree or branch diff while leaving code and machine-generated files untouched. Use when the user asks to refine, humanize, or 자연스럽게 다듬기 for changed README files, Markdown documentation, release notes, issue templates, PR copy, comments, or other Korean-facing repository text. Do not use for ordinary code refactoring or broad repository-wide rewriting without a requested diff scope.
---

# Polish Diff

Refine only the human-facing Korean prose already inside the requested Git change set.

## Workflow

1. Read applicable `AGENTS.md` files and repository instructions before inspecting or editing.
2. Run `git status -sb` and inspect the relevant diff. Default to unstaged and staged working-tree changes; use a branch comparison only when the user names or implies one.
3. Read `references/repository-writing.md`.
4. Build an explicit file list.
   - Include prose-oriented files such as Markdown, MDX, text, AsciiDoc, reStructuredText, and requested localized resource files.
   - Exclude source code, generated files, lockfiles, vendored content, snapshots, migrations, fixtures, and received third-party documents unless the user names them.
5. Snapshot each target before editing. Touch only changed prose or prose directly required to keep a changed paragraph coherent.
6. Preserve headings, anchors, frontmatter keys, code fences, inline code, shell commands, paths, URLs, link targets, tables, issue references, version strings, names, dates, and quantities.
7. Apply the smallest useful patch with the repository's required editing method.
8. For every edited file, compare the snapshot with the revision using `../../scripts/verify_fidelity.py`. Resolve failures before continuing.
9. Re-read the final diff. Confirm that no code, configuration, generated output, or unrelated user change was modified.
10. Run repository-prescribed documentation checks when they exist. Otherwise run this plugin's tests only when plugin files were changed.
11. Report edited files, the kinds of prose changes made, and verification results. Do not claim completion if a required repository check failed.

## Strict Review

When the user requests strict review or the diff contains high-stakes external copy, delegate two read-only reviewers after editing: one checks semantic fidelity against the pre-edit snapshots, and one checks consistency across files. Keep file edits in the main thread and reconcile the findings there.

## Resources

- `references/repository-writing.md`: file selection and repository-safe editing rules.
- `../../scripts/verify_fidelity.py`: deterministic protected-token and structure gate.
