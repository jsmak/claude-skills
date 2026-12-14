# Stage 1 — Plan: intent.md 작성

> 목표: 아이디어가 "누군가 정리해 주길" 기다리지 않게 합니다.
> 요청자의 말로, 한 번에, 다음 단계가 바로 읽을 수 있는 버전 관리 산출물로 의도를 남깁니다.

## 입력 경로

- **아이디어**: 사용자가 말로 설명
- **티켓**: Jira/GitHub Issue 링크·본문 (MCP 커넥터나 `gh issue view` 로 읽을 수 있으면 읽습니다)
- **장애**: `--from-incident` 또는 Stage 6에서 넘어옴 → "Problem"에 이상 징후와 증거를 씁니다

## 절차

1. **요청자의 말을 그대로 받습니다.** 형식 언어를 요구하지 않습니다.
2. **분석가처럼 질문합니다.** 한 번에 최대 3~4개, 이미 답이 나온 것은 다시 묻지 않습니다.
   `AskUserQuestion` 이 있으면 선택지형으로, 없으면 번호 목록으로 묻습니다.
   확인할 축:
   - 지금 무엇을 못 하는가 / 누가 불편한가 (Problem)
   - 무엇이 좋아지면 성공인가 — 가능하면 측정 가능한 문장 (Proposed outcome)
   - 영향받는 사용자·시스템 (Affected users and systems)
   - 지켜야 할 제약: 보안, 개인정보, 기존 인증, 성능, 일정, 기술 스택 (Constraints)
   - 범위 밖인 것 (Out of scope)
3. 리포지토리가 있으면 **관련 코드를 가볍게 훑어** 영향 시스템 항목을 구체화합니다 (수정 금지, 읽기만).
4. **scope를 확정합니다.** 시작할 때 정하지 않았다면 설명을 근거로 제안하고 확인받습니다.
   바뀌면 `python <SKILL_DIR>/scripts/aisdlc.py scope <작업폴더> <scope>` 로 기록합니다.
5. `<SKILL_DIR>/templates/intent.md` 를 바탕으로 `<작업폴더>/intent.md` 를 작성합니다.
   - `Author` 는 `git config user.name` (없으면 사용자에게 묻거나 "unknown")
   - 대답을 못 받은 항목은 지어내지 말고 **Open questions** 로 옮깁니다.
6. 요청자가 오해를 바로잡도록 요약을 보여주고 게이트를 엽니다.

## 품질 기준 (게이트 전에 스스로 확인)

- [ ] Problem 에 "해결책"이 아니라 "현재의 고통"이 적혀 있다
- [ ] Proposed outcome 이 검증 가능한 문장이다 (예: "포털에서 상태·다음 단계·예상일이 보인다")
- [ ] Constraints 가 최소 1개 이상 명시되어 있다 (없다면 "없음 — 확인함" 이라고 명시)
- [ ] 추측한 내용이 사실처럼 적혀 있지 않다 (추측은 Open questions 로)
- [ ] 한 페이지 이내

## 게이트

- 승인자: 제품 오너(product owner) 역할의 사람. 1인 프로젝트면 사용자 본인.
- 승인 = intent 확정 → `bugfix`/`poc` 는 Stage 3, 나머지는 Stage 2로.
- 승인 시 `Status: draft` 를 `Status: accepted` 로 바꾼 뒤 커밋합니다.

## 측정 (플레이북 지표)

- 선행 지표: 첫 대화 → intent.md 커밋까지 걸린 시간 (audit.md 의 시작·승인 시각)
- 후행 지표: intent 생존율(승인/거절 비율), spec.md 커밋 이후 intent.md 가 수정된 횟수
