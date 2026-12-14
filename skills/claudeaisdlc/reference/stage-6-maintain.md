# Stage 6 — Maintain: 루프 닫기 (maintain.md → 새 intent.md)

> 목표: 트리거가 사람 없이 Claude 를 호출하고, 발견한 것은 intent.md 로 파이프라인에 다시 들어갑니다.
> **탐지는 결정적(deterministic) 스크립트가, 진단은 Claude 가.** 밴드 단계가 Claude 의 권한을 정합니다.

## 진입 경로

1. **정상 진행**: `full` scope 에서 Stage 5 승인 후 → 운영 준비(모니터링 밴드·교훈·eval)
2. **`--from-incident <설명/로그>`**: 장애·알림·Slack 메시지·티켓에서 바로 진입 → 진단 후 새 intent
3. **스케줄/웹훅(헤드리스)**: CI 나 크론에서 `claude -p "/claudeaisdlc --from-incident ..."` 로 호출

## A. 운영 준비 (정상 진행)

1. release.md 의 "배포 후 확인할 지표"에서 **롤링 기준선이 안정적인 지표 하나**를 고릅니다
   (CI 테스트 실패율, 배포 후 5xx 비율, PR cycle time 등).
2. `<SKILL_DIR>/templates/project/bands.yaml` 을 바탕으로 밴드 설정을 제안합니다.
   - 1σ: 로그만 / 2σ: Claude 읽기 전용 진단 / 3σ: PR 또는 사전 승인된 runbook(롤백)만
   - 탐지 스크립트는 평균·표준편차 + Western Electric 규칙, **모델 없이** 동작해야 하며 단위 테스트를 갖습니다.
     프로젝트에 맞는 탐지 스크립트 작성을 원하면 별도 작업(새 intent)으로 제안합니다.
3. 이번 작업의 **교훈**을 정리합니다: 무엇이 예상과 달랐나, CLAUDE.md/스킬에 반영할 것.
4. 이번 작업에서 생긴 장애·회귀가 있다면 **eval 케이스**로 만들 것을 제안합니다 (`evals/<slug>.json`).
5. `<SKILL_DIR>/templates/maintain.md` 형식으로 `<작업폴더>/maintain.md` 저장.

## B. 장애 진입 (`--from-incident`)

1. 새 작업 폴더를 만듭니다: `python <SKILL_DIR>/scripts/aisdlc.py init "<장애 요약>" --scope bugfix --source incident`
2. **읽기 전용으로 진단**합니다: 로그, 최근 커밋·배포 diff(`git log`, `git diff`), 관련 코드.
   운영 시스템에 쓰기 작업을 하지 않습니다.
3. 심각도에 따라 행동을 제한합니다.
   - 2σ 상당(이상 징후): 진단만 → intent.md
   - 3σ 상당(명확한 장애) + 직전 배포가 원인으로 보임: **사전 승인된 롤백 runbook 실행을 사람에게 제안**합니다.
     실행은 사용자가 승인한 경우에만, runbook 에 정의된 명령으로만 합니다.
4. 진단 결과를 Stage 1 형식의 `intent.md` 로 씁니다.
   - Problem: 이상 징후와 **증거**(지표 값, 로그 발췌, 의심 커밋 SHA)
   - Proposed outcome: 지표가 밴드 안으로 돌아오고 재발 방지 테스트/eval 이 존재
   - Open questions: 확인 못 한 가설
5. Stage 1 게이트를 엽니다 → 이후 일반 bugfix 흐름 (3 → 4 → 5).
6. 수정이 배포되면 해당 장애를 eval 케이스로 추가하자고 제안합니다.

## C. 후속 intent

maintain.md 의 후속 조치 중 사용자가 "지금 진행"을 고른 항목은 새 작업 폴더로 `init` 하고 Stage 1 을 시작합니다.
이것이 플레이북이 말하는 **루프가 스스로 다음 일을 먹이는** 상태입니다.

## 게이트

- 승인자: 서비스 오너 / 온콜 엔지니어.
- 선택지: 승인(완료) / 수정 요청 / 후속 intent 지금 시작 / 멈춤.
- 사용자가 "기각(dismiss)"한 발견은 maintain.md 에 사유와 함께 남깁니다 — 밴드 튜닝의 근거가 됩니다.

## 측정

- 선행 지표: 밴드 이탈 → 트리아지 큐에 intent.md 가 올라오기까지 시간
- 후행 지표: 발견 중 머지된 수정으로 이어진 비율, 같은 유형 장애의 재발 횟수
