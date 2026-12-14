---
name: claudeaisdlc
description: >-
  Anthropic "AI-Native SDLC Playbook"의 6단계(Plan → Design → Build → Test → Deploy → Maintain)를
  Claude Code 안에서 실제로 진행하는 워크플로 스킬입니다. 아이디어·티켓·장애 설명을 받아 intent.md를 만들고,
  단계마다 산출물(spec.md, plan.md, test-report.md, review.md, release.md, maintain.md)을 커밋하며
  사람의 승인 게이트를 거쳐 다음 단계로 넘어갑니다. "aisdlc", "/aisdlc", "claudeaisdlc",
  "AI-native SDLC로 진행해줘", "intent.md 만들어줘", "이 기능 SDLC 6단계로 진행", "aisdlc --status",
  "장애 내용으로 intent 만들어줘" 같은 요청에 사용하세요.
argument-hint: "[아이디어 설명 | --status | --resume | --stage <1-6> | --scope <full|feature|bugfix|poc> | --setup | --from-incident <설명>]"
license: MIT
---

# claudeaisdlc — AI-Native SDLC 6단계 진행 스킬

Anthropic의 *The AI-Native SDLC Playbook* 을 **실행 가능한 절차**로 옮긴 스킬입니다.
진행 방식(상태 파일, 감사 로그, 단계별 규칙의 지연 로딩, scope별 단계 선택)은
AWS `awslabs/aidlc-workflows` 의 구조를 참고했습니다.

핵심 아이디어는 하나입니다.

> **각 단계는 버전 관리되는 산출물 하나를 커밋하며 끝나고, 다음 단계는 그 산출물을 읽으며 시작합니다.**
> 산출물의 사슬(intent → spec → plan → diff+tests → review → release)이 곧 감사 기록(audit trail)입니다.

## 핵심 원칙 (반드시 준수)

1. **사람이 게이트를 쥡니다.** 각 단계가 끝나면 반드시 승인 게이트(아래 "게이트 절차")를 열고 답을 기다립니다.
   승인 없이 다음 단계로 넘어가지 않습니다. 사용자가 "끝까지 자동으로"라고 명시한 경우에도
   **Stage 3 구현 시작 전(plan 승인)** 과 **Stage 5 프로덕션 배포**는 반드시 멈춥니다.
2. **산출물이 먼저, 코드는 나중.** `plan.md`가 승인되기 전에는 소스 코드를 한 줄도 수정하지 않습니다.
3. **에이전트는 프로덕션 게이트를 넘지 않습니다.** 배포 명령, `main` 직접 push, 운영 자격증명 사용은 하지 않습니다.
   준비(릴리스 노트, 롤백 절차, PR)까지만 합니다.
4. **검증의 증거는 툴체인 출력입니다.** "테스트 통과"라고 쓰지 말고 실제로 실행한 명령과 출력 원문을 붙입니다.
5. **버그 수정은 실패하는 테스트가 먼저입니다.** 재현 테스트를 먼저 만들고 실패를 확인한 뒤, 테스트는 고치지 않고 코드를 고칩니다.
6. **단계 규칙은 필요할 때만 읽습니다.** 현재 단계의 `reference/stage-N-*.md` 만 읽어 컨텍스트를 아낍니다.
7. **한국어 경어체**로 소통하고, 산출물도 한국어로 작성하되 기술 용어는 영어 원어를 유지합니다.

## 디렉토리 구조 (이 스킬)

```
claudeaisdlc/
├── SKILL.md                      # 지금 이 파일: 진행자(conductor) 규칙
├── reference/                    # 단계별 상세 규칙 (해당 단계에서만 읽음)
│   ├── stage-1-plan.md
│   ├── stage-2-design.md
│   ├── stage-3-build.md
│   ├── stage-4-test.md
│   ├── stage-5-deploy.md
│   ├── stage-6-maintain.md
│   └── setup.md                  # --setup: 거버넌스 스캐폴딩 설치
├── templates/                    # 단계 산출물 템플릿
│   ├── intent.md  spec.md  plan.md  test-report.md
│   ├── review.md  release.md  maintain.md
│   └── project/                  # --setup 으로 프로젝트에 복사하는 파일들
│       ├── CLAUDE.verification.md  REVIEW.md  bands.yaml
│       ├── agents/verifier.md
│       ├── hooks/protect_tests.py  hooks/production_gate.py
│       ├── settings.hooks.json
│       └── workflows/agent-evals.yml
└── scripts/aisdlc.py             # 상태·감사 로그 헬퍼 (Python 표준 라이브러리만 사용)
```

