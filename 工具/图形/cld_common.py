# -*- coding: utf-8 -*-
"""因果回路图（CLD）共用机件：回路环面板／表头两栏／箭头标记／图例。

为什么抽：第二个 CLD（欲望的生产）出现时，`ch19_cld.py` 的回路几何被整体复用
（rect_extent／ring_positions／loop_panel／header／markers）⇒ 按「同一份代码被复制
第二次之前就该抽」收为共用件。见 docs/infra-audit.md 契约。

抽取的硬门禁：重构后**旧产物 SVG 必须逐字一致**（工具/校验/产物对拍.py）——
只减代码，不改产物。

纪律：
- 几何由调用方以 `geo` 传入，本文件不藏坐标常量；
- 文本一律过 `esc()`；色值只能间接引用 viz_common 的**验证色槽**（`var(--rloop)` 等）；
- 回路身份不用颜色以外的通道承载（极性另用实线/虚线 + 角标）。

用法（生成器一侧）：
    from viz_common import INK, PALETTE, css_vars, shell
    from cld_common import CLD_CSS, legend_html, loop_panel, markers, header_boxes
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from viz_common import FONT, esc  # noqa: E402

# 回路面板默认几何（调用方可按需覆盖，不改动默认可保证与既有产物一致）
GEO = dict(PANEL_W=420, PANEL_H=408, NODE_W=136, NODE_H=34, RING_R=132, HEAD_H=58)

# 图例与表格的共用样式（两图一致）
CLD_CSS = """.legend{display:flex;flex-wrap:wrap;gap:18px;align-items:center;font-size:12.5px;color:var(--ink2)}
.key{display:inline-flex;align-items:center;gap:7px}
.sw{width:22px;height:0;border-top-width:3px;border-top-style:solid;display:inline-block}
td:first-child{font-weight:700;white-space:nowrap}"""


def rect_extent(ux, uy, hw, hh):
    """轴对齐矩形中心到边界、沿方向 (ux,uy) 的距离。"""
    tx = hw / abs(ux) if abs(ux) > 1e-9 else 1e18
    ty = hh / abs(uy) if abs(uy) > 1e-9 else 1e18
    return min(tx, ty)


def ring_positions(n, cx, cy, r):
    """n 个节点均匀排在圆心 (cx,cy)、半径 r 的环上，起点在正上方，顺时针。"""
    pts = []
    for i in range(n):
        a = math.radians(-90 + i * 360.0 / n)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def est_width(s: str, size: float) -> float:
    """粗估文本宽度（CJK 按全宽、其余按 0.55 宽）——只用于防溢出断言，不参与绘制。"""
    return sum(size if ord(c) > 0x2E80 else size * 0.55 for c in s)


def wrap(text: str, size: float, maxw: float, max_lines: int = None) -> list:
    """按粗估宽度折行（CJK 全宽）；优先在标点处断。给定 max_lines 则超行即报错。

    与 `est_width` **共用同一把尺子**：折行宽度与断言宽度同源，否则会出现
    「断言说放得下、图上却溢出」——这类不一致在无头环境里看不见。
    """
    lines, cur = [], ""
    for ch in text:
        if cur and est_width(cur + ch, size) > maxw:
            cut = -1
            for p in ("；", "，", "、", "／", "：", "（", " "):
                cut = max(cut, cur.rfind(p))
            if cut >= len(cur) * 0.55:
                lines.append(cur[:cut + 1])
                cur = cur[cut + 1:]
            else:
                lines.append(cur)
                cur = ""
        cur += ch
    if cur:
        lines.append(cur)
    if max_lines is not None and len(lines) > max_lines:
        raise ValueError("文本需 %d 行 > 上限 %d 行：%s" % (len(lines), max_lines, text))
    return lines


def assert_loops(loops, geo=None) -> None:
    """模型层自检：生成前跑，错在生成时炸，不靠人眼看图。

    1. **极性奇偶律**：负号偶数 → R、奇数 → B（必须与声明的 family 一致）——
       SD 的第一条纪律，此前只写在注释里，现改为断言。
    2. **相邻节点盒不重叠**：环上相邻弦长 ≥ 节点盒宽。
    3. **文本不溢出**：节点标签不出盒；面板标题不与右上胶囊重叠。
    4. **回路必须有出处**：每条回路都要有 pill（锚点），无据不入。
    """
    g = {**GEO, **(geo or {})}
    for spec in loops:
        n = len(spec["nodes"])
        pol = spec["pol"]
        assert len(pol) == n, "%s: pol 长度 %d ≠ 节点数 %d" % (spec["id"], len(pol), n)
        neg = sum(1 for p in pol if p == "-" or p == "−")
        want = "R" if neg % 2 == 0 else "B"
        assert spec["family"] == want, (
            "%s: 负号 %d 个（%s）→ 应为 %s，但声明为 %s"
            % (spec["id"], neg, "偶" if neg % 2 == 0 else "奇", want, spec["family"]))
        assert spec.get("pill"), "%s: 缺 pill —— 回路必须标出处（无据不入）" % spec["id"]
        r = g["RING_R"] if n <= 5 else g["RING_R"] + 6
        chord = 2 * r * math.sin(math.pi / n)
        assert chord >= g["NODE_W"], (
            "%s: 环上弦长 %.1f < 节点盒宽 %d，%d 个节点会重叠"
            % (spec["id"], chord, g["NODE_W"], n))
        for lab in spec["nodes"]:
            w = est_width(lab, 13.5)
            assert w <= g["NODE_W"] - 8, (
                "%s: 节点标签「%s」约 %.0fpx，超出盒宽 %d" % (spec["id"], lab, w, g["NODE_W"]))
        tw = est_width(spec["title"], 15)
        pw = 8 + len(spec["pill"]) * 12
        assert tw + pw + 32 <= g["PANEL_W"], (
            "%s: 标题约 %.0fpx + 胶囊 %dpx 会重叠（面板宽 %d）"
            % (spec["id"], tw, pw, g["PANEL_W"]))


def markers(fills: dict) -> str:
    """箭头标记定义块。fills: {后缀: 颜色变量}，如 {"R": "var(--rloop)"}。

    引用方式： marker-end="url(#ah-R)"。
    """
    body = "".join(
        '<marker id="ah-%s" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" '
        'markerHeight="7" orient="auto-start-reverse">\n'
        '  <path d="M 0 0 L 10 5 L 0 10 z" fill="%s"/></marker>\n' % (k, v)
        for k, v in fills.items())
    return "<defs>\n" + body + "</defs>"


def panel_frame(px, py, geo=None) -> list:
    """面板外框。"""
    g = {**GEO, **(geo or {})}
    return [
        f'<rect x="{px}" y="{py}" width="{g["PANEL_W"]}" height="{g["PANEL_H"]}" rx="12" '
        f'fill="none" stroke="var(--hair)" stroke-width="1"/>'
    ]


def panel_head(px, py, title, sub, pill=None, geo=None) -> list:
    """面板标题区：主标题 + 副标题 +（可选）右侧胶囊标签。"""
    g = {**GEO, **(geo or {})}
    s = [
        f'<text x="{px + 16:.1f}" y="{py + 26:.1f}" font-size="15" font-weight="700" '
        f'fill="var(--ink)" font-family=\'{FONT}\'>{esc(title)}</text>',
        f'<text x="{px + 16:.1f}" y="{py + 44:.1f}" font-size="12" fill="var(--muted)" '
        f'font-family=\'{FONT}\'>{esc(sub)}</text>',
    ]
    if pill:
        pw = 8 + len(pill) * 12
        s.append(
            f'<rect x="{px + g["PANEL_W"] - pw - 16:.1f}" y="{py + 14:.1f}" width="{pw}" height="21" '
            f'rx="10.5" fill="none" stroke="var(--muted)" stroke-width="1"/>'
            f'<text x="{px + g["PANEL_W"] - pw / 2 - 16:.1f}" y="{py + 28.5:.1f}" font-size="11.5" '
            f'fill="var(--muted)" text-anchor="middle" font-family=\'{FONT}\'>{esc(pill)}</text>'
        )
    return s


def loop_panel(px, py, spec, geo=None) -> str:
    """一个回路面板：环形节点 + 边 + 极性角标 + 中心回路徽标。

    spec 键：
      id/family  回路名与家族（"R" 增强 / "B" 平衡）——family 决定颜色
      title/sub  面板标题与副标题
      verdict    中心徽标下方的一句话判词
      nodes/pol  环形节点名与**出边**极性（pol[i] = nodes[i] → nodes[i+1]）
      stocks     哪些节点是存量（画左侧竖线）
      delay_at   哪条出边带延迟记号（索引同 pol）
      pill       右上角胶囊标签（锚点/出处）
      ghost      True = 变淡（弱/受抑的回路）
    """
    g = {**GEO, **(geo or {})}
    PW, PH = g["PANEL_W"], g["PANEL_H"]
    NW, NH, RR = g["NODE_W"], g["NODE_H"], g["RING_R"]

    s = []
    color = "var(--rloop)" if spec["family"] == "R" else "var(--bloop)"
    ghost = 0.55 if spec.get("ghost") else 1.0
    n = len(spec["nodes"])
    cx = px + PW / 2
    cy = py + g["HEAD_H"] + (PH - g["HEAD_H"]) / 2
    # 圆环半径按节点数微调
    r = RR if n <= 5 else RR + 6
    pts = ring_positions(n, cx, cy, r)

    s.append(f'<g opacity="{ghost}">')

    # 边（弦）+ 极性角标
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        dx, dy = x2 - x1, y2 - y1
        d = math.hypot(dx, dy)
        ux, uy = dx / d, dy / d
        t1 = rect_extent(ux, uy, NW / 2, NH / 2)
        t2 = rect_extent(ux, uy, NW / 2, NH / 2)
        sx, sy = x1 + ux * t1, y1 + uy * t1
        ex, ey = x2 - ux * t2, y2 - uy * t2
        pol = spec["pol"][i]
        dash = "" if pol == "+" else ' stroke-dasharray="7 5"'
        s.append(
            f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" '
            f'stroke="{color}" stroke-width="2"{dash} marker-end="url(#ah-{spec["family"]})"/>'
        )
        # 极性角标：弦中点向外偏移
        mx, my = (sx + ex) / 2, (sy + ey) / 2
        rx, ry = mx - cx, my - cy
        rd = math.hypot(rx, ry) or 1
        bx, by = mx + rx / rd * 15, my + ry / rd * 15
        s.append(
            f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="9.5" fill="var(--surface)" '
            f'stroke="{color}" stroke-width="1.2"/>'
            f'<text x="{bx:.1f}" y="{by + 4.6:.1f}" font-size="13" font-weight="700" '
            f'fill="{color}" text-anchor="middle" font-family=\'{FONT}\'>{pol}</text>'
        )
        # 延迟记号
        if spec.get("delay_at") == i:
            ax = sx + (ex - sx) * 0.62
            ay = sy + (ey - sy) * 0.62
            nx, ny = -uy, ux
            for k in (-4, 4):
                s.append(
                    f'<line x1="{ax + nx * k:.1f}" y1="{ay + ny * k:.1f}" '
                    f'x2="{ax + nx * k + ux * 11:.1f}" y2="{ay + ny * k + uy * 11:.1f}" '
                    f'stroke="var(--ink2)" stroke-width="2.4" stroke-linecap="round"/>'
                )
            s.append(
                f'<text x="{ax + 26:.1f}" y="{ay - 12:.1f}" font-size="11" fill="var(--ink2)" '
                f'text-anchor="middle" font-family=\'{FONT}\'>延迟</text>'
            )

    # 节点盒
    for i, (x, y) in enumerate(pts):
        stock = spec["nodes"][i] in spec.get("stocks", [])
        fill = "var(--page)" if stock else "var(--surface)"
        s.append(
            f'<rect x="{x - NW / 2:.1f}" y="{y - NH / 2:.1f}" width="{NW}" '
            f'height="{NH}" rx="8" fill="{fill}" stroke="{color}" stroke-width="1.6"/>'
        )
        if stock:
            s.append(
                f'<line x1="{x - NW / 2 + 5:.1f}" y1="{y - NH / 2:.1f}" '
                f'x2="{x - NW / 2 + 5:.1f}" y2="{y + NH / 2:.1f}" '
                f'stroke="{color}" stroke-width="2.2"/>'
            )
        s.append(
            f'<text x="{x:.1f}" y="{y + 5:.1f}" font-size="13.5" font-weight="600" '
            f'fill="var(--ink)" text-anchor="middle" font-family=\'{FONT}\'>{esc(spec["nodes"][i])}</text>'
        )

    # 中心徽标
    s.append(
        f'<text x="{cx:.1f}" y="{cy - 2:.1f}" font-size="30" font-weight="800" '
        f'fill="{color}" text-anchor="middle" font-family=\'{FONT}\'>{spec["id"]}</text>'
    )
    s.append(
        f'<text x="{cx:.1f}" y="{cy + 20:.1f}" font-size="12.5" fill="var(--ink2)" '
        f'text-anchor="middle" font-family=\'{FONT}\'>{esc(spec["verdict"])}</text>'
    )
    s.append("</g>")

    # 面板标题（不随 ghost 变淡）+ 外框
    s += panel_head(px, py, spec["title"], spec["sub"], spec.get("pill"), g)
    s += panel_frame(px, py, g)
    return "\n".join(s)


def header_boxes(px, py, box_w, height, title, cols) -> str:
    """表头：左侧一行标题 + 下方若干并列小盒（每盒一个标题 + 若干行）。

    cols: [(盒标题, [(行文本, 是否加粗), ...]), ...]
    box_w: 表头外框总宽（= 画布宽 - 2 * 页边距）
    """
    s = []
    s.append(
        f'<rect x="{px}" y="{py}" width="{box_w}" height="{height}" rx="12" '
        f'fill="var(--surface)" stroke="var(--hair)" stroke-width="1"/>'
    )
    s.append(
        f'<text x="{px + 18}" y="{py + 26}" font-size="15" font-weight="700" fill="var(--ink)" '
        f'font-family=\'{FONT}\'>{esc(title)}</text>'
    )
    colw = (box_w - 36) / len(cols)
    for k, (t, lines) in enumerate(cols):
        bx = px + 18 + k * (colw + 12)
        s.append(
            f'<rect x="{bx}" y="{py + 38}" width="{colw}" height="{height - 54}" rx="8" '
            f'fill="none" stroke="var(--hair)" stroke-width="1"/>'
        )
        s.append(
            f'<text x="{bx + 12}" y="{py + 58}" font-size="12.5" font-weight="700" '
            f'fill="var(--ink2)" font-family=\'{FONT}\'>{esc(t)}</text>'
        )
        for i, (ln, bold) in enumerate(lines):
            wt = "700" if bold else "400"
            s.append(
                f'<text x="{bx + 12}" y="{py + 78 + i * 15}" font-size="11.5" font-weight="{wt}" '
                f'fill="var(--ink2)" font-family=\'{FONT}\'>{esc(ln)}</text>'
            )
    return "\n".join(s)


def legend_html(items) -> str:
    """图例条。items 元素二选一：
      ("sw", 颜色变量名, 是否虚线, 文本)  —— 带线段样张
      文本                                —— 纯文字项
    """
    out = ['<div class="card legend">']
    for it in items:
        if isinstance(it, tuple):
            _, color, dashed, label = it
            style = "border-color:var(--%s)" % color
            if dashed:
                style += ";border-top-style:dashed"
            out.append('  <span class="key"><span class="sw" style="%s"></span>%s</span>'
                       % (style, label))
        else:
            out.append('  <span class="key">%s</span>' % it)
    out.append("</div>\n")
    return "\n".join(out)
