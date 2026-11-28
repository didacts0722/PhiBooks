# -*- coding: utf-8 -*-
"""术语限定校验：「欲望／承认／觉察」必须带限定（规则见 docs/规范.md 二·8／二·9）。

为什么需要它：全库审计（2026-09-06）显示「欲望」769 处／72 文件、「承认」2068 处／84 文件，
其中相当一部分用的是**别的义项**——欲望＝want（消费性想要）／désir（拉康）／orexis（亚氏）；
承认＝concede／admit（日常汉语）。用户裁定：这两个词**只在精神现象学的范畴里用**，别处换词。

2026-09-28 追加第三项：**「觉察」不是范畴，是混同体**（日常词／心理技术概念／真范畴三层压成一个词）。
审计：立规时全库仅 3 处命中、其中 0 处属知识库主体（两处"知觉意识的纯粹觉察"、一处古旧合写）
⇒ 这一项是**新增闸门**，不是补债；所以基线只有 2 个文件。

判据（**粗筛提醒器，不是裁判**）：一个命中算"已限定"，只要它所在行 ±1 行内出现
① 原词（Begierde／Anerkennung／Reflexion），或 ② 分流后的替换词（需要／需求／想要／欲求／认可／接受…），
或 ③ 语境词（自我意识／相互／制度化／承认学说），
或 ④（仅「觉察」）层的标记与限定（（口语用法）／（技术概念）／觉察力／警觉／无觉察／不察觉／觉察到…）。

**基线棘轮**：首次运行用 `--update` 把当前计数冻结进 `术语限定_基线.json`；
此后**超出基线的文件即 FAIL**（新写的文本立刻受约束），计数**低于**基线的会在报告里标出供收紧。
白名单文件（这些词就是主题的原文注释层）豁免。

**已知技术债**：本文件名与 `全跑.py` 第 4 段标签仍写「欲望」，而条目已迁为「想要」
（2026-09-06 迁移第一批）。改名会牵动引用，故留待下次动 工具/校验/ 时一并处理。

用法：
  python 工具/校验/术语限定.py            # 校验（对接 全跑.py 第 4 段）
  python 工具/校验/术语限定.py --update   # 把当前计数冻结为基线（人工动作，需在提交信息里说明）
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import PASS, FAIL, SKIP, ROOT, Report  # noqa: E402

EXTS = {".md", ".json", ".py", ".html"}
SKIP_DIRS = {"_tmp", "原文", "对话归档", ".git", "node_modules", "__pycache__", "二手材料", "移动阅读"}

# 白名单分三层（判据：**这些词就是主题的产出**，或**历史存档不该篡改**）
WHITELIST = (
    # ① 原文注释层：这些词在这里就是主题（黑格尔文本的注释、术语表、章级大纲）
    "笔记/精神现象学_注释版.html",
    "笔记/法哲学原理_注释版.html",
    "笔记/小逻辑_注释版.html",
    "笔记/巴门尼德篇_注释版.html",
    "笔记/黑格尔哲学引擎.html",      # 引擎源文的渲染产物（源 txt 不在扫描范围；其「欲望」为 Begierde 主题）
    "项目/现象学/",                 # 含承认学说.md、notes/、ch4 图（主题即此二词）
    "项目/法哲学/notes/",
    "项目/小逻辑/notes/",
    "viewpoints/glossary/",
    "docs/大纲/法哲学_",
    "docs/义解_环节对应表.md",
    "docs/全书结构分析.md",
    "工具/图形/pheno_ch4_chain.py",  # ch4 图的生成器
    # ② 存档层：历史讨论与一次性脚本（改它＝篡改记录；只要求"新写的"守规）
    "docs/对话档案.md",
    "docs/对话录_",
    "docs/法哲学_讨论材料.md",
    "项目/精神分析/",                # 三份精神分析材料 2026-09-28 自 docs/ 迁入
    "docs/自来水比喻_",
    "docs/临床结构学说_",
    "docs/现象学_重新梳理收获.md",
    "docs/讨论分段索引.md",
    "add_chain.py", "brief_pheno.py", "build_pheno_ch123.py", "engine_marks.py",
    "insert_batch.py", "insert_supps.py", "revise_supps.py", "rewrite_colloquial.py",
    "工具/",                      # 工具代码不是知识库正文（2026-11-28 重构：脚本归拢后统一豁免）
    # ③ 规范自身
    "docs/规范.md",
    "docs/存在论_术语规范化草案.md",
    "工具/校验/术语限定.py",
    "工具/校验/术语限定_基线.json",   # 基线本身就是计数数据（键值含这两个词）
    "工具/校验/默认假定.py",          # 同批立规的姊妹校验器
    "工具/校验/默认假定_基线.json",
    "工具/校验/全跑.py",
    "docs/契约.md",
    "docs/history/",
    "docs/运行简报.md",
)

# 义项 → (被检词, 视为"已限定"的邻近线索)
RULES = {
    "欲望": ["Begierde", "需要", "需求", "想要", "欲求", "自我意识",
             "否定对象", "满足即空虚"],   # 后两个是 Begierde 专属标记
    "承认": ["Anerkennung", "相互", "制度化", "自我意识", "承认学说",
             "认可", "接受", "确认", "认同", "识别", "辨认", "不予支持"],
    # 二·9：觉察＝混同体（日常词／心理技术概念／真范畴）。限定线索＝层的标记与限定。
    "觉察": ["（口语用法）", "(口语用法)", "（技术概念）", "(技术概念)",
             "反思", "Reflexion", "Anerkennung", "承认", "觉察力", "警觉",
             "无觉察", "不察觉", "觉察到", "不易察觉", "难以察觉"],
}
BASELINE = Path(__file__).resolve().parent / "术语限定_基线.json"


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


def count_file(path) -> dict:
    """返回 {被检词: 未限定命中数}。"""
    try:
        lines = path.read_text(encoding="utf-8").split("\n")
    except Exception:
        return {}
    out = {}
    for i, ln in enumerate(lines):
        window = " ".join(lines[max(0, i - 1):i + 2])
        # 书名内的字不归我们管（如《欲望与利益》《消费社会》）
        titled = [(m.start(), m.end()) for m in re.finditer(r"《[^》]*》", ln)]
        for term, clues in RULES.items():
            hits = [m for m in re.finditer(term, ln)
                    if not any(a <= m.start() < b for a, b in titled)]
            n = len(hits)
            if not n:
                continue
            if any(c in window for c in clues):
                continue          # 邻近有线索 ⇒ 视为已限定
            out[term] = out.get(term, 0) + n
    return out


def scan() -> dict:
    res = {}
    for p, rel in scanned_files():
        c = count_file(p)
        if c:
            res[rel] = c
    return res


def total_of(counts: dict) -> int:
    return sum(sum(c.values()) for c in counts.values())


def check(report: Report = None) -> Report:
    report = report or Report()
    if not BASELINE.exists():
        report.add("术语限定", SKIP, "无基线（先跑 --update 冻结当前状态）")
        return report
    base = json.loads(BASELINE.read_text(encoding="utf-8"))
    cur = scan()
    over, under = [], []
    # 逐词比较（比总量更细：欲望降了、承认涨了也要拦住）
    for rel in sorted(set(cur) | set(base)):
        c, b = cur.get(rel, {}), base.get(rel, {})
        for term in RULES:
            n, allowed = c.get(term, 0), b.get(term, 0)
            if n > allowed:
                over.append((rel, term, n, allowed))
            elif n < allowed:
                under.append((rel, term, n, allowed))
    t_cur = sum(sum(v.values()) for v in cur.values())
    t_base = sum(sum(v.values()) for v in base.values())
    print("  扫描：%d 个文件有未限定用法，合计 %d 处（基线 %d 处）" % (len(cur), t_cur, t_base))
    if under:
        print("  可收紧（低于基线）：%s"
              % "；".join("%s·%s %d<%d" % u for u in under[:6]))
    if over:
        for rel, term, n, allowed in sorted(over, key=lambda x: -(x[2] - x[3]))[:8]:
            print("    %-50s %s %2d 处（上限 %d）" % (rel, term, n, allowed))
        report.add("术语限定", FAIL,
                   "%d 处超出基线（未限定的「欲望／承认／觉察」）" % len(over))
    else:
        report.add("术语限定", PASS, "无新增未限定用法（可收紧 %d 项）" % len(under))
    return report


def freeze() -> int:
    cur = scan()
    BASELINE.write_text(json.dumps(cur, ensure_ascii=False, indent=1, sort_keys=True),
                        encoding="utf-8")
    print("已冻结基线：%d 个文件，合计 %d 处未限定用法 → %s"
          % (len(cur), total_of(cur), BASELINE.name))
    return 0


if __name__ == "__main__":
    if "--update" in sys.argv:
        sys.exit(freeze())
    print("== 用词分层校验（欲望／承认／觉察） ==")
    sys.exit(check().summary())