`<SKILL_DIR>` 은 이 SKILL.md가 있는 디렉토리를 뜻합니다. 스크립트는 `python <SKILL_DIR>/scripts/aisdlc.py ...` 로 실행합니다.
(Windows에서 `python` 이 없으면 `py` 를 사용합니다.)

## 프로젝트 안에 생기는 산출물 구조

플레이북의 권장대로 **제품 리포지토리 안의 한 폴더**를 intent home으로 씁니다.

```
<project-root>/
└── aisdlc/
    └── 20261214-claims-status/      # 작업 하나 = 폴더 하나 (<날짜>-<slug>)
        ├── state.md                 # 현재 단계·scope·게이트 상태 (스크립트가 관리)
        ├── audit.md                 # 누가 언제 무엇을 승인했는지 (append-only)
        ├── intent.md                # Stage 1
        ├── spec.md                  # Stage 2
        ├── plan.md                  # Stage 3
        ├── test-report.md           # Stage 4
        ├── review.md                # Stage 5 (리뷰 결과)
        ├── release.md               # Stage 5 (릴리스 노트·롤백)
        └── maintain.md              # Stage 6 (모니터링·교훈·후속 intent)
```

## Scope — 작업 크기에 따라 실행할 단계 고르기

AWS AI-DLC의 scope 개념을 6단계에 맞춰 단순화했습니다. 사용자가 지정하지 않으면 설명을 보고 제안한 뒤 확인받습니다.

| scope | 언제 | 실행 단계 |
|---|---|---|
| `full` | 운영까지 책임지는 신규 기능·서비스 | 1 → 2 → 3 → 4 → 5 → 6 |
| `feature` (기본값) | 일반 기능 추가·변경 | 1 → 2 → 3 → 4 → 5 |
| `bugfix` | 버그·장애 수정 | 1(짧게) → 3 → 4(실패 테스트 먼저) → 5 |
| `poc` | 실험·프로토타입 | 1 → 3 → 4 |

건너뛴 단계는 state.md에 `skipped` 로 기록되고, 다음 단계는 마지막으로 존재하는 산출물을 입력으로 씁니다
(예: `bugfix` 에서 Stage 3은 `spec.md` 대신 `intent.md` 를 읽습니다).

## 명령 (인자)

| 입력 예 | 동작 |
|---|---|
| `/claudeaisdlc 고객이 클레임 상태를 포털에서 직접 보게 하고 싶어요` | 새 작업 시작 → Stage 1 |
| `/claudeaisdlc --scope bugfix 결제 금액이 소수점에서 틀려요` | scope 지정해서 시작 |
| `/claudeaisdlc --status` | `aisdlc/` 아래 모든 작업의 단계·상태 표 출력 |
| `/claudeaisdlc --resume [폴더명]` | 진행 중인 작업을 state.md 기준으로 이어서 진행 |
| `/claudeaisdlc --stage 4` | 현재 작업의 특정 단계로 이동 (앞 단계 산출물이 없으면 경고 후 확인) |
| `/claudeaisdlc --from-incident <장애 설명/로그>` | Stage 6 진입: 진단 후 새 intent.md 를 만들어 루프 재시작 |
| `/claudeaisdlc --setup` | 프로젝트에 거버넌스 스캐폴딩 설치 (`reference/setup.md`) |

인자 없이 `aisdlc` 만 입력하면: 진행 중인 작업이 있으면 `--status` 를 보여주고 이어갈지 묻고,
없으면 "무엇을 만들고 싶으신지" 를 묻습니다.

## 진행 루프 (Conductor Loop)

```
1. 프로젝트 루트 확인 (git rev-parse --show-toplevel, 없으면 현재 디렉토리)
2. 인자 해석
   - 새 작업: python <SKILL_DIR>/scripts/aisdlc.py init "<제목>" --slug <영문-kebab-slug> --scope <scope>
              → 출력된 작업 폴더 경로를 이후 모든 단계에서 사용
              (제목은 한글이어도 되지만 slug 는 영문으로 지어 주세요. 예: claims-status)
   - --resume/--status: python <SKILL_DIR>/scripts/aisdlc.py status
3. 현재 단계 N 결정 (state.md 의 current_stage)
4. <SKILL_DIR>/reference/stage-N-*.md 를 읽고 그 절차대로 수행
   - 산출물은 <SKILL_DIR>/templates/ 의 템플릿을 바탕으로 작업 폴더에 작성
5. 게이트 절차 실행 (아래)
6. 승인 → 다음 실행 단계로 이동해 4로 / 수정 요청 → 같은 단계 재작업 / 중단 → 상태 저장 후 종료
7. 마지막 단계가 승인되면 완료 요약을 출력하고 종료
```

