# -*- coding: utf-8 -*-
"""生成《通论》第 19 章因果回路图（自包含 HTML + 内联 SVG）。

设计：六格面板 —— 五个回路（R1/R2/R3 增强，B1/B2 平衡且受抑）+ 一格「不在回路里的并发结果」。
配色取自 dataviz skill 的验证色槽（红=R、蓝=B），已跑 validate_palette.js 六查通过。
坐标全部由脚本计算，避免手画错位。
回路几何（环/极性角标/延迟记号/表头/图例）走共用件 cld_common.py（第二份 CLD 出现时抽出）。

用法：python 工具/图形/ch19_cld.py
产物：项目/政治经济学/图_通论第19章_因果回路.html
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from viz_common import (FONT, INK, PALETTE, ROOT, css_vars, esc,  # noqa: E402
                        shell, svg_bg, svg_open, table as mk_table)
from cld_common import (CLD_CSS, assert_loops, header_boxes,  # noqa: E402
                        legend_html, loop_panel, markers)

OUT = str(ROOT / "项目" / "政治经济学" / "图_通论第19章_因果回路.html")

# ---------- 几何参数 ----------
MARGIN = 28
PANEL_W, PANEL_H = 420, 408
GAP = 20
HEADER_H = 132
COLS = 3

W = MARGIN * 2 + COLS * PANEL_W + (COLS - 1) * GAP
H = MARGIN * 2 + HEADER_H + GAP + 2 * PANEL_H + GAP

# ---------- 颜色角色 → 验证色槽（红=增强 R，蓝=平衡 B；语义与色相对应） ----------
VARS = {**INK, "rloop": PALETTE["red"], "bloop": PALETTE["blue"]}


def plain_panel(px, py, spec):
    """非回路面板：并发的果（并排两个盒子 + 中间断开符号）。"""
    s = []
    s.append(
        f'<rect x="{px}" y="{py}" width="{PANEL_W}" height="{PANEL_H}" rx="12" '
        f'fill="none" stroke="var(--hair)" stroke-width="1"/>'
    )
    s.append(
        f'<text x="{px + 16}" y="{py + 26}" font-size="15" font-weight="700" fill="var(--ink)" '
        f'font-family=\'{FONT}\'>{esc(spec["title"])}</text>'
    )
    s.append(
        f'<text x="{px + 16}" y="{py + 44}" font-size="12" fill="var(--muted)" '
        f'font-family=\'{FONT}\'>{esc(spec["sub"])}</text>'
    )
    # 共因盒
    cw, ch = 200, 38
    cx0 = px + (PANEL_W - cw) / 2
    s.append(
        f'<rect x="{cx0}" y="{py + 78}" width="{cw}" height="{ch}" rx="8" fill="var(--page)" '
        f'stroke="var(--ring)" stroke-width="1.6"/>'
        f'<text x="{px + PANEL_W / 2}" y="{py + 102}" font-size="13.5" font-weight="600" '
        f'fill="var(--ink)" text-anchor="middle" font-family=\'{FONT}\'>就业量 N ↓</text>'
    )
    # 两条分叉
    for k, (lab, note) in enumerate([("实际工资 = MPL ↑", "递减收益"), ("MEC / 投资 ↓", "经预期渠道")]):
        bx = px + 42 + k * 214
        by = py + 200
        s.append(
            f'<path d="M {px + PANEL_W / 2} {py + ch + 80} C {px + PANEL_W / 2} {by - 40}, '
            f'{bx + 92} {by - 60}, {bx + 92} {by}" fill="none" stroke="var(--ring)" '
            f'stroke-width="2" marker-end="url(#ah-n)"/>'
        )
        s.append(
            f'<rect x="{bx}" y="{by}" width="184" height="46" rx="8" fill="var(--surface)" '
            f'stroke="var(--ring)" stroke-width="1.6"/>'
            f'<text x="{bx + 92}" y="{by + 21}" font-size="13" font-weight="600" fill="var(--ink)" '
            f'text-anchor="middle" font-family=\'{FONT}\'>{esc(lab)}</text>'
            f'<text x="{bx + 92}" y="{by + 37}" font-size="11" fill="var(--muted)" '
            f'text-anchor="middle" font-family=\'{FONT}\'>{esc(note)}</text>'
        )
    # 中间断开
    s.append(
        f'<text x="{px + PANEL_W / 2}" y="{py + 262}" font-size="22" fill="var(--muted)" '
        f'text-anchor="middle" font-family=\'{FONT}\'>⊘</text>'
    )
    s.append(
        f'<text x="{px + PANEL_W / 2}" y="{py + 292}" font-size="12" fill="var(--ink2)" '
        f'text-anchor="middle" font-family=\'{FONT}\'>两者之间没有箭头</text>'
    )
    s.append(
        f'<text x="{px + PANEL_W / 2}" y="{py + 312}" font-size="12" fill="var(--ink2)" '
        f'text-anchor="middle" font-family=\'{FONT}\'>是同一个原因的两个果，不是因果链</text>'
    )
    s.append(
        f'<text x="{px + PANEL_W / 2}" y="{py + 348}" font-size="12" fill="var(--muted)" '
        f'text-anchor="middle" font-family=\'{FONT}\'>→ 实际工资不在任何回路里</text>'
    )
    return "\n".join(s)


# ---------- 模型 ----------
LOOPS = [
    dict(id="R1", family="R", title="R1 · 工资—需求螺旋", sub="负号 0 → 增强",
         verdict="负号 0 → R（增强）", pill="§II 渠道 (1)",
         nodes=["货币工资 W", "工资收入 → 消费 D₁", "有效需求 D", "就业量 N", "议价能力"],
         pol=["+", "+", "+", "+", "+"], stocks=["就业量 N"]),
    dict(id="R2", family="R", title="R2 · 债务—通缩螺旋", sub="负号 2 → 增强（需债务存量）",
         verdict="负号 2 → R（增强）", pill="§II 渠道 (7)",
         nodes=["货币工资 W", "价格水平 P", "实际债务 D̄/P", "有效需求 D", "就业量 N", "议价能力"],
         pol=["+", "−", "−", "+", "+", "+"], stocks=["就业量 N", "实际债务 D̄/P"]),
    dict(id="R3", family="R", title="R3 · 预期—投资螺旋", sub="负号 0 → 增强；带延迟",
         verdict="负号 0 → R（增强）", pill="§II 渠道 (4)",
         nodes=["货币工资 W", "长期预期 E", "投资 I（经 MEC）", "有效需求 D", "就业量 N", "议价能力"],
         pol=["+", "+", "+", "+", "+", "+"], stocks=["就业量 N", "长期预期 E"], delay_at=0),
    dict(id="B1", family="B", title="B1 · 实际余额回路", sub="负号 1 → 平衡（弱，受抑）",
         verdict="负号 1 → B（平衡）", pill="§II 渠道 (5)", ghost=True,
         nodes=["货币工资 W", "实际余额 M/W", "有效需求 D", "就业量 N", "议价能力"],
         pol=["−", "+", "+", "+", "+"], stocks=["就业量 N"]),
    dict(id="B2", family="B", title="B2 · 利率回路", sub="负号 3 → 平衡（弱，三重受限）",
         verdict="负号 3 → B（平衡）", pill="§II 渠道 (5)", ghost=True,
         nodes=["货币工资 W", "实际余额 M/W", "利率 r", "投资 I", "有效需求 D", "议价能力"],
         pol=["−", "−", "−", "+", "+", "+"], stocks=["实际债务 —"]),
]

HEADER_TITLE = "§II 的两问结构 —— 这就是全部骨架"
HEADER_COLS = [
    ("① 第一问 · 开环（古典的立足点）",
     ["固定 χ / MEC / r 三因素 → 工资下降的", "直接效应 = 0",
      "古典的错：拿开环（局部）导数冒充闭环响应", "= ignoratio elenchi"]),
    ("② 第二问 · 闭环（凯恩斯的做法）",
     ["放开三因素，看七条渠道的间接影响", "净符号偏负 —— “we can only guess”",
      "能指望的只剩渠道 (4) 预期 与 (5) 利率", "而 (5) 等价于增发货币，受同样限制"]),
]

LEGEND = [
    ("sw", "rloop", False, "R 增强回路（红色）"),
    ("sw", "bloop", False, "B 平衡回路（蓝色，弱／受抑）"),
    ("sw", "ink2", False, "＋ 同向边"),
    ("sw", "ink2", True, "− 反向边"),
    "▤ 存量（带左侧竖线）",
    "‖ 延迟",
]


def build():
    assert_loops(LOOPS)  # 极性奇偶律/重叠/溢出/出处 —— 生成前自检
    parts = []
    parts.append(svg_open(W, H, "《通论》第19章因果回路图：三个增强回路与两个受抑的平衡回路"))
    parts.append(markers({"R": "var(--rloop)", "B": "var(--bloop)", "n": "var(--ring)"}))
    parts.append(svg_bg(W, H))
    parts.append(header_boxes(MARGIN, MARGIN, W - 2 * MARGIN, HEADER_H, HEADER_TITLE,
                              [(t, [(ln, "= 0" in ln or "偏负" in ln) for ln in lines])
                               for t, lines in HEADER_COLS]))

    y0 = MARGIN + HEADER_H + GAP
    cells = [(MARGIN + (i % COLS) * (PANEL_W + GAP),
              y0 + (i // COLS) * (PANEL_H + GAP)) for i in range(6)]
    for i, spec in enumerate(LOOPS):
        parts.append(loop_panel(cells[i][0], cells[i][1], spec))
    parts.append(plain_panel(cells[5][0], cells[5][1], dict(
        title="⊘ 并发的果（不在回路里）",
        sub="实际工资是终点的名字，不是中间变量")))
    parts.append("</svg>")

    rows = [
        ("R1", "增强", "0", "W → 消费 → D → N → 议价能力 → W", "渠道 (1) 再分配压低消费倾向"),
        ("R2", "增强", "2", "W → P → 实际债务 → D → N → 议价能力 → W", "渠道 (7) 通缩与破产；§III(iii) 债务负担"),
        ("R3", "增强", "0", "W → 长期预期 → 投资 → D → N → 议价能力 → W", "渠道 (4) 预期工资跌 2% ≈ 利率升 2%"),
        ("B1", "平衡（受抑）", "1", "W → 实际余额 → D → N → 议价能力 → W", "渠道 (5)；若 M 随价格内生下降则不通"),
        ("B2", "平衡（弱）", "3", "W → 实际余额 → r → 投资 → D → 议价能力 → W", "渠道 (5)；长期利率不敏感＋过度宽松打击信心"),
    ]

    html = shell(
        title="《通论》第19章 · 因果回路图",
        h1="《通论》第 19 章 · 因果回路图",
        subtitle="货币工资变化 → 就业量：三个<b>增强</b>回路（红）与两个<b>受抑</b>的平衡回路（蓝）。\n"
                 "负号数偶数为 R、奇数为 B；实线 = +，虚线 = −。",
        svg="\n".join(parts),
        vars_map=VARS,
        extra_css=CLD_CSS,
        legend=legend_html(LEGEND),
        table_html=mk_table(["回路", "类型", "负号数", "环路", "ch.19 锚点"], rows),
        footer="诠释性演示：本图只刻画结构关系（无实测数据，非经验预测）。\n"
               "配色取自 dataviz 验证色槽（红 = 增强 / 蓝 = 平衡），六查通过；颜色跟随实体，同实体同色。\n"
               "文本锚：<code>原文/政治经济学/extracted/chapters/19_Changes_in_Money_Wages.txt</code>。",
    )
    Path(OUT).parent.mkdir(parents=True, exist_ok=True)
    Path(OUT).write_text(html, encoding="utf-8")
    print("wrote", OUT, len(html), "chars")
    return OUT


if __name__ == "__main__":
    build()
