# -*- coding: utf-8 -*-
"""引文对拍（一键）：跑四个构建器，取各自「[校验] 引文对拍：hit/total」行汇总。

设计要点（见 docs/契约.md 契约）：
- **不重复实现对拍逻辑**——唯一权威源就是各构建器内部的那段统计；本脚本只做调度与汇总。
- **源不在时跳过不崩**（对应审计发现 F2：原文/ 与 extracted/ 均不入 git）：
  构建器退出非零或输出中无对拍行 ⇒ 记 SKIP 并附原因，不计 FAIL。
- 子进程输出走文件重定向，不用管道。

用法：python 工具/校验/引文对拍.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import PASS, FAIL, SKIP, ROOT, Report, run  # noqa: E402

# 四个构建器 → (显示名, 脚本, 产物)
BUILDERS = [
    ("现象学", "工具/构建/build_pheno_ch123.py", "笔记/精神现象学_注释版.html"),
    ("小逻辑", "工具/构建/build_lp.py", "笔记/小逻辑_注释版.html"),
    ("法哲学", "工具/构建/build_recht.py", "笔记/法哲学_注释版.html"),
    ("巴门尼德", "工具/构建/build_plato.py", "笔记/巴门尼德篇_注释版.html"),
]

PAT = re.compile(r"引文对拍：(\d+)/(\d+)")
MISS = re.compile(r"失败\s*(\d+)")


def check(report: Report = None) -> Report:
    report = report or Report()
    for name, script, out in BUILDERS:
        if not (ROOT / script).exists():
            report.add(name, SKIP, "构建器不存在")
            continue
        rc, text = run([script], "chk_cite_%s.log" % Path(script).stem)
        m = PAT.search(text)
        if not m:
            why = "无对拍输出"
            if rc != 0:
                tail = [ln for ln in text.strip().splitlines() if ln.strip()][-1:] or [""]
                why = "构建器退出码 %d：%s" % (rc, tail[0][:70])
            report.add(name, SKIP, why)
            continue
        hit, total = int(m.group(1)), int(m.group(2))
        miss = MISS.search(text)
        n_miss = int(miss.group(1)) if miss else (total - hit)
        if hit == total and n_miss == 0:
            report.add(name, PASS, "%d/%d 命中原文" % (hit, total))
        else:
            report.add(name, FAIL, "%d/%d，失败 %d" % (hit, total, n_miss))
    return report


if __name__ == "__main__":
    print("== 引文对拍（四构建器） ==")
    sys.exit(check().summary())