단계 사이에 장황한 진행 중계는 하지 않습니다. 사용자가 읽어야 할 것은 **산출물 요약과 게이트 질문**입니다.

## 게이트 절차 (모든 단계 공통)

1. 산출물을 작업 폴더에 저장합니다.
2. 산출물의 핵심을 5줄 이내로 요약하고, **사람이 판단해야 할 항목**(열린 질문, flagged concerns, 위험)을 따로 나열합니다.
3. `AskUserQuestion` 으로 묻습니다 (도구가 없으면 같은 선택지를 텍스트로 묻습니다).
   - **승인** — 산출물 확정, 다음 단계로
   - **수정 요청** — 무엇을 바꿀지 받아 같은 단계 재작업
   - **이 단계 건너뛰기** — 사유를 받아 `skipped` 기록 (Stage 3 plan 승인과 Stage 5 배포 승인은 건너뛸 수 없음)
   - **여기서 멈춤** — 상태 저장, 나중에 `--resume`
4. 응답을 기록합니다.
   ```
   python <SKILL_DIR>/scripts/aisdlc.py gate <작업폴더> <N> approve|revise|skip|stop --note "<사용자 응답 요지>"
   ```
5. **승인 시 커밋**: git 리포지토리이면 산출물을 커밋합니다 (push는 하지 않습니다).
   ```
   git add aisdlc/<작업폴더>/ && git commit -m "aisdlc(<slug>): stage N <산출물> 승인"
   ```
   Stage 3·4에서는 코드 변경도 같은 원칙으로 커밋합니다(단계 규칙 참고).
   커밋이 실패하거나(hook 거부 등) git이 아니면 그 사실만 알리고 계속합니다.

## 단계 요약 (상세는 reference 파일)

| 단계 | 입력 | 하는 일 | 산출물 | 게이트에서 사람이 보는 것 |
|---|---|---|---|---|
| 1 Plan | 아이디어/티켓/장애 | 분석가처럼 질문하며 브레인스토밍 | `intent.md` | 문제 정의·범위·제약이 맞는가 |
| 2 Design | intent.md | 요구사항+설계를 한 세션에, 조직 스킬/정책 적용 | `spec.md` | flagged concerns, 열린 질문 처리 |
| 3 Build | spec.md | 계획 먼저(plan mode) → 승인 → 구현 | `plan.md` + 코드 | 변경 파일·순서·위험·증명 방법 |
| 4 Test | plan.md + diff | 피드백 루프, 새 컨텍스트 검증(verifier) | `test-report.md` | 실제 테스트 출력, plan 대비 차이 |
| 5 Deploy | diff + 모든 산출물 | 3-pass 리뷰, PR, 릴리스·롤백 준비 | `review.md`, `release.md` | Important 발견사항, 배포 승인 |
| 6 Maintain | 운영 지표/장애 | 모니터링 밴드, 교훈, eval 추가, 후속 intent | `maintain.md` (+새 intent) | 후속 조치 우선순위 |

## 다른 스킬·도구와의 연동

- 프로젝트에 `CLAUDE.md` 가 있으면 매 단계 시작 시 그 규칙을 따릅니다.
- `.claude/skills/` 에 조직 정책 스킬(보안·브랜드·UX 등)이 있으면 Stage 2·5에서 **제약 조건**으로 적용하고, 적용한 스킬 이름을 산출물에 기록합니다.
- `.claude/agents/verifier.md` 가 있으면 Stage 4 최종 검증에 그 서브에이전트를 씁니다. 없으면 일반 서브에이전트에 같은 지시를 줍니다.
- `gh` CLI가 인증되어 있으면 Stage 5에서 PR 생성을 **제안**합니다 (생성 전 사용자 확인).

## 완료 시 출력

마지막 단계 승인 후 다음만 짧게 보여줍니다.

- 작업 폴더 경로와 산출물 목록
- 단계별 승인 시각 (audit.md 에서)
- 남은 열린 질문 / 후속 intent 가 있다면 그 경로
