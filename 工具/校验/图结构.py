# -*- coding: utf-8 -*-
"""图形产物结构校验：对 项目/**/图_*.html 做结构与无障碍检查。

为什么需要它：本项检查在 2026-09 一晚被临时重写过三次（_tmp 里的临时脚本跑完即删，
见 docs/infra-audit.md 发现 F1）。此处收为常设能力，可复跑。

检查项：
  1. 内联 <svg> 是合法 XML
  2. 坐标属性全为纯数字（无 NaN / None / 空值）
  3. 无 "NaN" 字面量
  4. 无历史踩过的无效标签（t-span）
  5. 含无障碍表格（<table>）

用法：python 工具/校验/图结构.py [额外路径...]
"""
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import PASS, FAIL, SKIP, ROOT, Report  # noqa: E402

NUM_ATTR = re.compile(r'(?<![\w-])(?:x|y|cx|cy|x1|y1|x2|y2|width|height|r)="([^"]*)"')


def figures(extra=()) -> list:
    got = sorted(ROOT.glob("项目/**/图_*.html"))
    got += [Path(p) for p in extra]
    return [p for p in got if p.exists()]


def check_one(path: Path) -> tuple:
    html = path.read_text(encoding="utf-8")
    if "<svg" not in html:
        return SKIP, "无内联 SVG"
    svg = html[html.index("<svg"): html.index("</svg>") + 6]
    try:
        ET.fromstring(svg)
    except ET.ParseError as e:
        return FAIL, "SVG 非法 XML：%s" % e
    bad = [v for v in NUM_ATTR.findall(svg) if not re.fullmatch(r"-?\d+(\.\d+)?%?", v)]
    if bad:
        return FAIL, "坐标异常 %s" % bad[:3]
    if "NaN" in svg:
        return FAIL, "含 NaN"
    if "t-span" in html:
        return FAIL, "含无效标签 t-span"
    if "<table>" not in html:
        return FAIL, "缺无障碍表格"
    n_text = len(re.findall(r"<text ", svg))
    return PASS, "%d 个文本元素" % n_text


def check(report: Report = None, extra=()) -> Report:
    report = report or Report()
    figs = figures(extra)
    if not figs:
        report.add("图形产物", SKIP, "未找到 项目/**/图_*.html")
        return report
    for p in figs:
        status, note = check_one(p)
        report.add(p.relative_to(ROOT).as_posix(), status, note)
    return report


if __name__ == "__main__":
    print("== 图形产物结构校验 ==")
    sys.exit(check(extra=sys.argv[1:]).summary())
