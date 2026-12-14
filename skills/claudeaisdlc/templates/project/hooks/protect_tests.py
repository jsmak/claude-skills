#!/usr/bin/env python3
"""aisdlc PreToolUse hook: bugfix 중 테스트 파일 편집 차단.

동작 원리
- `aisdlc/.test-lock` 파일이 존재하면 "테스트 잠금" 상태입니다.
  (스킬의 `aisdlc.py lock-tests <작업폴더> on|off` 가 이 파일을 만들고 지웁니다.)
- 잠금 상태에서 Edit/Write 대상이 테스트 파일이면 exit 2 로 차단하고,
  stderr 메시지가 Claude 에게 전달됩니다.
- 잠금 파일이 없거나 입력이 비어 있으면 항상 통과(exit 0)합니다.
"""
import json
import os
import re
import sys

# 테스트 파일로 간주할 경로 패턴 (필요하면 프로젝트에 맞게 추가하세요)
TEST_PATTERNS = [
    r"(^|/)tests?/",            # tests/, test/
    r"(^|/)__tests__/",         # JS 관례
    r"(^|/)test_[^/]+\.py$",    # pytest
    r"_test\.(py|go)$",
    r"\.(test|spec)\.[jt]sx?$", # jest/vitest
    r"(^|/)src/(it)?test/",     # Maven/Gradle
    r"Tests?\.(java|kt|cs)$",
]


def main() -> int:
    raw = sys.stdin.read() if not sys.stdin.isatty() else ""
    if not raw.strip():
        return 0
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return 0

    project = os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or os.getcwd()
    lock = os.path.join(project, "aisdlc", ".test-lock")
    if not os.path.exists(lock):
        return 0

    tool_input = data.get("tool_input") or {}
    path = tool_input.get("file_path") or tool_input.get("notebook_path") or ""
    rel = os.path.relpath(path, project) if os.path.isabs(path) else path
    rel = rel.replace("\\", "/")

    if any(re.search(p, rel) for p in TEST_PATTERNS):
        with open(lock, encoding="utf-8") as f:
            owner = f.read().strip() or "unknown"
        print(
            f"[aisdlc] 테스트 잠금 중입니다 ({owner}). '{rel}' 은 테스트 파일이라 수정할 수 없습니다. "
            "테스트가 아니라 코드를 고치세요. 테스트 자체가 틀렸다면 사람에게 확인받고 "
            "`aisdlc.py lock-tests <작업폴더> off` 로 잠금을 해제해야 합니다.",
            file=sys.stderr,
        )
        return 2  # exit 2 = 차단, 메시지는 Claude 에게 전달
    return 0


if __name__ == "__main__":
    sys.exit(main())
