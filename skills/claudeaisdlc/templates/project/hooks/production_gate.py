#!/usr/bin/env python3
"""aisdlc PreToolUse hook: 프로덕션 배포는 명명된 릴리스 승인이 있어야만 허용.

플레이북의 production-gate.sh 를 Windows 에서도 돌도록 Python 으로 옮긴 것입니다.
- Bash 명령에 배포 키워드와 프로덕션 키워드가 함께 있으면
- 환경변수 RELEASE_APPROVAL(예: 변경 티켓 번호, 승인자 이름)이 없을 때 exit 2 로 차단합니다.
키워드는 프로젝트의 실제 배포 명령에 맞게 고치세요.
"""
import json
import os
import re
import sys

DEPLOY = re.compile(r"\b(deploy|release|kubectl\s+apply|helm\s+(upgrade|install)|terraform\s+apply)\b", re.I)
PROD = re.compile(r"\b(prod|production|live)\b", re.I)


def main() -> int:
    raw = sys.stdin.read() if not sys.stdin.isatty() else ""
    if not raw.strip():
        return 0
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return 0

    cmd = (data.get("tool_input") or {}).get("command", "")
    if DEPLOY.search(cmd) and PROD.search(cmd) and not os.environ.get("RELEASE_APPROVAL"):
        print(
            "[aisdlc] 프로덕션 배포에는 릴리스 승인이 필요합니다. 에이전트는 프로덕션 게이트를 넘지 않습니다. "
            "release.md 를 릴리스 담당자에게 전달하고, 담당자가 직접 배포하거나 "
            "RELEASE_APPROVAL=<승인 티켓> 을 설정한 환경에서 실행하세요.",
            file=sys.stderr,
        )
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
