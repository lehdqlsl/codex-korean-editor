# Repository-safe Korean editing

## Select files deliberately

Include files whose primary purpose is human communication:

- `README*`, `*.md`, `*.mdx`, `*.txt`, `*.rst`, `*.adoc`;
- release notes, issue templates, pull request templates, and contributor guides;
- localized message catalogs only when the user explicitly includes them.

Exclude by default:

- application and test source code;
- JSON, YAML, TOML, XML, environment files, and generated configuration;
- lockfiles, migrations, snapshots, fixtures, vendored content, and build output;
- received customer or third-party originals;
- files outside the requested diff.

Prose inside source-code comments is out of scope unless the user explicitly asks to edit comments.

## Preserve document contracts

Treat these as protected even when they look like ordinary prose:

- frontmatter keys and machine-readable values;
- Markdown and HTML anchors;
- code fences and their language labels;
- inline code, commands, flags, environment variables, and placeholders;
- file paths, package names, API fields, identifiers, issue numbers, and commit hashes;
- URL destinations and Markdown link targets;
- table delimiters, column count, and row ordering;
- warning levels such as MUST, SHOULD, required, optional, deprecated, and experimental;
- version constraints, dates, counts, percentages, prices, and units;
- direct quotations, policy language, and legal citations.

Visible link labels may be edited only when their meaning remains the same. Never edit a URL merely to make surrounding prose prettier.

## Patch discipline

1. Inspect the exact diff before editing.
2. Snapshot target files so post-edit validation compares against the user's current work, not only `HEAD`.
3. Keep edits inside changed paragraphs unless a neighboring sentence must change for grammar.
4. Preserve existing line wrapping unless wrapping itself is the problem.
5. Apply a small patch and inspect the diff again.
6. Run the fidelity gate for each file.
7. Run repository-specific documentation checks.

Do not stage, commit, push, or open a pull request unless the user also requests publication.

## Review standard

A successful diff:

- reads naturally without erasing the author's register;
- contains no unrelated cleanup;
- preserves all technical contracts and factual atoms;
- passes repository instructions and available documentation checks;
- can be explained by a short list of concrete prose improvements.
