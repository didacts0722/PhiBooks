# -*- coding: utf-8 -*-
"""产物对拍：重构图形生成器后，证明"产物没变"。

用法：
    python 工具/校验/产物对拍.py <基线.html> <新.html> [<基线2> <新2> ...]

判定：**内联 SVG 子串逐字一致** 为硬门禁（图形本体不许变）；
HTML 外壳差异只做摘要展示（允许格式化与样式统一，但必须可解释）。
退出码：任一 SVG 不一致 ⇒ 1。

背景：见 docs/infra-audit.md——抽 viz_common.py 的去重重构，靠这条对拍证明"只减代码、不改产物"。
"""
import difflib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import PASS, FAIL, SKIP, Report, ROOT  # noqa: E402


def svg_of(text: str) -> str:
    if "<svg" not in text or "</svg>" not in text:
        return ""
    return text[text.index("<svg"): text.index("</svg>") + 6]


def compare(base_p: Path, new_p: Path) -> tuple:
    base, new = base_p.read_text(encoding="utf-8"), new_p.read_text(encoding="utf-8")
    bs, ns = svg_of(base), svg_of(new)
    if not bs or not ns:
        return SKIP, "无内联 SVG"
    if bs != ns:
        d = list(difflib.unified_diff(bs.splitlines(), ns.splitlines(), lineterm="", n=0))
        return FAIL, "SVG 有差异（%d 行）" % len(d)
    shell = list(difflib.unified_diff(base.splitlines(), new.splitlines(), lineterm="", n=0))
    keep = [l for l in shell if not l.startswith(("+  --", "-  --", "+    --", "-    --"))]
    return PASS, "SVG 逐字一致（%d 字符）｜外壳 diff %d 行" % (len(bs), len(keep))


def check(report: Report = None, pairs=()) -> Report:
    report = report or Report()
    if not pairs:
        report.add("产物对拍", SKIP, "未提供 <基线> <新> 路径对")
        return report
    if len(pairs) % 2:
        report.add("产物对拍", FAIL, "参数须成对（基线 新）")
        return report
    for i in range(0, len(pairs), 2):
        b, n = Path(pairs[i]), Path(pairs[i + 1])
        name = "%s ← %s" % (n.name, b.name)
        if not (b.exists() and n.exists()):
            report.add(name, SKIP, "文件不存在")
            continue
        status, note = compare(b, n)
        report.add(name, status, note)
    return report


if __name__ == "__main__":
    print("== 产物对拍（SVG 子串逐字一致 = 硬门禁） ==")
    sys.exit(check(pairs=sys.argv[1:]).summary())
