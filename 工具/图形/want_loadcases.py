# -*- coding: utf-8 -*-
"""生成「想要的生产」两张图（一个生成器、两个产物；数据同源）。

① `图_想要的生产_衡量骨架.html` —— 纵向脊：14 行的不可逆顺序，四条横贯带
   （⊘①不可通约／⊘②支付能力截断／R★存量／⊘③测量扰动）＋右侧逐行展开＋供能环徽标。
② `图_想要的生产_三工况矩阵.html` —— 同一骨架 × 三个事件（双十一／婚礼／凑首付·学区房），
   每格只放**机制名**；四条横贯带跨满三列。

为什么拆两张（用户裁定"走两张"）：
- 14 行若压进矩阵格（宽 390px），每格只能放一个短语——骨架本身的展开就没地方了；
- 拆开后：①讲**骨架**（行内容展开、单列、可读），②讲**三工况**（横向对比、格内只留机制名）；
- 两张共用同一份 ROWS/MATRIX 数据 ⇒ 接缝改动只需改一个函数。

设计要点（判据）：
- **事件竖、存量横**：事件是列，R★ 是横贯带（全图唯一能横贯时间的元素）；快乐不是存量，
  只能在"估量·MRS 诞生"一行画成一个点。
- **断口行不画箭头**：此处不可直通、只能绕——绕法由矩阵三列给出。
- 来源分层：引擎层＝A 本地锚；骨架层＝B 结构推论；格子里的机制名＝C 外部（页脚列对照锚待补）；
  **所有数字留空**（本地库无此类数据）。

用法：python 工具/图形/want_loadcases.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from viz_common import (FONT, INK, PALETTE, ROOT, esc, shell,  # noqa: E402
                        svg_open, table as mk_table)
from cld_common import CLD_CSS, est_width, legend_html, wrap  # noqa: E402

OUT_SPINE = str(ROOT / "项目" / "政治经济学" / "图_想要的生产_衡量骨架.html")
OUT_MATRIX = str(ROOT / "项目" / "政治经济学" / "图_想要的生产_三工况矩阵.html")

MARGIN = 26
VARS = {**INK, "rloop": PALETTE["red"], "bloop": PALETTE["blue"],
        "brk": PALETTE["critical"], "stock": PALETTE["violet"]}

# ---------- 数据：14 行骨架（行号 → 名称／短语／层级／供能环／展开） ----------
LAYER_ORDER = ["处境", "需要", "衡量", "价格", "制度", "反馈"]
ROWS = [
    dict(n=1, name="处境", short="哪些选择不存在", layer="处境", power="—",
         note="约束决定选项表：哪些选择根本不在桌上（V39 的 C 类）。这一行不产生快乐，只删掉选项。"),
    dict(n=2, name="需要的形成", short="生理 × 社会", layer="需要", power="R3",
         note="需要不是给定的，但它的下限是生理；上限由社会供给——所以 R3 的入口在这一行。"),
    dict(n=3, band="break", name="断口① 不可通约",
         note="快乐在此丢掉：它和别的东西之间没有共同单位。此处不可直通，只能绕——绕法见三工况矩阵。"),
    dict(n=4, name="感知", short="看见（被安排）", layer="衡量", power="R3",
         note="感知可以被外部安排：首页、推送、带看、家长群决定你先看见什么。"),
    dict(n=5, name="排序", short="要哪个（可被代劳）", layer="衡量", power="R2",
         note="排序也能被代劳：榜单、爆款、「别人都有的」替你排好了次序。"),
    dict(n=6, name="估量 → MRS 诞生", short="边际替代率在此诞生", layer="衡量", power="R3／R1",
         note="衡量动作的核心：愿意为 A 放弃多少 B。它也可能被外部直接设定——满减就是替你定义了 MRS。"),
    dict(n=7, band="break", name="断口② 支付能力截断",
         note="穷人的快乐标价更低。此处不可直通：三个事件用三种方式绕（信贷／家庭／无处可去）。"),
    dict(n=8, band="stock", name="参照点 R★",
         note="全图唯一存量，只上不下——棘轮在这里被顶高。快乐不是存量，只能在第 6 行画成一个点。"),
    dict(n=9, name="时间贴现", short="未来折成现在", layer="衡量", power="R3／B2",
         note="倒计时、定金、按揭都是把「以后」搬到「现在」的装置。"),
    dict(n=10, name="社会校准", short="他者入口", layer="衡量", power="R2",
         note="他人的欲求成为我的输入（R2 的入口）——也是测量扰动最重的一行。"),
    dict(n=11, name="表达为价格", short="WTP／影子价格", layer="价格", power="读数",
         note="快乐第一次有了数字：WTP（愿意且能够）／影子价格（从真实选择反推）。"),
    dict(n=12, name="制度读出", short="价格参数／选项表", layer="制度", power="C 类",
         note="数字读成制度：价格、利率、比例、划分。有些制度的作用就是让选项不存在。"),
    dict(n=13, band="break", name="断口③ 测量扰动",
         note="你测的时候，被测的东西在变。此处不可直通——只能接受它变，并把它画进链路。"),
    dict(n=14, name="反馈", short="R★ 更高 → 回到 1", layer="反馈", power="R1",
         note="闭环：这一轮的终点抬高下一轮的起点（R★ 上移）——回到第 1 行时，处境已经变了。"),
]

# ---------- 数据：三个工况 ----------
CASES = [
    dict(key="I", name="Ⅰ · 脉冲", event="双十一", span="一天（预热约三周）",
         loop="R3", loop_name="供给方生产想要环",
         constraint="约束被制度性绕开", b2="花呗／白条／分期——外置给未来的自己",
         b3="最强：榜单与直播改写偏好"),
    dict(key="II", name="Ⅱ · 仪式", event="一场婚礼", span="数月～一年",
         loop="R2", loop_name="承认（Anerkennung）／模仿环",
         constraint="社会约束（行情／面子）", b2="六个钱包——外置给父母（V38 跨代转移）",
         b3="强：行情公布即抬价"),
    dict(key="III", name="Ⅲ · 长周期", event="凑首付·学区房", span="十年",
         loop="B2", loop_name="支付能力环 ＋ C 类处境",
         constraint="硬约束（限购／首付／户籍）", b2="无处可去——直接掉出局",
         b3="中：价格指数改写预期"),
]

# ---------- 数据：矩阵（行号 → {工况: 格}） ----------
CELLS = {
    "I": {
        1: "预售只此一日；规则给定不可议价；「不买就等一年」",
        2: "生理需要极少；几乎全是社会需要（送人／囤货／怕错过）",
        3: "省下的钱与得到的快乐之间没有共同单位",
        4: "首页瀑布／推送／短信／直播间——感知被平台安排",
        5: "榜单、爆款、「猜你喜欢」替你排",
        6: "满减替你设定边际替代率（满 300 减 50）；划线价＝参照点预制",
        7: "花呗／白条／分期把截断绕开（B2 被制度性失效）",
        8: "到手价 vs 划线价：参照点由商家直接生产",
        9: "倒计时／限量／秒杀：把「以后再买」折成「现在必须」",
        10: "「已售 10 万+」／评价数／直播间人数",
        11: "到手价＝WTP 的即时读数",
        12: "定金不退、跨店满减、分期手续费（＝隐含利率）",
        13: "榜单与直播改写偏好；退货＝事后修正",
        14: "次年预售起步价更高（R★ 上移）",
    },
    "II": {
        1: "办不办不由一人定（父母／单位／风俗）；行情既定",
        2: "社会需要为主：被看见、不能比别人差",
        3: "感情与行情不可换算——断口①最锋利处",
        4: "别人的婚礼、朋友圈九宫格、婚庆样片",
        5: "三金／彩礼／酒席／跟拍／婚纱照——排序由「别人都有」决定",
        6: "愿意为「跟拍」放弃多少桌酒席（真实的 MRS 诞生处）",
        7: "六个钱包：家庭内消化（V38 跨代转移）",
        8: "行情表：当地彩礼／份子钱均价",
        9: "先锁酒店（明年涨价）、定金锁价",
        10: "行情公布即抬价——测量扰动的最佳样本",
        11: "彩礼／份子钱＝公开的社会记账价格",
        12: "份子钱记账、婚姻财产规则、婚庆套餐定价",
        13: "行情表改变报价（测的人与被测的人互相抬）",
        14: "下一场按新行情办（R★ 上移）",
    },
    "III": {
        1: "限购／首付比例／户籍＝让选项不存在（C 类教科书）",
        2: "婚姻／学区／落户：需要被制度定义，不是生理",
        3: "「有个家」的意义无法与月供换算",
        4: "中介带看、房价 App、家长群",
        5: "学区／通勤／面积／楼龄——被「能不能上车」压扁",
        6: "愿意为学区放弃多少面积与通勤（三十年的 MRS）",
        7: "硬截断：首付拿不出来就掉出局，无制度绕开",
        8: "邻居买在哪、同龄人是否上车：棘轮最慢也最重",
        9: "三十年按揭＝把未来收入贴现到现在（贴现率＝利率）",
        10: "家长群、学区排位、中介话术",
        11: "成交价／学区溢价／影子价格（租售比）",
        12: "按揭利率、公积金、限购、学区划分（制度参数最硬）",
        13: "价格指数公布改写买卖双方报价",
        14: "上车后 R★＝「月供不能断」：棘轮变成枷锁",
    },
}


def validate():
    """生成前自检：数据结构齐、格子能装下、断口行三列齐全。"""
    assert [r["n"] for r in ROWS] == list(range(1, 15)), "ROWS 必须是 1..14 连续"
    bands = [r["n"] for r in ROWS if r.get("band")]
    assert bands == [3, 7, 8, 13], "四条横贯带必须是 3/7/8/13，实为 %s" % bands
    assert [r["n"] for r in ROWS if r.get("band") == "break"] == [3, 7, 13], "断口三条"
    assert [r["n"] for r in ROWS if r.get("band") == "stock"] == [8], "存量带一条"
    for c in CASES:
        assert c["loop"] in ("R1", "R2", "R3", "B1", "B2"), c["key"]
        for r in ROWS:
            txt = CELLS[c["key"]].get(r["n"])
            assert txt, "缺格：%s 行 %d" % (c["key"], r["n"])
            wrap(txt, 11.5, MATRIX_COL_W - 20, max_lines=2)
    for r in ROWS:
        wrap(r["note"], 11.5, SPINE_NOTE_W, max_lines=2)


# ---------- 图一：衡量骨架 ----------
S_W = 1280
S_HEAD_H = 104
S_LABEL_X, S_LABEL_W = MARGIN, 132
S_NODE_X, S_NODE_W, S_NODE_H = 172, 372, 46
S_NOTE_X = 580
S_NOTE_W = S_W - MARGIN - S_NOTE_X
SPINE_NOTE_W = S_NOTE_W
S_ROW_H, S_BAND_H = 74, 62


def row_y(rows):
    """预计算每行的 y 起点。"""
    ys, y = {}, MARGIN + S_HEAD_H
    for r in rows:
        ys[r["n"]] = y
        y += S_BAND_H if r.get("band") else S_ROW_H
    return ys, y


def fig_spine():
    ys, y_bottom = row_y(ROWS)
    H = int(y_bottom + MARGIN)
    n = len(ROWS)
    cx = S_NODE_X + S_NODE_W / 2
    s = [svg_open(S_W, H, "想要的生产·衡量骨架：14 行的不可逆顺序与四处横贯带")]

    # 标题
    s.append(f'<text x="{MARGIN}" y="{MARGIN + 26}" font-size="19" font-weight="700" '
             f'fill="var(--ink)" font-family=\'{FONT}\'>衡量的骨架 · 14 行的不可逆顺序</text>')
    for i, ln in enumerate([
        "自上而下不可逆：处境 → 需要 → 衡量 → 价格 → 制度 → 反馈。",
        "四条横贯带＝结构项（不随事件变）：三处断口 ＋ 一个存量。断口处不可直通，只能绕。",
        "右侧徽标＝这一行由哪条回路供能（R 红／B 蓝；「读数」「C 类」「—」＝不在回路里）。",
    ]):
        s.append(f'<text x="{MARGIN}" y="{MARGIN + 50 + i * 17}" font-size="11.5" '
                 f'fill="var(--ink2)" font-family=\'{FONT}\'>{esc(ln)}</text>')

    # 左侧层级轨
    for layer in LAYER_ORDER:
        grp = [r for r in ROWS if r.get("layer") == layer]
        if not grp:
            continue
        y0 = ys[grp[0]["n"]] + 6
        y1 = ys[grp[-1]["n"]] + (S_BAND_H if grp[-1].get("band") else S_ROW_H) - 6
        s.append(f'<rect x="{S_LABEL_X}" y="{y0:.0f}" width="4" height="{y1 - y0:.0f}" rx="2" '
                 f'fill="var(--ring)"/>')
        s.append(f'<text x="{S_LABEL_X + 12}" y="{(y0 + y1) / 2 + 4:.0f}" font-size="11.5" '
                 f'fill="var(--muted)" font-family=\'{FONT}\'>{esc(layer)}</text>')

    # 行
    for i, r in enumerate(ROWS):
        ry, h = ys[r["n"]], (S_BAND_H if r.get("band") else S_ROW_H)
        mid = ry + h / 2
        # 脊线（连到下一行）
        if i < n - 1:
            nxt = ROWS[i + 1]
            y1 = ys[nxt["n"]] + 0
            # 只有**断口**处才虚断（不可直通）；存量行是贯通项，连接保持实线
            dashed = (' stroke-dasharray="6 5"'
                      if "break" in (r.get("band"), nxt.get("band")) else "")
            s.append(f'<line x1="{cx}" y1="{ry + (0 if r.get("band") else S_NODE_H / 2 + (h - S_NODE_H) / 2)}" '
                     f'x2="{cx}" y2="{y1 + (0 if nxt.get("band") else (S_ROW_H - S_NODE_H) / 2)}" '
                     f'stroke="var(--hair)" stroke-width="2"{dashed}/>')
        if r.get("band") == "break":
            bx, bw, bh = S_NODE_X, S_W - MARGIN - S_NODE_X, 34
            by = mid - bh / 2
            s.append(f'<rect x="{bx}" y="{by:.0f}" width="{bw}" height="{bh}" rx="8" '
                     f'fill="var(--brk)" fill-opacity="0.10" stroke="var(--brk)" stroke-width="1.2"/>')
            s.append(f'<text x="{bx + 14}" y="{mid + 5:.0f}" font-size="14" fill="var(--brk)" '
                     f'font-family=\'{FONT}\'>⊘</text>')
            s.append(f'<text x="{bx + 34}" y="{mid + 5:.0f}" font-size="12.5" font-weight="700" '
                     f'fill="var(--brk)" font-family=\'{FONT}\'>{esc(r["name"])}</text>')
            s.append(f'<text x="{bx + 34 + est_width(r["name"], 12.5) + 16:.0f}" y="{mid + 5:.0f}" '
                     f'font-size="11.5" fill="var(--ink2)" font-family=\'{FONT}\'>此处不可直通，只能绕</text>')
        elif r.get("band") == "stock":
            bx, bw, bh = S_NODE_X, S_W - MARGIN - S_NODE_X, 34
            by = mid - bh / 2
            s.append(f'<rect x="{bx}" y="{by:.0f}" width="{bw}" height="{bh}" rx="8" '
                     f'fill="var(--stock)" fill-opacity="0.12" stroke="var(--stock)" stroke-width="1.2"/>')
            s.append(f'<text x="{bx + 14}" y="{mid + 5:.0f}" font-size="12.5" font-weight="700" '
                     f'fill="var(--stock)" font-family=\'{FONT}\'>{esc(r["name"])}</text>')
            s.append(f'<text x="{bx + 14 + est_width(r["name"], 12.5) + 16:.0f}" y="{mid + 5:.0f}" '
                     f'font-size="11.5" fill="var(--ink2)" font-family=\'{FONT}\'>'
                     f'存量：只上不下（棘轮）｜此处也是「快乐不是存量」的证明</text>')
        else:
            ny = mid - S_NODE_H / 2
            s.append(f'<rect x="{S_NODE_X}" y="{ny:.0f}" width="{S_NODE_W}" height="{S_NODE_H}" rx="8" '
                     f'fill="var(--surface)" stroke="var(--ring)" stroke-width="1.4"/>')
            s.append(f'<text x="{S_NODE_X + 14}" y="{mid + 5:.0f}" font-size="13" font-weight="600" '
                     f'fill="var(--ink)" font-family=\'{FONT}\'>{r["n"]} {esc(r["name"])}</text>')
            # 供能环徽标
            pw = est_width(r["power"], 11) + 16
            px = S_NODE_X + S_NODE_W - pw - 10
            col = "var(--rloop)" if r["power"][:2] in ("R1", "R2", "R3") else (
                "var(--bloop)" if r["power"][:2] in ("B1", "B2") else "var(--muted)")
            s.append(f'<rect x="{px:.0f}" y="{mid - 10:.0f}" width="{pw:.0f}" height="20" rx="10" '
                     f'fill="none" stroke="{col}" stroke-width="1"/>'
                     f'<text x="{px + pw / 2:.0f}" y="{mid + 4:.0f}" font-size="11" fill="{col}" '
                     f'text-anchor="middle" font-family=\'{FONT}\'>{esc(r["power"])}</text>')
            s.append(f'<text x="{S_NODE_X + 14}" y="{mid + 21:.0f}" font-size="10.5" '
                     f'fill="var(--muted)" font-family=\'{FONT}\'>{esc(r["short"])}</text>')
        # 右侧展开
        lines = wrap(r["note"], 11.5, S_NOTE_W, max_lines=9)
        for k, ln in enumerate(lines):
            ly = mid + 4 + (k - (len(lines) - 1) / 2) * 16
            s.append(f'<text x="{S_NOTE_X}" y="{ly:.0f}" font-size="11.5" fill="var(--ink2)" '
                     f'font-family=\'{FONT}\'>{esc(ln)}</text>')
    s.append("</svg>")

    rows_html = [(r["n"], r["name"], r.get("short", "—"), r.get("power", "—"),
                  r.get("band", "行") == "break" and "⊘ 断口" or
                  (r.get("band") == "stock" and "▤ 存量" or "骨架"), r["note"])
                 for r in ROWS]
    return "\n".join(s), H, rows_html


# ---------- 图二：三工况矩阵 ----------
M_W = 1484  # 26 + 238 + 8 + 3×390 + 2×8 + 26 = 1484（右边界必须等于 M_W - MARGIN）
MATRIX_HEAD_H = 92
MATRIX_COLHEAD_H = 132
MATRIX_LABEL_W = 238
MATRIX_COL_W = 390
MATRIX_GAP = 8
MATRIX_ROW_H = 72
MATRIX_ROWHEAD_H = 30


def fig_matrix():
    x0 = MARGIN + MATRIX_LABEL_W + MATRIX_GAP
    colx = [x0 + k * (MATRIX_COL_W + MATRIX_GAP) for k in range(3)]
    ys, y_bottom = row_y(ROWS)
    top = MARGIN + MATRIX_HEAD_H + MATRIX_COLHEAD_H + MATRIX_ROWHEAD_H
    shift = top - (MARGIN + S_HEAD_H)
    H = int(y_bottom + shift + MARGIN + 24)
    s = [svg_open(M_W, H, "想要的生产·三工况矩阵：同一骨架在三个事件上的读数")]

    s.append(f'<text x="{MARGIN}" y="{MARGIN + 26}" font-size="19" font-weight="700" '
             f'fill="var(--ink)" font-family=\'{FONT}\'>三工况矩阵 · 同一台机器，三种载荷</text>')
    for i, ln in enumerate([
        "行＝衡量的骨架（顺序同《衡量骨架》图）；列＝三个事件。格子里只放机制名，不放情绪。",
        "四个工况问题：Ⅰ 由 R3 承力（供给方生产）｜Ⅱ 由 R2 承力（他者供给）｜Ⅲ 由 B2 承力（硬约束）。",
        "四条横向带跨满三列＝结构项：断口的位置不随事件变，只随结构变；变的只是绕法。",
    ]):
        s.append(f'<text x="{MARGIN}" y="{MARGIN + 50 + i * 17}" font-size="11.5" '
                 f'fill="var(--ink2)" font-family=\'{FONT}\'>{esc(ln)}</text>')

    # 列头
    for k, c in enumerate(CASES):
        cx0 = colx[k]
        s.append(f'<rect x="{cx0}" y="{MARGIN + MATRIX_HEAD_H}" width="{MATRIX_COL_W}" '
                 f'height="{MATRIX_COLHEAD_H}" rx="10" fill="var(--surface)" '
                 f'stroke="var(--hair)" stroke-width="1.4"/>')
        col = "var(--rloop)" if c["loop"][:2] in ("R1", "R2", "R3") else "var(--bloop)"
        s.append(f'<text x="{cx0 + 12}" y="{MARGIN + MATRIX_HEAD_H + 24}" font-size="13" '
                 f'font-weight="700" fill="var(--ink)" font-family=\'{FONT}\'>'
                 f'{esc(c["name"])} · {esc(c["event"])}</text>')
        s.append(f'<text x="{cx0 + 12}" y="{MARGIN + MATRIX_HEAD_H + 42}" font-size="11" '
                 f'fill="var(--muted)" font-family=\'{FONT}\'>时相尺度：{esc(c["span"])}</text>')
        bw = est_width(c["loop"] + " " + c["loop_name"], 11) + 18
        s.append(f'<rect x="{cx0 + 12}" y="{MARGIN + MATRIX_HEAD_H + 50}" width="{bw:.0f}" height="20" '
                 f'rx="10" fill="none" stroke="{col}" stroke-width="1.2"/>'
                 f'<text x="{cx0 + 12 + bw / 2:.0f}" y="{MARGIN + MATRIX_HEAD_H + 64}" font-size="11" '
                 f'fill="{col}" text-anchor="middle" font-family=\'{FONT}\'>'
                 f'{esc(c["loop"])} {esc(c["loop_name"])}</text>')
        for j, (lab, val) in enumerate([("约束", c["constraint"]), ("断口②绕法", c["b2"]),
                                        ("断口③强度", c["b3"])]):
            ly = MARGIN + MATRIX_HEAD_H + 86 + j * 15
            s.append(f'<text x="{cx0 + 12}" y="{ly}" font-size="10.5" fill="var(--ink2)" '
                     f'font-family=\'{FONT}\'>{esc(lab)}：{esc(val)}</text>')

    # 行头
    for k, c in enumerate(CASES):
        s.append(f'<text x="{colx[k] + 10}" y="{top - 9}" font-size="11" fill="var(--muted)" '
                 f'font-family=\'{FONT}\'>工况 {esc(c["key"])}</text>')
    s.append(f'<text x="{MARGIN}" y="{top - 9}" font-size="11" fill="var(--muted)" '
             f'font-family=\'{FONT}\'>行（自上而下不可逆）</text>')

    for i, r in enumerate(ROWS):
        ry = ys[r["n"]] + shift
        h = S_BAND_H if r.get("band") else MATRIX_ROW_H
        band = r.get("band")
        if band:
            color = "var(--brk)" if band == "break" else "var(--stock)"
            s.append(f'<rect x="{MARGIN}" y="{ry:.0f}" width="{M_W - 2 * MARGIN}" height="{h}" rx="6" '
                     f'fill="{color}" fill-opacity="0.09" stroke="{color}" stroke-width="1"/>')
        # 行标签
        mark = "⊘ " if band == "break" else ("▤ " if band == "stock" else "")
        lcol = "var(--brk)" if band == "break" else ("var(--stock)" if band == "stock" else "var(--ink)")
        s.append(f'<text x="{MARGIN + 12}" y="{ry + 26:.0f}" font-size="12.5" font-weight="700" '
                 f'fill="{lcol}" font-family=\'{FONT}\'>{r["n"]} {mark}{esc(r["name"])}</text>')
        s.append(f'<text x="{MARGIN + 12}" y="{ry + 44:.0f}" font-size="10.5" fill="var(--muted)" '
                 f'font-family=\'{FONT}\'>{esc(r.get("short", "结构项"))}</text>')
        # 格子
        for k, c in enumerate(CASES):
            txt = CELLS[c["key"]][r["n"]]
            if not band:
                s.append(f'<rect x="{colx[k]}" y="{ry + 4:.0f}" width="{MATRIX_COL_W}" height="{h - 9}" '
                         f'rx="6" fill="var(--page)" stroke="var(--hair)" stroke-width="1"/>')
            lines = wrap(txt, 11.5, MATRIX_COL_W - 20, max_lines=9)
            for j, ln in enumerate(lines):
                ly = ry + h / 2 + 4 + (j - (len(lines) - 1) / 2) * 15
                s.append(f'<text x="{colx[k] + 10}" y="{ly:.0f}" font-size="11.5" '
                         f'fill="var(--ink2)" font-family=\'{FONT}\'>{esc(ln)}</text>')
        # 骨架行画列间分隔（断口行/存量行不画：此处不可直通）
        if not band and i < len(ROWS) - 1 and not ROWS[i + 1].get("band"):
            for k in range(3):
                s.append(f'<line x1="{colx[k]}" y1="{ry + h - 3:.0f}" x2="{colx[k] + MATRIX_COL_W}" '
                         f'y2="{ry + h - 3:.0f}" stroke="var(--hair)" stroke-width="1"/>')
    s.append("</svg>")

    matrix_rows = [(r["n"], ("⊘ " if r.get("band") == "break" else
                             ("▤ " if r.get("band") == "stock" else "")) + r["name"],
                    CELLS["I"][r["n"]], CELLS["II"][r["n"]], CELLS["III"][r["n"]]) for r in ROWS]
    return "\n".join(s), H, matrix_rows


def build():
    validate()
    LEGEND = [
        ("sw", "brk", False, "⊘ 断口（此处不可直通，只能绕）"),
        ("sw", "stock", False, "▤ 存量（只上不下）"),
        ("sw", "rloop", False, "R 增强回路（承力环）"),
        ("sw", "bloop", False, "B 平衡回路（承力环）"),
        "①不可通约／②支付能力截断／③测量扰动",
    ]

    svg1, h1, rows1 = fig_spine()
    html1 = shell(
        title="想要的生产 · 衡量骨架",
        h1="衡量的骨架 · 14 行的不可逆顺序",
        subtitle="快乐怎样变成价格：<b>14 行的不可逆顺序</b>＋<b>四条横贯带</b>（三处断口 ＋ 一个存量）。<br>"
                 "断口处不可直通，只能绕——绕法见《三工况矩阵》。",
        svg=svg1, vars_map=VARS, extra_css=CLD_CSS, legend=legend_html(LEGEND[:2] + LEGEND[4:]),
        table_html=mk_table(["行", "名称", "短语", "供能环", "类型", "说明"], rows1),
        footer="本图是**骨架层（B 结构推论）**：衡量动作的顺序与断口位置来自本地模型，非实测数据、非经验预测。<br>"
               "本地锚（A）：<code>项目/现象学/承认学说.md</code>（欲望 Begierde=否定对象／满足即空虚）、"
               "<code>viewpoints/base.json</code> V23/V24/V28/V38、<code>项目/现象学/notes/ch4.json</code>。<br>"
               "引擎详版：<code>图_想要的生产_因果回路.html</code>；三工况读数：<code>图_想要的生产_三工况矩阵.html</code>。",
    )
    Path(OUT_SPINE).write_text(html1, encoding="utf-8")

    svg2, h2, rows2 = fig_matrix()
    judge = [
        ("Ⅰ 脉冲 · 双十一", "R3 供给方生产想要环", "约束被制度性绕开（花呗／白条／分期）", "断口③最强"),
        ("Ⅱ 仪式 · 一场婚礼", "R2 承认（Anerkennung）／模仿环", "社会约束（行情／面子）；六个钱包消化②", "断口①最锋利"),
        ("Ⅲ 长周期 · 凑首付·学区房", "B2 支付能力环 ＋ C 类处境", "硬约束（限购／首付／户籍）", "断口②硬截断"),
        ("结构项（三列同有）", "R1 参照点棘轮环", "参照点只上不下——棘轮在全图横贯", "断口位置不变"),
    ]
    drawers = [
        ("A 记账", "定义与恒等式", "换个写法仍成立 ⇒ 不是理论", "「想要」被当成外生常数写进模型时，它被当成了 A 类"),
        ("B 行为", "函数形状（可错，战场）", "有斜率、有阈值、有符号", "本图 14 行里凡是「会被外部接管」的行都属这里（满减即一例）"),
        ("C 处境", "约束：决定哪些选择不存在", "删选项，不改偏好", "限购／首付比例／户籍；也是「穷人标价更低」的上游"),
    ]
    irre = [
        ("① 不一致", "前后偏好矛盾／算错", "是（可用「更理性」治）", "回路之外——排序与估量步骤出错"),
        ("② 不可通约", "快乐无法与别的东西换算", "不是", "断口①；A→S 与 R★→G 之间没有共同单位"),
        ("③ 被生产", "想要来自他者与供给方", "不是个体缺陷", "R2 ＋ R3；把③记在个体账上＝科目记错（V39）"),
    ]
    html2 = shell(
        title="想要的生产 · 三工况矩阵",
        h1="三工况矩阵 · 同一台机器，三种载荷",
        subtitle="同一副骨架（14 行）× 三个事件（双十一／一场婚礼／凑首付·学区房）。<br>"
                 "变的是事件与绕法；<b>不变的是断口的位置</b>——它随结构走，不随事件走。",
        svg=svg2, vars_map=VARS, extra_css=CLD_CSS, legend=legend_html(LEGEND),
        table_html=(mk_table(["行", "骨架", "Ⅰ 双十一", "Ⅱ 一场婚礼", "Ⅲ 凑首付·学区房"], rows2)
                    + mk_table(["工况", "承力环", "约束类型", "断口特征"], judge)
                    + mk_table(["抽屉", "是什么", "判据", "本图哪里用"], drawers)
                    + mk_table(["型", "表现", "是不是非理性", "在本骨架里的位置"], irre)),
        footer="来源分层：<b>引擎层＝A 本地锚</b>（V23/V24/V28/V38、承认学说.md）；"
               "<b>骨架层＝B 结构推论</b>（衡量顺序与断口位置）；"
               "<b>格子里的机制名＝C 外部</b>（非本地材料、未逐字对拍）。<br>"
               "数字纪律：全图无数字，不作经验预测——本地库没有这类数据，有据再填。<br>"
               "对照锚（待补）：双十一活动规则与分期产品条款、彩礼／份子钱行情统计、限购与首付比例政策、"
               "学区划分与学区溢价研究、Girard 模仿欲求（mimetic desire）、鲍德里亚《消费社会》、Hirschman《欲望与利益》、"
               "拉康「欲求是大他者的欲求」（désir）原文出处。",
    )
    Path(OUT_MATRIX).write_text(html2, encoding="utf-8")
    print("wrote", OUT_SPINE, len(html1), "chars")
    print("wrote", OUT_MATRIX, len(html2), "chars")
    return OUT_SPINE, OUT_MATRIX


if __name__ == "__main__":
    build()
