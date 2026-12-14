# Stage 4 — Test: 피드백 루프와 새 컨텍스트 검증 (test-report.md)

> 목표: 모든 세션은 사람이 보기 전에 스스로 자기 작업을 검증합니다.
> 그리고 에이전트를 조종하는 설정(CLAUDE.md·스킬·hook)도 코드처럼 회귀 테스트합니다.

## 두 가지를 구분합니다

| | 피드백 루프 | verifier 서브에이전트 |
|---|---|---|
| 언제 | 작업 내내, 필요한 만큼 반복 | 세션이 "끝났다"고 판단한 뒤 한 번 |
| 컨텍스트 | 구현한 세션 그대로 | **새 컨텍스트** — 코드를 만든 가정에 물들지 않음 |
| 역할 | 실패하면 고침 | 보고만 함, 고치지 않음 |

## 절차

1. **검증 명령 확인.** CLAUDE.md 의 Commands/Verifying 섹션을 읽습니다.
   없으면 프로젝트를 보고 build/test/lint 명령을 찾아 사용자에게 확인받습니다
   (예: `make test`, `npm test`, `pytest -q`, `./gradlew test`).
   한 번에 끝나는 단일 명령이 없으면 만들자고 제안합니다 (실패 시 non-zero 종료).
2. **정량 목표 설정.** spec.md 의 수용 기준과 plan.md 의 "증명" 항목을 체크리스트로 옮깁니다.
   예: "test_status.py 의 4개 상태 테스트 통과", "엔드포인트가 새 필드와 함께 200 반환".
3. **bugfix: 실패 테스트 먼저**
   1. 버그를 재현하는 테스트를 작성하고 실행해 **예상한 이유로 실패**하는지 확인합니다.
   2. 그 테스트를 먼저 커밋합니다: `aisdlc(<slug>): failing test for <버그>`
   3. 테스트 파일 잠금을 켭니다: `python <SKILL_DIR>/scripts/aisdlc.py lock-tests <작업폴더> on`
      (`--setup` 으로 protect_tests hook 이 설치돼 있으면 이 잠금이 실제로 편집을 차단합니다.)
   4. 테스트는 건드리지 않고 코드를 고쳐 통과시킵니다.
   5. 끝나면 잠금을 해제합니다: `... lock-tests <작업폴더> off`
4. **피드백 루프 실행.** build → test → lint 를 돌리고 실패하면 **코드를** 고쳐 다시 돌립니다.
   테스트를 삭제·skip·완화해서 통과시키지 않습니다.
5. **UI 작업**이면 브라우저/스크린샷 도구로 결과를 보고 목업과 비교해 2~3회 반복합니다.
6. **새 컨텍스트 검증.** 서브에이전트(Task/Agent 도구)를 띄웁니다.
   - `.claude/agents/verifier.md` 가 있으면 그것을, 없으면 `<SKILL_DIR>/templates/project/agents/verifier.md` 의
     본문을 프롬프트로 사용합니다.
   - 전달할 것: 작업 폴더 경로(spec.md, plan.md), 검증 명령. 구현 대화 내용은 전달하지 않습니다.
   - verifier 결과의 불일치 항목은 고친 뒤 4번부터 다시 돕니다.
7. `<SKILL_DIR>/templates/test-report.md` 형식으로 `<작업폴더>/test-report.md` 를 작성합니다.
   **실행한 명령과 출력 원문(마지막 30줄 정도)** 을 붙입니다. 요약만 쓰지 않습니다.

## 에이전트 설정 회귀 (선택, 권장)

이번 작업에서 CLAUDE.md, `.claude/skills/`, `.claude/agents/`, hook 을 바꿨다면:
- `evals/` 폴더가 있으면 해당 eval 을 돌려 결과를 test-report 에 포함합니다.
- 없으면 `--setup` 의 `agent-evals.yml` 도입을 제안합니다. (실제 과거 작업 20~50개를 eval 로 만드는 것이 출발점)

## 게이트

- 승인자: 코드 오너(사용자). 기계적 증거는 이미 붙어 있으므로 사람은 **의도와 위험**에 집중합니다.
- 승인 = 코드·테스트·test-report 커밋 → Stage 5 (poc scope 는 여기서 완료).

## 측정

- 선행 지표: 에이전트 작성 변경의 첫 CI 통과율
- 후행 지표: PR 당 리뷰 시간, change failure rate
