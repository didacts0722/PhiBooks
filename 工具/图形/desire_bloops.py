# -*- coding: utf-8 -*-
"""生成「欲望的生产 · 调节回路」图（自包含 HTML + 内联 SVG）。

命题：**调节回路（B 环）失效，不是因为弱，是因为它的目标被增强回路接管。**
内容：七条 B 环（B1–B7，各恰 1 个负号，全部过 `assert_loops` 奇偶律断言）
      ＋ 两张判据卡（失效三机制／外置与不可外置）。

为什么单开一张而不并进引擎图：引擎图（`图_欲望的生产_因果回路.html`）已六格，
且 B 环是**另一层**——泵与阀门的区别；本图另加两条结构推论（时间不可外置、B 可驱动 R）。

来源分层：B1/B2 是 A（本地锚，已入引擎图）；B3–B7 的**结构位置是 B 推论**，
其中 B3 的注意力／带宽锚、B6 的身体锚为**对照锚（待补）**（本地库无）。

用法：python 工具/图形/desire_bloops.py
产物：项目/政治经济学/图_欲望的生产_调节回路.html
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from viz_common import (FONT, INK, PALETTE, ROOT, shell,  # noqa: E402
                        svg_bg, svg_open, table as mk_table)
from cld_common import (CLD_CSS, GEO, assert_loops, header_boxes,  # noqa: E402
                        legend_html, loop_panel, markers, panel_frame, panel_head, wrap)

OUT = str(ROOT / "项目" / "政治经济学" / "图_欲望的生产_调节回路.html")

MARGIN = 26
PANEL_W, PANEL_H = 420, 408
GAP = 20
HEADER_H = 150
COLS = 3
W = MARGIN * 2 + COLS * PANEL_W + (COLS - 1) * GAP
H = MARGIN * 2 + HEADER_H + GAP + 3 * PANEL_H + 2 * GAP

VARS = {**INK, "rloop": PALETTE["red"], "bloop": PALETTE["blue"]}

# ---------- 七条调节回路（负号奇数 → B） ----------
LOOPS = [
    dict(id="B1", family="B", title="B1 · 生理饱和环", sub="目标：饱和水平｜延迟：满足滞后于获取",
         verdict="负号 1 → B（调节）", pill="已入引擎图",
         nodes=["欲望 D", "获取行为 A", "满足 S"], pol=["+", "+", "−"], delay_at=1),
    dict(id="B2", family="B", title="B2 · 支付能力环", sub="目标：资源非负｜增益可被信贷调低",
         verdict="负号 1 → B（调节）", pill="已入引擎图",
         nodes=["获取行为 A", "支出 E", "可用资源"], pol=["+", "−", "+"]),
    dict(id="B3", family="B", title="B3 · 时间／注意力环", sub="目标：24 小时预算｜唯一不可外置",
         verdict="负号 1 → B（调节）", pill="对照锚（待补）",
         nodes=["获取行为 A", "占用时间", "可用时间"], pol=["+", "−", "+"]),
    dict(id="B4", family="B", title="B4 · 符号贬值环", sub="目标：区分度不为零｜把刹车变成换挡器",
         verdict="负号 1 → B（调节）", pill="V23 承认制度化",
         nodes=["展示 V", "他人模仿 M", "符号普及 P", "区分度 D", "展示收益"],
         pol=["+", "+", "−", "+", "+"], delay_at=2),
    dict(id="B5", family="B", title="B5 · 后悔／退货环", sub="目标：期望≈实得｜延迟长",
         verdict="负号 1 → B（调节）", pill="「满足即空虚」",
         nodes=["获取行为 A", "期望落空 W", "后悔 R"], pol=["+", "+", "−"], delay_at=2),
    dict(id="B6", family="B", title="B6 · 身体反噬环", sub="目标：精力可维持｜延迟以十年计",
         verdict="负号 1 → B（调节）", pill="无本地锚（占位）",
         nodes=["获取行为 A", "身体损耗 H", "可用精力 E"], pol=["+", "−", "+"], delay_at=1),
    dict(id="B7", family="B", title="B7 · 社会制裁环", sub="目标：社会可接受区间｜换圈层即换区间",
         verdict="负号 1 → B（调节）", pill="V39 C 类约束",
         nodes=["获取行为 A", "越界程度 O", "注视惩罚 S"], pol=["+", "+", "−"]),
]

HEADER_TITLE = "调节回路（B 环）：刹车为什么不生效"
HEADER_COLS = [
    ("① 判据（与「好不好」无关）",
     [("负号奇数个 → B（调节）；偶数个 → R（增强）", False),
      ("更本质的差别：B 环有目标（寻的），R 环没有", False),
      ("所以「欲望停不下来」不是缺刹车", False),
      ("判据：问它的设定点是谁给的", True)]),
    ("② 读法",
     [("七格＝七条调节回路，蓝＝B（负号奇数），‖＝延迟", False),
      ("两张卡＝失效三机制／外置与不可外置", False),
      ("凡答不出「设定点谁给的」，即第③类失效", False),
      ("结论：失效不是弱，是目标被接管", True)]),
]

CARD_A = dict(
    title="⊘ 失效三机制", sub="同样一条回路，可以死在三处",
    rows=[("① 增益≈0", "约束存在但不咬合：B2 对富人（信贷把约束外置）；B7 换圈层即换区间。"),
          ("② 延迟 > R 的周期", "等刹车生效，R★ 已上移一轮：B1 饱和滞后、B5 后悔滞后、B6 以十年计。"),
          ("③ 目标被接管", "B1 瞄的是「饱和」，而饱和的定义被 R1／R2 往上搬 ⇒ 踩得越实，目标跑得越远。")],
    foot="问法：这条回路的设定点是谁给的？答不出「谁给的」，它就已经是第③类。")

CARD_B = dict(
    title="⊘ 外置与不可外置", sub="约束没消失，只是换了承担者",
    rows=[("外置给未来", "信贷／分期（B2，工况Ⅰ 双十一）。"),
          ("外置给家庭", "六个钱包（B2，工况Ⅱ 婚礼；V38 跨代转移）。"),
          ("外置给制度", "配额／限购／首付比例（B2，工况Ⅲ 首付）——直接删选项（V39 的 C 类）。"),
          ("不可外置", "只有时间：信贷能前置收入，不能前置 24 小时（B3）。")],
    foot="⇒ 欲望生产装置（一键下单／预付定金／秒杀倒计时／短视频）都在压缩单位欲望的时间成本；"
         "B4 则把刹车变成换挡器——B 驱动 R。")

TABLE_ROWS = [
    ("B1", "D→+A→+S→−D", "1", "饱和水平", "满足滞后", "② 延迟 ＋ ③ 目标被接管（饱和的定义被 R★ 搬走）", "已入引擎图"),
    ("B2", "A→+E→−可用资源→+A", "1", "资源非负", "短", "① 增益被信贷调低（三个工况三种外置）", "已入引擎图"),
    ("B3", "A→+占用时间→−可用时间→+A", "1", "24 小时预算", "短", "—（唯一不可外置的约束）", "对照锚（待补：注意力／带宽）"),
    ("B4", "V→+M→+P→−D→+收益→+V", "1", "区分度不为零", "中", "—（不刹车，转为换挡器：B 驱动 R）", "V23 承认制度化"),
    ("B5", "A→+期望落空→+后悔→−A", "1", "期望≈实得", "长", "② 延迟（后悔滞后于获取）", "「满足即空虚」"),
    ("B6", "A→+身体损耗→−可用精力→+A", "1", "精力可维持", "极长（十年计）", "② 延迟最长", "无本地锚（占位）"),
    ("B7", "A→+越界程度→+注视惩罚→−A", "1", "社会可接受区间", "中", "① 增益可变（换圈层即换区间）", "V39 C 类约束"),
]

MECH_ROWS = [
    ("① 增益≈0", "约束在，但不咬合", "B2（富人可借贷）、B7（换圈层）", "把约束外置或换场域"),
    ("② 延迟 > R 的周期", "等刹车生效，R 已跑完一轮", "B1、B5、B6", "缩短延迟，或让延迟可见"),
    ("③ 目标被接管", "刹车瞄的设定点由 R 环供给", "B1（饱和的定义被 R★ 搬走）", "调目标——伦理与制度的位置"),
]


def card_panel(px, py, spec):
    """判据卡：标题 + 若干（标签，正文）行 + 结论行。渲染时自检不越界。"""
    s = []
    s += panel_head(px, py, spec["title"], spec["sub"], None)
    y = py + 56
    for lab, txt in spec["rows"]:
        s.append(f'<text x="{px + 16}" y="{y + 12}" font-size="12" font-weight="700" '
                 f'fill="var(--ink)" font-family=\'{FONT}\'>{lab}</text>')
        y += 19
        for ln in wrap(txt, 11.5, PANEL_W - 32, max_lines=3):
            s.append(f'<text x="{px + 16}" y="{y + 11}" font-size="11.5" fill="var(--ink2)" '
                     f'font-family=\'{FONT}\'>{ln}</text>')
            y += 15
        y += 7
    y += 4
    s.append(f'<line x1="{px + 16}" y1="{y}" x2="{px + PANEL_W - 16}" y2="{y}" '
             f'stroke="var(--hair)" stroke-width="1"/>')
    y += 5
    for ln in wrap(spec["foot"], 11.5, PANEL_W - 32, max_lines=3):
        s.append(f'<text x="{px + 16}" y="{y + 11}" font-size="11.5" font-weight="600" '
                 f'fill="var(--ink)" font-family=\'{FONT}\'>{ln}</text>')
        y += 15
    assert y <= py + PANEL_H - 10, "%s 卡片内容越界：y=%d > %d" % (spec["title"], y, py + PANEL_H - 10)
    s += panel_frame(px, py)
    return "\n".join(s)


def build():
    assert_loops(LOOPS)  # 七条 B 环：负号奇数、标签不出盒、标题不撞胶囊、必有出处
    parts = [svg_open(W, H, "欲望的生产·调节回路图：七条 B 环与失效三机制")]
    parts.append(markers({"B": "var(--bloop)", "n": "var(--ring)"}))
    parts.append(svg_bg(W, H))
    parts.append(header_boxes(MARGIN, MARGIN, W - 2 * MARGIN, HEADER_H, HEADER_TITLE, HEADER_COLS))

    y0 = MARGIN + HEADER_H + GAP
    cells = [(MARGIN + (i % COLS) * (PANEL_W + GAP),
              y0 + (i // COLS) * (PANEL_H + GAP)) for i in range(9)]
    for i, spec in enumerate(LOOPS):
        parts.append(loop_panel(cells[i][0], cells[i][1], spec, GEO))
    parts.append(card_panel(cells[7][0], cells[7][1], CARD_A))
    parts.append(card_panel(cells[8][0], cells[8][1], CARD_B))
    parts.append("</svg>")

    legend = legend_html([
        ("sw", "bloop", False, "B 调节回路（负号奇数个）"),
        "‖ 延迟（刹车装在后轮上）",
        "七条环的极性均由 assert_loops 断言，不靠人眼",
    ])
    html = shell(
        title="欲望的生产 · 调节回路",
        h1="调节回路（B 环）· 刹车为什么不生效",
        subtitle="七条调节回路，每条恰 1 个负号 ⇒ B（已过奇偶律断言）。<br>"
                 "判据：B 环有目标（寻的），R 环没有——所以<b>失效不是弱，是目标被接管</b>。",
        svg="\n".join(parts), vars_map=VARS, extra_css=CLD_CSS, legend=legend,
        table_html=(mk_table(["环", "链路（→ 上的符号＝出边极性）", "负号", "目标（设定点）",
                              "延迟", "失效机制", "本地锚"], TABLE_ROWS)
                    + mk_table(["机制", "长什么样", "本例", "对策位置"], MECH_ROWS)),
        footer="来源分层：B1／B2 ＝ <b>A 本地锚</b>（已入 <code>图_欲望的生产_因果回路.html</code>）；"
               "B3–B7 的<b>结构位置＝B 推论</b>；其中 <b>B3 的注意力／带宽锚、B6 的身体锚为对照锚（待补）</b>"
               "（本地库无此类材料，未逐字对拍）。<br>"
               "两条推论：① <b>唯一不可外置的约束是时间</b>（信贷能前置收入，不能前置 24 小时）；"
               "② <b>有些 B 环是发动机</b>（B4 把刹车变成换挡器：B 驱动 R）——故「多装几个刹车」结构上无效。<br>"
               "接口：凯恩斯《通论》的核心手法＝<b>指出一个调节回路不工作</b>（古典「储蓄↑→利率↓→投资↑」，"
               "即第 19 章图里被标为「弱／受抑」的 B1／B2）——同构，属 B 推论·结构对照，非原文命题；"
               "黑格尔：B 环的目标位＝ Sollen（应然）；亚氏：中庸＝给 B 环一个可训练的设定点。",
    )
    Path(OUT).parent.mkdir(parents=True, exist_ok=True)
    Path(OUT).write_text(html, encoding="utf-8")
    print("wrote", OUT, len(html), "chars")
    return OUT


if __name__ == "__main__":
    build()
