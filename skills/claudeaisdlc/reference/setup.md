# --setup: 프로젝트에 거버넌스 스캐폴딩 설치

플레이북에서 "권고(skill)"를 "강제(hook)"로 바꾸는 파일들을 프로젝트에 넣습니다.
**모두 선택 사항**이며, 어떤 파일을 설치할지 `AskUserQuestion`(multiSelect)으로 묻고, 이미 있는 파일은 덮어쓰지 않습니다
(병합이 필요하면 diff 를 보여주고 확인받습니다).

| 항목 | 원본 (`<SKILL_DIR>/templates/project/`) | 설치 위치 | 효과 |
|---|---|---|---|
| 검증 블록 | `CLAUDE.verification.md` | `CLAUDE.md` 끝에 추가 | 완료 보고 전 build/test/lint 실행·출력 첨부 |
| verifier 서브에이전트 | `agents/verifier.md` | `.claude/agents/verifier.md` | Stage 4 새 컨텍스트 검증 |
| 리뷰 정책 | `REVIEW.md` | `REVIEW.md` (루트) | Stage 5 3-pass 리뷰 기준 |
| 테스트 보호 hook | `hooks/protect_tests.py` | `.claude/hooks/protect_tests.py` | `lock-tests on` 상태에서 테스트 파일 편집 차단 |
| 프로덕션 게이트 hook | `hooks/production_gate.py` | `.claude/hooks/production_gate.py` | `RELEASE_APPROVAL` 없이 prod 배포 명령 차단 |
| hook 등록 | `settings.hooks.json` | `.claude/settings.json` 에 병합 | 위 두 hook 을 `PreToolUse` 에 연결 |
| 모니터링 밴드 | `bands.yaml` | `aisdlc/bands.yaml` | Stage 6 밴드 단계 정의 |
| 에이전트 eval CI | `workflows/agent-evals.yml` | `.github/workflows/agent-evals.yml` | CLAUDE.md·.claude/** 변경 시 eval 회귀 |

## 절차

1. 프로젝트 루트와 기존 파일 존재 여부를 확인합니다.
2. 설치 항목을 묻습니다. 기본 추천: 검증 블록, verifier, REVIEW.md, 두 hook.
3. 파일을 복사합니다. `.claude/settings.json` 이 이미 있으면 `hooks.PreToolUse` 배열에 **항목만 추가**합니다.
4. hook 은 `python` 으로 실행됩니다. Windows 에서 `python` 이 PATH 에 없으면 `settings.json` 의 명령을 `py` 로 바꿉니다.
5. 설치 후 확인:
   - `python .claude/hooks/protect_tests.py < /dev/null` 이 0으로 끝나는지 (입력 없으면 통과)
   - Claude Code 에서 `/hooks` 로 등록 여부 확인을 안내합니다.
6. 설치한 파일을 커밋할지 묻습니다: `aisdlc: governance scaffolding`

## 조직 단위로 강제하려면

개인/팀 설정(`.claude/settings.json`)은 엔지니어가 끌 수 있습니다. 꺼지면 안 되는 hook 은
**managed settings**(`allowManagedHooksOnly: true` 등)로 배포해야 한다고 안내합니다 — 이는 관리자 권한 작업이므로
스킬이 직접 하지 않습니다. 참고: code.claude.com/docs/en/settings
