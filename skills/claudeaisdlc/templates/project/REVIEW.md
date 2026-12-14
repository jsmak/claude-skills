# Review instructions

## Passes
세 가지 패스를 각각 수행하고, 모든 발견에 패스 이름을 붙이세요.
- **Bugs**: 로직 오류, 깨진 엣지 케이스, 미묘한 회귀
- **Security**: 인젝션, 인증 누락, 로그·에러 메시지의 PII, 하드코딩된 비밀값
- **Compliance**: 변경이 `aisdlc/<작업>/spec.md`, `plan.md`, 우리 설계 원칙과 일치하는가

## What Important means here
동작을 깨거나, 데이터를 유출하거나, 정책을 위반하는 발견에만 Important 를 쓰세요.
스타일과 이름 짓기는 Nit 입니다.

## Cap the nits
리뷰당 Nit 은 최대 5개만 쓰고, 나머지는 개수로 요약하세요.

## Do not report
- 생성된 파일 (예: `src/gen/`)
- CI 가 이미 강제하는 것 (포맷, 린트)
