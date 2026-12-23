# srs

프로젝트의 **소프트웨어 요구사항 명세서(SRS)** 를 한국어 md로 만드는 에이전트 스킬입니다. 같은 폴더를 Claude Code, Codex, Antigravity(`agy`)에서 그대로 씁니다.

- 기획서, 회의 메모, 대화, 기존 코드에서 이해관계자 니즈를 뽑아 인터페이스·기능·품질·제약 요구사항으로 옮깁니다.
- 기능은 유스케이스로 씁니다. 시나리오 목록(Basic / Optional / Exceptional), 선행·후행조건, Flow of Events까지 들어갑니다.
- 품질은 ISO/IEC 25010 특성으로 고르고 QA 시나리오 6요소로 측정할 수 있게 씁니다.
- 모르는 값은 지어내지 않고 `TBD-nn`으로 남겨, 정해야 할 사람과 제안값을 함께 정리합니다.
- 검사 스크립트가 ID, Actor와 외부 엔티티의 일치, 첫 Step 주어, 추적 누락, 모호한 표현을 점검합니다.

결과물의 모습은 [examples/study-room-srs.md](examples/study-room-srs.md)에서 볼 수 있습니다.

## 설치

### 한 번에 설치 (권장)

[`skills` CLI](https://github.com/vercel-labs/skills)로 세 에이전트에 한꺼번에 설치합니다. Node.js가 필요합니다.

```bash
npx skills add RainDrop3-skills/srs -g -a claude-code codex antigravity antigravity-cli -y
```

### 직접 clone

각 에이전트가 스킬을 읽는 폴더는 다음과 같습니다.

| 에이전트 | 스킬 폴더 |
|---|---|
| Claude Code | `~/.claude/skills/` |
| Codex | `~/.agents/skills/` |
| Antigravity CLI (`agy`) | `~/.agents/skills/` |
| Antigravity IDE | `~/.gemini/config/skills/` |

한 곳에 clone하고 나머지 폴더에는 링크를 겁니다. 쓰는 에이전트가 하나뿐이면 그 폴더에 clone만 하면 됩니다.

```bash
# macOS / Linux
git clone https://github.com/RainDrop3-skills/srs.git ~/.agents/skills/srs
mkdir -p ~/.claude/skills ~/.gemini/config/skills
ln -s ~/.agents/skills/srs ~/.claude/skills/srs
ln -s ~/.agents/skills/srs ~/.gemini/config/skills/srs
```

```powershell
# Windows PowerShell (Junction은 관리자 권한이 필요 없습니다)
git clone https://github.com/RainDrop3-skills/srs.git "$env:USERPROFILE\.agents\skills\srs"
New-Item -ItemType Directory -Force "$env:USERPROFILE\.claude\skills", "$env:USERPROFILE\.gemini\config\skills" | Out-Null
New-Item -ItemType Junction -Path "$env:USERPROFILE\.claude\skills\srs" -Target "$env:USERPROFILE\.agents\skills\srs"
New-Item -ItemType Junction -Path "$env:USERPROFILE\.gemini\config\skills\srs" -Target "$env:USERPROFILE\.agents\skills\srs"
```

### 필요한 것

검사 스크립트에는 Python 3이 필요합니다. 외부 패키지는 쓰지 않습니다.

## 사용

프로젝트 폴더에서 에이전트에게 이렇게 말하면 됩니다.

- "이 기획서로 SRS 만들어줘"
- "지금 코드 보고 요구사항 명세서 뽑아줘"
- "docs/SRS.md 검토만 해줘. 고치지는 말고"
- "TBD-03은 3초로 정했어. SRS에 반영해줘"

검사만 직접 돌릴 수도 있습니다.

```bash
python scripts/check_srs.py docs/SRS.md
```

## 구조

| 경로 | 내용 |
|---|---|
| `SKILL.md` | 작성·검토·개정 절차 (에이전트가 읽는 지침) |
| `references/writing-rules.md` | 문장 구조, 명세 요건 8가지, 피할 표현, 유형 구분 |
| `references/use-case.md` | Actor, 유스케이스 병합·분리, 시나리오, Flow of Events 규칙 |
| `references/quality.md` | 품질 특성, 우선순위, QA 시나리오 |
| `references/gap-checklist.md` | 자주 빠지는 요구사항 점검표 |
| `templates/srs.md` | SRS 양식 |
| `examples/study-room-srs.md` | 작성 예시 |
| `scripts/check_srs.py` | 형식·연결·표현 검사 |

## 기준

- 요구사항 유형, 문장 규칙, 유스케이스 명세, QA 시나리오는 소프트웨어공학 강의와 ISO/IEC/IEEE 29148:2018, ISO/IEC 25010, ISO/IEC 25059를 바탕으로 정리했습니다.
- 업무 규칙(BR), 공유 데이터 정의, 검증 방법, 변경 이력과 ID 관리, 누락 점검표, TBD 관리는 실제 프로젝트에 쓰려고 더한 내용입니다.
- 문서 목차는 표준의 목차를 그대로 옮긴 것이 아닙니다.

## 한계

- 검사 스크립트는 `templates/srs.md` 구조만 읽습니다. 내용이 맞는지, 요구사항이 정말 필요한지는 사람이 확인해야 합니다.
- Mermaid에는 유스케이스 다이어그램이 없어 flowchart로 나타냅니다.
