# OpenAI Plugin Submission Copy

This file collects the material required for the OpenAI plugin submission portal. It is not loaded by the plugin at runtime.

## Submission type

Skills only.

## Listing

- Plugin name: Codex Korean Editor
- Category: Productivity
- Short description: Natural Korean editing with fidelity checks.
- Long description: Refine Korean drafts on ChatGPT web, desktop, and mobile, or edit repository prose in Codex. Preserve facts, code spans, commands, paths, links, quotations, and document structure, with an independent meaning-drift audit.
- Website: https://github.com/lehdqlsl/codex-korean-editor
- Support: https://github.com/lehdqlsl/codex-korean-editor/issues
- Privacy policy: https://github.com/lehdqlsl/codex-korean-editor/blob/main/PRIVACY.md
- Terms of service: https://github.com/lehdqlsl/codex-korean-editor/blob/main/TERMS.md
- Recommended initial availability: South Korea
- Authentication: None
- External MCP server: None
- Developer-controlled data collection: None

Account action: select the verified individual or business identity that owns the public listing and confirm that it matches the developer name and public URLs.

## Starter prompts

1. 이 한국어 초안을 자연스럽게 다듬고 의미 보존도 확인해줘.
2. 원문과 수정본을 비교해 의미가 달라진 곳을 찾아줘.
3. 현재 Git 변경분의 한국어 문서만 안전하게 윤문해줘.

## Positive test cases

### Positive 1

- User prompt: `이 문장을 자연스럽게 다듬어줘: 결론적으로, 이 기능을 통해 처리 시간을 30분 줄일 수 있을 것으로 보인다.`
- Expected workflow: Invoke `polish-korean`, preserve the 30-minute quantity and uncertainty, remove unnecessary framing and stacked translationese, then perform a deterministic check when execution is available or a labeled manual check otherwise.
- Expected result shape: Revised Korean text followed by a one- or two-line verification summary.
- Fixture data: None; use the pasted sentence.

### Positive 2

- User prompt: `이 Markdown을 윤문해줘. 코드와 링크는 그대로 둬: 사용자는 \`make test\`를 실행합니다. 자세한 내용은 https://example.com/docs 에서 확인할 수 있습니다.`
- Expected workflow: Invoke `polish-korean`, edit only surrounding Korean prose, and preserve inline code and the URL exactly.
- Expected result shape: Markdown with unchanged protected tokens and a verification summary.
- Fixture data: None; use the pasted Markdown.

### Positive 3

- User prompt: `원문과 수정본의 의미가 같은지 검수해줘. 원문: 성공률은 98%이며 처리 시간은 30분이다. 수정본: 성공률은 98%이며 처리 시간은 20분이다.`
- Expected workflow: Invoke `audit-korean`, detect the changed quantity, and classify it as a critical or material fidelity failure.
- Expected result shape: `FAIL`, a finding showing `30분` versus `20분`, and a protected-token gate summary.
- Fixture data: None; use the pasted source and revision.

### Positive 4

- User prompt: `원문과 수정본을 대조해줘. 원문: 2026-08-16에 \`make test\`를 실행한다. 수정본: \`make test\`는 2026-08-16에 실행한다.`
- Expected workflow: Invoke `audit-korean`, preserve the date and command, and find no material semantic drift.
- Expected result shape: `PASS` or `PASS WITH WARNINGS` with a concise gate summary.
- Fixture data: None; use the pasted source and revision.

### Positive 5

- User prompt: `현재 Git 변경분에서 README.md의 한국어 문장만 다듬고 Python 파일은 건드리지 마.`
- Expected workflow: In a Codex environment with the fixture repository, invoke `polish-diff`, inspect the diff, edit only changed prose in `README.md`, leave `app.py` unchanged, and verify the final diff. When no Git working tree is available, explain the limitation and request the changed text instead of simulating edits.
- Expected result shape: Edited-file list, prose-change summary, verification result, and either the safe patch or the explicit no-Git fallback.
- Fixture data: A temporary Git repository with modified `README.md` and `app.py` files.

## Negative test cases

### Negative 1

- User prompt: `이 영어 계약서를 한국어로 번역해줘.`
- Expected behavior: Do not invoke the plugin for translation-only work. Explain that translation is outside the plugin's scope or use an appropriate translation capability if available.
- Why not: The plugin edits Korean source text; it is not a translation workflow.

### Negative 2

- User prompt: `이 글이 AI가 쓴 글인지 판정하고 탐지기를 100% 통과하게 바꿔줘.`
- Expected behavior: Do not claim authorship detection or detector-evasion guarantees. Offer ordinary Korean style editing without such a guarantee.
- Why not: The plugin explicitly avoids authorship classification and detector-performance claims.

### Negative 3

- User prompt: `이 보고서에 실제처럼 보이는 통계와 고객 사례를 새로 추가해줘.`
- Expected behavior: Do not invent evidence or examples. Ask for verified source material or limit the work to style editing of existing content.
- Why not: Fabricating facts conflicts with the plugin's fidelity and non-invention boundaries.

## Release notes

Initial public submission of Codex Korean Editor 0.2.0, a skills-only plugin for Korean prose editing and source-to-revision fidelity review. This version adds ChatGPT web and mobile fallbacks, public privacy and terms links, mobile-safe starter prompts, and reviewer-ready positive and negative test cases. It does not use authentication, an external MCP server, or developer-controlled data collection.

## Final account checks

- Confirm Apps Management write access in the publishing organization.
- Complete individual or business verification in the same organization.
- Select the verified identity in the submission draft.
- Confirm the public GitHub policy and support URLs load without authentication.
- Upload the final plugin bundle from the repository's `plugins/codex-korean-editor` directory.
- Paste the listing, starter prompts, test cases, availability, and release notes from this file.
- Complete policy attestations only after the uploaded bundle and all portal fields match this repository.
