# -*- coding: utf-8 -*-
"""默认假定校验：层级提问必须落判据（规则见 docs/注释规范.md 二·10）。

## 为什么需要它

用户 2026-09-28 提出（机制层，与人品无关）：**当术语跨层混用时，语句的可证伪性退化为零
⇒ 说话人与听者都默认"对方懂"，而双方都不知道自己懂不懂。**

五步机制：① 术语本身跨层 ⇒ ② 语句**无从被反驳**（听者不知道按哪层理解，也就无从反对）
⇒ ③ 反馈缺失**在结构上** ⇒ ④ 断言畅通被读成**默认同意** ⇒ ⑤ 于是产生**已相互承认**的感觉
——而这份承认是**自己发给自己的**（违反"承认只能来自另一个自我意识"）。

## 本条检查的是它的**文字形态**

问"X 是不是范畴／是概念吗／如何理解"——**这种问法本身是对的**（它就是在要求推演而非列举）。
但问了之后**必须落判据**；否则提问也变成一种空转（V33 判断的冻结）。

判据：一个"层级提问"算**已落地**，只要它所在行 ±1 行内出现任一落点词：
    判据／可检验／可判／反驳／证伪／差异／触发点／替换测试／落到／换成。

## 基线

立规时全库此类提问的未落判据数＝**0** ⇒ 基线为空（`{}`），即：
**以后每写一个不落判据的层级提问就 FAIL。** 这是"新增闸门"而非补债。

用法：
  python 工具/校验/默认假定.py            # 校验
  python 工具/校验/默认假定.py --update   # 冻结基线
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import PASS, FAIL, SKIP, ROOT, Report  # noqa: E402

EXTS = {".md"}
SKIP_DIRS = {"_tmp", "原文", "对话归档", ".git", "node_modules", "__pycache__",
             "二手材料", "移动阅读"}

# 层级提问的形态（"是不是范畴／是概念吗／如何理解"这一类）
ASK = re.compile(r"(是不是范畴|是范畴吗|算范畴吗|是概念吗|算概念吗|是操作概念吗|"
                 r"如何理解|怎么理解|如何界定|怎么界定|这个.{0,4}怎么理解)")

# 落点词：出现任一 ⇒ 这个提问落到了判据上
ANCHOR = ["判据", "可检验", "可判", "反驳", "证伪", "差异", "触发点",
          "替换测试", "落到", "换成", "分流表", "基线"]

# 白名单：规范自身与校验器自身（这些地方就是在定义判据）
WHITELIST = (
    "docs/注释规范.md",
    "工具/校验/默认假定.py",
    "工具/校验/默认假定_基线.json",
    "docs/契约.md",
    "docs/history/",
    "docs/运行简报.md",
    "工具/校验/全跑.py",
)
BASELINE = Path(__file__).resolve().parent / "默认假定_基线.json"


def scanned_files():
    for p in sorted(ROOT.rglob("*")):
        if p.is_dir() or p.suffix.lower() not in EXTS:
            continue
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        rel = p.relative_to(ROOT).as_posix()
        if any(rel == w or rel.startswith(w) for w in WHITELIST):
            continue
        yield p, rel


def count_file(path) -> int:
    """返回该文件里"未落判据的层级提问"条数。"""
    try:
        lines = path.read_text(encoding="utf-8").split("\n")
    except Exception:
        return 0
    n = 0
    for i, ln in enumerate(lines):
        if not ASK.search(ln):
            continue
        window = " ".join(lines[max(0, i - 1):i + 2])
        if any(a in window for a in ANCHOR):
            continue          # 邻近有落点 ⇒ 视为已落判据
        n += 1
    return n


def scan() -> dict:
    res = {}
    for p, rel in scanned_files():
        n = count_file(p)
        if n:
            res[rel] = n
    return res


def check(report: Report = None) -> Report:
    report = report or Report()
    if not BASELINE.exists():
        report.add("默认假定", SKIP, "无基线（先跑 --update 冻结当前状态）")
        return report
    base = json.loads(BASELINE.read_text(encoding="utf-8"))
    cur = scan()
    over = [(rel, n, base.get(rel, 0)) for rel, n in cur.items() if n > base.get(rel, 0)]
    under = [rel for rel in base if cur.get(rel, 0) < base[rel]]
    t_cur, t_base = sum(cur.values()), sum(base.values())
    print("  扫描：%d 个文件有未落判据的层级提问，合计 %d 处（基线 %d 处）"
          % (len(cur), t_cur, t_base))
    if under:
        print("  可收紧（低于基线）：%s" % "；".join(under[:6]))
    if over:
        for rel, n, allowed in sorted(over, key=lambda x: -(x[1] - x[2]))[:8]:
            print("    %-50s %2d 处（上限 %d）" % (rel, n, allowed))
        report.add("默认假定", FAIL,
                   "%d 处层级提问未落判据（见 docs/注释规范.md 二·10）" % len(over))
    else:
        report.add("默认假定", PASS, "层级提问均落判据（可收紧 %d 项）" % len(under))
    return report


def freeze() -> int:
    cur = scan()
    BASELINE.write_text(json.dumps(cur, ensure_ascii=False, indent=1, sort_keys=True),
                        encoding="utf-8")
    print("已冻结基线：%d 个文件，合计 %d 处 → %s"
          % (len(cur), sum(cur.values()), BASELINE.name))
    return 0


if __name__ == "__main__":
    if "--update" in sys.argv:
        sys.exit(freeze())
    print("== 默认假定校验（层级提问须落判据） ==")
    sys.exit(check().summary())
