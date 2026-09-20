# -*- coding: utf-8 -*-
"""生成「想要的生产」因果回路图（自包含 HTML + 内联 SVG）。

命题：**想要不是外生常数，是回路的输出** —— 三个增强回路（R1/R2/R3）＋两个弱平衡回路（B1/B2）。
叙事类型：**陷阱型**（自增强默认入阱，无外力则螺旋上升）。
支配性判据：R★ 是存量且棘轮不回退（满足只上移基线、不回落）；B1 的刹车带延迟；B2 只在
流动性约束处咬合 ⇒ R 压过 B，不是靠"非理性"，是靠**时滞与存量**。

形式选型：定为 CLD（而非纵向管道/表格）——本模型的主体是**闭合回路**（想要自我生产），
只有一处非回路项（快乐），故按 MARGIN 六格面板布局，与 图_通论第19章_因果回路.html 同族。
回路几何走共用件 cld_common.py；配色取自 viz_common 的验证色槽（红=R、蓝=B）。

来源纪律：**本地锚** = 项目/现象学/承认学说.md（欲望 Begierde=否定对象／满足即空虚／对象必须是
另一个自我意识）＋ viewpoints/base.json 的 V23/V24/V28/V38；非本地材料（Girard 模仿欲求（mimetic desire）、
鲍德里亚、Hirschman、拉康原文）一律标「对照锚（待补）」，不混入判据。

用法：python 工具/图形/want_production_cld.py
产物：项目/政治经济学/图_想要的生产_因果回路.html
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from viz_common import (FONT, INK, PALETTE, ROOT, css_vars, esc,  # noqa: E402
                        shell, svg_bg, svg_open, table as mk_table)
from cld_common import (CLD_CSS, assert_loops, header_boxes,  # noqa: E402
                        legend_html, loop_panel, markers)

OUT = str(ROOT / "项目" / "政治经济学" / "图_想要的生产_因果回路.html")

# ---------- 几何参数 ----------
MARGIN = 28
PANEL_W, PANEL_H = 420, 408
GAP = 20
HEADER_H = 150
COLS = 3

W = MARGIN * 2 + COLS * PANEL_W + (COLS - 1) * GAP
H = MARGIN * 2 + HEADER_H + GAP + 2 * PANEL_H + GAP

# ---------- 颜色角色 → 验证色槽（红=增强 R，蓝=平衡 B） ----------
VARS = {**INK, "rloop": PALETTE["red"], "bloop": PALETTE["blue"]}

RATCHET = ["参照点 R★"]  # 三个入口共用的棘轮：唯一可积累的状态之一


def notloop_panel(px, py):
    """⊘ 面板：不在回路里的东西 —— 快乐是事件，不是存量。"""
    s = []
    s.append(
        f'<rect x="{px}" y="{py}" width="{PANEL_W}" height="{PANEL_H}" rx="12" '
        f'fill="none" stroke="var(--hair)" stroke-width="1"/>'
    )
    s.append(
        f'<text x="{px + 16}" y="{py + 26}" font-size="15" font-weight="700" fill="var(--ink)" '
        f'font-family=\'{FONT}\'>⊘ 不在回路里的东西</text>'
    )
    s.append(
        f'<text x="{px + 16}" y="{py + 44}" font-size="12" fill="var(--muted)" '
        f'font-family=\'{FONT}\'>快乐在两个盒子之间，没有箭头的那个</text>'
    )
    # 并排两盒 + 中间断开符号
    for k, (bx, lab) in enumerate([(px + 40, "快乐（事件）"), (px + 240, "快乐的存量")]):
        s.append(
            f'<rect x="{bx}" y="{py + 78}" width="140" height="38" rx="8" fill="var(--page)" '
            f'stroke="var(--ring)" stroke-width="1.6"/>'
            f'<text x="{bx + 70}" y="{py + 102}" font-size="13" font-weight="600" fill="var(--ink)" '
            f'text-anchor="middle" font-family=\'{FONT}\'>{esc(lab)}</text>'
        )
    s.append(
        f'<text x="{px + PANEL_W / 2}" y="{py + 105}" font-size="20" fill="var(--muted)" '
        f'text-anchor="middle" font-family=\'{FONT}\'>⊘</text>'
    )
    notes = [
        ("快乐在回路里只出现一次：满足 S 的那一刻", False),
        ("它不回流、不被持有 ——「满足即空虚」", False),
        ("所以「快乐的存量」这一项在结构上不存在", True),
    ]
    for i, (ln, key) in enumerate(notes):
        s.append(
            f'<text x="{px + PANEL_W / 2}" y="{py + 196 + i * 24}" font-size="12" '
            f'font-weight="{"700" if key else "400"}" '
            f'fill="{"var(--ink)" if key else "var(--ink2)"}" text-anchor="middle" '
            f'font-family=\'{FONT}\'>{esc(ln)}</text>'
        )
    s.append(
        f'<text x="{px + PANEL_W / 2}" y="{py + 300}" font-size="12" fill="var(--muted)" '
        f'text-anchor="middle" font-family=\'{FONT}\'>→ 能积累的只有参照点 R★；棘轮就是这条线</text>'
    )
    return "\n".join(s)


# ---------- 模型（负号偶数 → R，奇数 → B） ----------
LOOPS = [
    dict(id="R1", family="R", title="R1 · 参照点棘轮环（满足侧）",
         sub="满足即空虚：S 不留存，只把基线顶上去",
         verdict="负号 0 → R（增强）", pill="V28 个体层",
         nodes=["想要 D", "获取行为 A", "满足 S", "参照点 R★", "匮乏感 G"],
         pol=["+", "+", "+", "+", "+"], stocks=RATCHET),
    dict(id="R2", family="R", title="R2 · 承认／模仿环（他者侧）",
         sub="承认（Anerkennung）＝大他者的欲求",
         verdict="负号 0 → R（增强）", pill="V23 承认制度化",
         nodes=["想要 D", "展示 V", "他人欲求 O", "参照点 R★", "匮乏感 G"],
         pol=["+", "+", "+", "+", "+"], stocks=RATCHET),
    dict(id="R3", family="R", title="R3 · 供给方生产想要环",
         sub="营销／新品／信贷可得性：想要是被造出来的",
         verdict="负号 0 → R（增强）", pill="V38 消费信贷",
         nodes=["供给推力 P", "想要 D", "获取行为 A", "支出 E", "利润 Π"],
         pol=["+", "+", "+", "+", "+"], stocks=["利润 Π"], delay_at=0),
    dict(id="B1", family="B", title="B1 · 生理饱和环",
         sub="唯一的刹车：饱和滞后于获取",
         verdict="负号 1 → B（平衡）", pill="弱 · 带延迟", ghost=True,
         nodes=["想要 D", "获取行为 A", "满足 S"],
         pol=["+", "+", "−"], delay_at=1),
    dict(id="B2", family="B", title="B2 · 支付能力环",
         sub="只在流动性约束处咬合（富人可借贷）",
         verdict="负号 1 → B（平衡）", pill="＝MRS 断口②", ghost=True,
         nodes=["获取行为 A", "支出 E", "可用资源"],
         pol=["+", "−", "+"], stocks=["可用资源"]),
]

HEADER_TITLE = "想要不是给定，是被生产的 —— 三个入口都通向同一个棘轮"
HEADER_COLS = [
    ("① 常识／古典的立足点",
     [("想要 = 外生给定的心理常数 ⇒ 需求可当参数代入", False),
      ("《通论》也把消费倾向列为三个心理因素之一", False),
      ("于是「想要正在被生产」这件事在模型里消失", False),
      ("V39 判据：这是把 B 类（行为）冒充 A 类（记账）", True)]),
    ("② 本图的立足点（想要 = 回路的输出）",
     [("R1 抬高基线：满足不留下，只上移参照点", False),
      ("R2 由他者供给：欲求=大他者的欲求（désir）", False),
      ("R3 由供给方制造：营销／新品／消费信贷", False),
      ("⇒ 三个入口都不由个体掌握，故不可外生", True)]),
]

LEGEND = [
    ("sw", "rloop", False, "R 增强回路（红色）"),
    ("sw", "bloop", False, "B 平衡回路（蓝色，弱／受抑）"),
    ("sw", "ink2", False, "＋ 同向边"),
    ("sw", "ink2", True, "− 反向边"),
    "▤ 存量（带左侧竖线）",
    "‖ 延迟",
    "⊘ 不在回路里",
]

TABLE_ROWS = [
    ("R1", "增强", "0", "D→A→S→R★→G→D",
     "满足即空虚（S 不入存量，只抬基线）；V28 个体层"),
    ("R2", "增强", "0", "D→V→O→R★→G→D",
     "欲求=大他者的欲求（désir）（ch4：对象必须是另一个自我意识）；V23 承认制度化"),
    ("R3", "增强", "0", "P→D→A→E→Π→P",
     "字面的「被生产」：营销／计划性淘汰／消费信贷；V38（接《通论》有效需求＝B 推论）"),
    ("B1", "平衡（弱）", "1", "D→A→S→D",
     "生理饱和；饱和滞后，且被 R★ 上移抵消 ⇒ 压不住 R"),
    ("B2", "平衡（弱）", "1", "A→E→资源→A",
     "只在流动性约束处咬合；＝快乐—MRS 链的断口②（穷人的快乐标价更低）"),
    ("⊘ 快乐", "不在回路里", "—", "—",
     "快乐不是存量：S 处只出现一次，随后被 R★ 吸收"),
]


def build():
    assert_loops(LOOPS)  # 极性奇偶律/重叠/溢出/出处 —— 生成前自检
    parts = []
    parts.append(svg_open(W, H, "想要的生产因果回路图：三个增强回路与两个弱平衡回路"))
    parts.append(markers({"R": "var(--rloop)", "B": "var(--bloop)", "n": "var(--ring)"}))
    parts.append(svg_bg(W, H))
    parts.append(header_boxes(MARGIN, MARGIN, W - 2 * MARGIN, HEADER_H, HEADER_TITLE,
                              HEADER_COLS))

    y0 = MARGIN + HEADER_H + GAP
    cells = [(MARGIN + (i % COLS) * (PANEL_W + GAP),
              y0 + (i // COLS) * (PANEL_H + GAP)) for i in range(6)]
    for i, spec in enumerate(LOOPS):
        parts.append(loop_panel(cells[i][0], cells[i][1], spec))
    parts.append(notloop_panel(cells[5][0], cells[5][1]))
    parts.append("</svg>")

    html = shell(
        title="想要的生产 · 因果回路图",
        h1="想要不是给定，是被生产的 · 因果回路图",
        subtitle="想要不是外生常数，是回路的输出：三个<b>增强</b>回路（红）与两个<b>弱</b>平衡回路（蓝）。<br>"
                 "负号数偶数为 R、奇数为 B；实线 = +，虚线 = −；▤ 是存量。<br>"
                 "支配性判据：R★ 是存量且棘轮不回退（B1 的刹车带延迟），B2 只在流动性约束处咬合。",
        svg="\n".join(parts),
        vars_map=VARS,
        extra_css=CLD_CSS,
        legend=legend_html(LEGEND),
        table_html=mk_table(["回路", "类型", "负号数", "环路", "判据与锚点"], TABLE_ROWS),
        footer="诠释性演示：本图只刻画结构关系（无实测数据，非经验预测）。\n"
               "配色取自 dataviz 验证色槽（红 = 增强 / 蓝 = 平衡），六查通过；颜色跟随实体，同实体同色。\n"
               "本地锚：<code>项目/现象学/承认学说.md</code>（欲望 Begierde=否定对象／满足即空虚／对象必须是另一个自我意识）；"
               "<code>viewpoints/base.json</code> V23 承认制度化 · V24 尚且→已经是 · V28 欲望再生产机制 · V38 消费信贷。\n"
               "对照锚（待补，非本地文献、未逐字对拍）：René Girard 模仿欲求（mimetic desire）、鲍德里亚《消费社会》、"
               "Hirschman《欲望与利益》、拉康「欲求是大他者的欲求」（désir）原文出处。",
    )
    Path(OUT).parent.mkdir(parents=True, exist_ok=True)
    Path(OUT).write_text(html, encoding="utf-8")
    print("wrote", OUT, len(html), "chars")
    return OUT


if __name__ == "__main__":
    build()
