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

## 작동 원칙

1. 사실, 주장, 수치와 고유명사를 새로 만들거나 삭제하지 않습니다.
2. 코드 블록, 인라인 코드, URL, 링크 대상, 경로와 직접 인용을 그대로 둡니다.
3. 원문의 장르, 격식 수준과 작성자 관점을 유지합니다.
4. 탐지 근거가 있는 부분만 고치고, 전체를 새로 쓰지 않습니다.
5. 결정적 검사와 의미 감사를 모두 통과한 결과만 완료로 표시합니다.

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
