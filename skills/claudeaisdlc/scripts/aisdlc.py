#!/usr/bin/env python3
"""claudeaisdlc 상태·감사 로그 헬퍼 (Python 표준 라이브러리만 사용).

사용법 (프로젝트 루트에서 실행)
  python aisdlc.py init "<제목>" [--slug english-slug] [--scope feature] [--source idea|ticket|incident]
  python aisdlc.py status
  python aisdlc.py gate  <작업폴더> <단계 1-6> approve|revise|skip|stop [--note "..."]
  python aisdlc.py goto  <작업폴더> <단계 1-6>
  python aisdlc.py scope <작업폴더> <full|feature|bugfix|poc>
  python aisdlc.py lock-tests <작업폴더> on|off
  python aisdlc.py log   <작업폴더> <단계> "<메시지>"

설계 메모
- state.md 의 frontmatter(key: value)가 기계가 읽는 상태이고, 본문 표는 사람이 읽는 요약입니다.
- audit.md 는 append-only 입니다. 게이트 결정은 모두 여기에 시각·작성자와 함께 남습니다.
"""
from __future__ import annotations

import argparse
import datetime as dt
import os
import re
import subprocess
import sys
from pathlib import Path

STAGES = {1: "Plan", 2: "Design", 3: "Build", 4: "Test", 5: "Deploy", 6: "Maintain"}
ARTIFACTS = {
    1: "intent.md", 2: "spec.md", 3: "plan.md",
    4: "test-report.md", 5: "review.md, release.md", 6: "maintain.md",
}
SCOPES = {
    "full": [1, 2, 3, 4, 5, 6],
    "feature": [1, 2, 3, 4, 5],
    "bugfix": [1, 3, 4, 5],
    "poc": [1, 3, 4],
}
GATE_TO_STATUS = {"approve": "approved", "revise": "revising", "skip": "skipped", "stop": "parked"}

# Windows 콘솔(cp949)에서도 한글·이모지 출력이 깨지지 않도록
try:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
except Exception:
    pass


# ---------- 공통 유틸 ----------
def now() -> str:
    return dt.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M %z")


def project_root() -> Path:
    """git 루트가 있으면 그곳, 없으면 현재 디렉토리."""
    try:
        out = subprocess.run(["git", "rev-parse", "--show-toplevel"],
                             capture_output=True, text=True, check=True)
        return Path(out.stdout.strip())
    except Exception:
        return Path.cwd()


def actor() -> str:
    try:
        out = subprocess.run(["git", "config", "user.name"], capture_output=True, text=True)
        if out.stdout.strip():
            return out.stdout.strip()
    except Exception:
        pass
    return os.environ.get("USER") or os.environ.get("USERNAME") or "unknown"


def home() -> Path:
    return project_root() / "aisdlc"


def resolve(folder: str) -> Path:
    """작업폴더 인자: 절대/상대 경로 또는 aisdlc/ 아래 폴더 이름."""
    p = Path(folder)
    if (p / "state.md").exists():
        return p
    q = home() / folder
    if (q / "state.md").exists():
        return q
    # slug 만 준 경우: 가장 최근 <날짜>-<slug> 폴더
    hits = sorted(home().glob(f"*-{folder}/state.md")) if home().exists() else []
    if hits:
        return hits[-1].parent
    sys.exit(f"작업 폴더를 찾을 수 없습니다: {folder}")


def read_state(folder: Path) -> dict[str, str]:
    text = (folder / "state.md").read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---", text, re.S)
    if not m:
        sys.exit(f"state.md 형식 오류: {folder}")
    state = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            state[k.strip()] = v.strip()
    return state


