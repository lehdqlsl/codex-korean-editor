---
name: audit-korean
description: Compare an original Korean text with an edited version to detect meaning drift, unsupported additions or deletions, register changes, and loss of protected facts or formatting. Use when the user asks to 검수, 의미 보존 확인, 원문 대조, 윤문 감사, before-and-after review, or to validate two Korean text/Markdown files. This is a read-only audit unless the user separately asks to fix the revision.
---

# Audit Korean

Audit a Korean revision against its source. Lead with concrete discrepancies, not a general writing critique.

## Workflow

1. Identify the source and revision unambiguously. If the user provides two files, state which is treated as the source.
2. Read `references/audit-rubric.md`.
3. Resolve this skill's directory and run `../../scripts/verify_fidelity.py <source> <revision> --format json` when file inputs are available. For pasted text, use a narrowly scoped temporary directory.
4. Compare the texts across four axes:
   - factual atoms and protected tokens;
   - claims, qualifiers, causality, and scope;
   - speaker stance, certainty, and register;
   - structure that carries meaning, including lists, headings, tables, and quotations.
5. Classify each discrepancy as `critical`, `material`, or `minor`. Cite the shortest source and revision spans needed to show the issue.
6. If the document is long or externally sensitive, delegate independent read-only passes for factual fidelity and discourse/register fidelity, then merge duplicate findings.
7. Return findings first. If there are none, state that no material drift was found and still report deterministic warnings such as a high change rate.

## Output

Use this compact shape:

1. Verdict: `PASS`, `PASS WITH WARNINGS`, or `FAIL`.
2. Findings ordered by severity, each with source, revision, why it matters, and the smallest safe correction.
3. Gate summary: protected tokens, structure, and change rate.

Do not rewrite the revision during an audit-only request.

## Resources

- `references/audit-rubric.md`: semantic comparison rubric and severity rules.
- `../../scripts/verify_fidelity.py`: deterministic protected-token and structure gate.
