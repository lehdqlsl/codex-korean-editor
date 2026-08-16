# Codex Korean Editor

Codex가 작성하거나 수정한 한국어를 자연스럽게 다듬고, 의미가 달라지지 않았는지 검증하는 Codex 전용 플러그인입니다.

일반적인 "AI 티 제거"보다 업무 산출물의 안전한 편집에 초점을 둡니다. 수치, 날짜, URL, 코드, 명령어, 파일 경로, 인용문과 Markdown 구조를 보호하면서 문체와 리듬만 다듬습니다.

## 제공 스킬

- `$polish-korean`: 붙여넣은 글이나 지정한 파일의 한국어 표현을 윤문합니다.
- `$polish-diff`: 현재 Git 변경분에서 사람이 읽는 한국어 문서만 찾아 다듬습니다.
- `$audit-korean`: 원문과 윤문본을 비교해 의미 변화와 보호 요소 손실을 점검합니다.

## 설치

Codex CLI에서 이 저장소를 플러그인 마켓플레이스로 추가한 뒤 플러그인을 설치합니다.

```text
codex plugin marketplace add https://github.com/lehdqlsl/codex-korean-editor.git
codex plugin add codex-korean-editor@codex-korean-editor
```

설치 후 새 세션을 열고 자연어로 요청하거나 스킬을 직접 지정합니다.

```text
$polish-korean 이 초안을 고객에게 보내기 좋은 자연스러운 한국어로 다듬어줘.
$polish-diff 현재 변경분의 README와 설계 문서만 윤문해줘.
$audit-korean original.md와 revised.md 사이의 의미 변화를 검사해줘.
```

## ChatGPT 웹·모바일

`polish-korean`과 `audit-korean`은 붙여넣은 텍스트와 업로드한 문서를 대상으로 ChatGPT 웹·모바일에서도 사용할 수 있도록 설계했습니다. 로컬 스크립트를 실행할 수 없는 환경에서는 같은 보호 규칙으로 수동 검증하고, 결과에 검증 방식을 표시합니다.

`polish-diff`는 Git 작업 트리와 로컬 저장소 도구가 필요한 Codex 전용 기능입니다. 모바일에서 Git 문서 편집을 요청하면 저장소를 수정한 것처럼 동작하지 않고, 사용자가 제공한 텍스트나 파일을 `polish-korean`으로 처리합니다.

GitHub 마켓플레이스 설치는 로컬 개발·테스트용입니다. ChatGPT 모바일 설치는 OpenAI의 공개 Plugins Directory에 승인·게시된 버전을 사용합니다.

## 작동 원칙

1. 사실, 주장, 수치와 고유명사를 새로 만들거나 삭제하지 않습니다.
2. 코드 블록, 인라인 코드, URL, 링크 대상, 경로와 직접 인용을 그대로 둡니다.
3. 원문의 장르, 격식 수준과 작성자 관점을 유지합니다.
4. 탐지 근거가 있는 부분만 고치고, 전체를 새로 쓰지 않습니다.
5. 실행 환경이 지원하면 결정적 검사와 의미 감사를 모두 수행합니다. 지원하지 않으면 동일 항목을 수동 검수하고 그 사실을 명시합니다.

## 로컬 검증

추가 패키지 없이 Python 표준 라이브러리만 사용합니다.

```text
python3 -m unittest discover -s plugins/codex-korean-editor/tests -v
python3 plugins/codex-korean-editor/scripts/scan_korean_style.py sample.md
python3 plugins/codex-korean-editor/scripts/verify_fidelity.py original.md revised.md
```

## 범위

이 플러그인은 한국어 문체 편집기입니다. AI 작성 여부를 판정하거나 탐지기 통과를 보장하지 않습니다. 맞춤법 검사, 사실 확인, 번역도 별도 요청이 없는 한 수행하지 않습니다.

## 배경과 라이선스

이 프로젝트는 [epoko77-ai/im-not-ai](https://github.com/epoko77-ai/im-not-ai)의 문제의식에서 영감을 받았지만, 포크가 아닌 독립 구현입니다. 원본의 코드와 규칙 파일을 복사하지 않았습니다.

MIT License로 배포합니다.