def write_state(folder: Path, s: dict[str, str]) -> None:
    s["updated"] = now()
    keys = ["title", "slug", "scope", "source", "status", "current_stage",
            *[f"stage{i}" for i in STAGES], "created", "updated"]
    front = "\n".join(f"{k}: {s.get(k, '')}" for k in keys)
    rows = []
    for i, name in STAGES.items():
        mark = "▶ " if str(i) == s.get("current_stage") and s.get("status") == "in-progress" else ""
        rows.append(f"| {mark}{i} | {name} | {ARTIFACTS[i]} | {s.get(f'stage{i}', '')} |")
    body = (
        f"# aisdlc 상태: {s.get('title')}\n\n"
        f"- scope: `{s.get('scope')}` · status: `{s.get('status')}` · 현재 단계: `{s.get('current_stage')}`\n"
        f"- 이 파일은 `aisdlc.py` 가 관리합니다. 직접 고치지 마세요.\n\n"
        "| 단계 | 이름 | 산출물 | 상태 |\n|---|---|---|---|\n" + "\n".join(rows) + "\n"
    )
    (folder / "state.md").write_text(f"---\n{front}\n---\n\n{body}", encoding="utf-8")


def audit(folder: Path, stage: str, event: str, note: str = "") -> None:
    path = folder / "audit.md"
    if not path.exists():
        path.write_text("# Audit log (append-only)\n\n| 시각 | 단계 | 이벤트 | 작성자 | 메모 |\n|---|---|---|---|---|\n",
                        encoding="utf-8")
    note = note.replace("|", "\\|").replace("\n", " ")
    with path.open("a", encoding="utf-8") as f:
        f.write(f"| {now()} | {stage} | {event} | {actor()} | {note} |\n")


def slugify(title: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9]+", "-", title).strip("-").lower()
    return s[:40] or "task-" + dt.datetime.now().strftime("%H%M")


def next_stage(scope: str, current: int) -> int | None:
    seq = SCOPES[scope]
    later = [i for i in seq if i > current]
    return later[0] if later else None


# ---------- 명령 ----------
def cmd_init(a) -> None:
    if a.scope not in SCOPES:
        sys.exit(f"scope 는 {list(SCOPES)} 중 하나여야 합니다.")
    slug = a.slug or slugify(a.title)
    folder = home() / f"{dt.date.today():%Y%m%d}-{slug}"
    n = 2
    while folder.exists():
        folder = home() / f"{dt.date.today():%Y%m%d}-{slug}-{n}"
        n += 1
    folder.mkdir(parents=True)
    s = {"title": a.title, "slug": slug, "scope": a.scope, "source": a.source,
         "status": "in-progress", "current_stage": "1", "created": now()}
    for i in STAGES:
        s[f"stage{i}"] = "in-progress" if i == 1 else ("pending" if i in SCOPES[a.scope] else "skipped")
    write_state(folder, s)
    audit(folder, "-", "init", f"scope={a.scope}, source={a.source}, title={a.title}")
    print(folder)


def cmd_status(a) -> None:
    root = home()
    states = sorted(root.glob("*/state.md")) if root.exists() else []
    if not states:
        print("진행 중인 aisdlc 작업이 없습니다.")
        return
    print("| 작업 폴더 | scope | status | 현재 단계 | 1 | 2 | 3 | 4 | 5 | 6 |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    icon = {"approved": "✅", "in-progress": "▶", "revising": "✏", "pending": "·",
            "skipped": "—", "parked": "⏸"}
    for st in states:
        s = read_state(st.parent)
        cur = s.get("current_stage", "")
        cur_name = STAGES.get(int(cur), "") if cur.isdigit() else cur
        cells = " | ".join(icon.get(s.get(f"stage{i}", ""), "?") for i in STAGES)
        print(f"| {st.parent.name} | {s.get('scope')} | {s.get('status')} | {cur} {cur_name} | {cells} |")


