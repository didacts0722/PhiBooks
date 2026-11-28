# -*- coding: utf-8 -*-
"""P4c：给每个项目 README 追加/刷新自动索引。"""
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parents[2]
START = "## 索引"
END = "<!-- index:end -->"


def describe(p: Path) -> str:
    if p.suffix.lower() in {".pptx", ".pdf", ".epub", ".docx", ".xlsx"}:
        return "二进制文件"
    try:
        for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
            s = line.strip().lstrip("#").lstrip(">").strip()
            if s:
                return s[:60]
    except Exception:
        pass
    return "—"


def build_table(proj: Path) -> str:
    rows = ["| 文件 | 大小 | 说明 |", "|---|---|---|"]
    for f in sorted(proj.rglob("*")):
        if f.is_dir() or f.name == "README.md":
            continue
        rel = f.relative_to(proj).as_posix()
        kb = f.stat().st_size / 1024
        rows.append(f"| `{rel}` | {kb:,.0f} KB | {describe(f)} |")
    return "\n".join(rows)


changed = 0
for proj in sorted((ROOT / "项目").iterdir()):
    if not proj.is_dir():
        continue
    readme = proj / "README.md"
    if not readme.exists():
        readme.write_text(f"# {proj.name}\n", encoding="utf-8")
    text = readme.read_text(encoding="utf-8")
    if START in text:
        continue
    block = (f"\n\n{START}\n\n> 自动生成于 2026-11-28；增删文件后重跑 `工具/操作/gen_indexes.py` 或手工更新。\n\n"
             f"{build_table(proj)}\n\n{END}\n")
    readme.write_text(text.rstrip() + block, encoding="utf-8")
    changed += 1
    print(f"  索引 + {proj.name}")
print("完成，新增索引项目数:", changed)
