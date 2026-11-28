# -*- coding: utf-8 -*-
"""观点库镜像校验：docs/*观点库.md 必须等于 views_sync.py 的渲染结果（JSON 是唯一源）。

判据：四对镜像（base/lit/schelling/platon）逐字一致；不一致 ⇒ FAIL 并提示重跑 views_sync.py。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import PASS, FAIL, SKIP, ROOT, Report  # noqa: E402

sys.path.insert(0, str(ROOT / "工具" / "操作"))
import views_sync as V  # noqa: E402

TARGETS = [
    ("base.json", "基础观点库.md", V.render_base),
    ("lit.json", "文献观点库.md", V.render_lit),
] + [(f"{k}.json", md, r) for k, (md, r) in V.PHIL_FILES.items()]


def check(report: Report = None) -> Report:
    report = report or Report()
    bad, missing = [], []
    for json_name, md_name, renderer in TARGETS:
        jp, mp = ROOT / "viewpoints" / json_name, ROOT / "docs" / md_name
        if not jp.exists():
            missing.append(json_name)
            continue
        if not mp.exists():
            missing.append(md_name)
            continue
        expect = renderer(V.load(json_name)).strip()
        actual = mp.read_text(encoding="utf-8").strip()
        if expect != actual:
            bad.append(md_name)
    if bad:
        report.add("观点库镜像", FAIL,
                   "与 JSON 不一致：%s（跑 工具/操作/views_sync.py 重生成）" % "、".join(bad))
    elif missing:
        report.add("观点库镜像", SKIP, "缺文件：%s" % "、".join(missing))
    else:
        report.add("观点库镜像", PASS, "%d 个 MD 与 JSON 逐字一致" % len(TARGETS))
    return report


if __name__ == "__main__":
    print("== 观点库镜像 ==")
    sys.exit(check().summary())