def cmd_gate(a) -> None:
    folder = resolve(a.folder)
    s = read_state(folder)
    stage = int(a.stage)
    if a.decision == "skip" and stage in (3, 5):
        sys.exit("Stage 3(plan 승인)과 Stage 5(배포 승인) 게이트는 건너뛸 수 없습니다.")
    s[f"stage{stage}"] = GATE_TO_STATUS[a.decision]
    if a.decision in ("approve", "skip"):
        nxt = next_stage(s["scope"], stage)
        if nxt is None:
            s["status"], s["current_stage"] = "done", "done"
        else:
            s["current_stage"] = str(nxt)
            s[f"stage{nxt}"] = "in-progress"
            s["status"] = "in-progress"
    elif a.decision == "stop":
        s["status"] = "parked"
        s[f"stage{stage}"] = "in-progress"
    else:  # revise
        s["status"] = "in-progress"
    write_state(folder, s)
    audit(folder, f"{stage} {STAGES[stage]}", f"gate:{a.decision}", a.note or "")
    print(f"stage {stage} → {a.decision}. 다음: {s['current_stage']}")


def cmd_goto(a) -> None:
    folder = resolve(a.folder)
    s = read_state(folder)
    stage = int(a.stage)
    s["current_stage"], s["status"] = str(stage), "in-progress"
    s[f"stage{stage}"] = "in-progress"
    write_state(folder, s)
    audit(folder, f"{stage} {STAGES[stage]}", "goto", a.note or "")
    print(f"현재 단계 → {stage} {STAGES[stage]}")


def cmd_scope(a) -> None:
    if a.scope not in SCOPES:
        sys.exit(f"scope 는 {list(SCOPES)} 중 하나여야 합니다.")
    folder = resolve(a.folder)
    s = read_state(folder)
    old = s["scope"]
    s["scope"] = a.scope
    for i in STAGES:
        if s.get(f"stage{i}") in ("pending", "skipped"):
            s[f"stage{i}"] = "pending" if i in SCOPES[a.scope] else "skipped"
    write_state(folder, s)
    audit(folder, "-", "scope", f"{old} → {a.scope}")
    print(f"scope: {old} → {a.scope}")


def cmd_lock(a) -> None:
    folder = resolve(a.folder)
    lock = home() / ".test-lock"
    if a.mode == "on":
        lock.write_text(f"{folder.name} @ {now()}\n", encoding="utf-8")
    elif lock.exists():
        lock.unlink()
    audit(folder, "4 Test", f"test-lock:{a.mode}")
    print(f"테스트 잠금 {a.mode} ({lock})")


def cmd_log(a) -> None:
    folder = resolve(a.folder)
    audit(folder, a.stage, "note", a.message)
    print("기록했습니다.")


def main() -> None:
    p = argparse.ArgumentParser(description="claudeaisdlc 상태·감사 로그 헬퍼")
    sub = p.add_subparsers(dest="cmd", required=True)

    x = sub.add_parser("init"); x.add_argument("title"); x.add_argument("--slug")
    x.add_argument("--scope", default="feature"); x.add_argument("--source", default="idea")
    x.set_defaults(fn=cmd_init)

    sub.add_parser("status").set_defaults(fn=cmd_status)

    x = sub.add_parser("gate"); x.add_argument("folder"); x.add_argument("stage", choices=[str(i) for i in STAGES])
    x.add_argument("decision", choices=list(GATE_TO_STATUS)); x.add_argument("--note")
    x.set_defaults(fn=cmd_gate)

    x = sub.add_parser("goto"); x.add_argument("folder"); x.add_argument("stage", choices=[str(i) for i in STAGES])
    x.add_argument("--note"); x.set_defaults(fn=cmd_goto)

    x = sub.add_parser("scope"); x.add_argument("folder"); x.add_argument("scope"); x.set_defaults(fn=cmd_scope)

    x = sub.add_parser("lock-tests"); x.add_argument("folder"); x.add_argument("mode", choices=["on", "off"])
    x.set_defaults(fn=cmd_lock)

    x = sub.add_parser("log"); x.add_argument("folder"); x.add_argument("stage"); x.add_argument("message")
    x.set_defaults(fn=cmd_log)

    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
