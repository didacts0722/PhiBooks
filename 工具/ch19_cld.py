# -*- coding: utf-8 -*-
"""生成《通论》第 19 章因果回路图（自包含 HTML + 内联 SVG）。

设计：六格面板 —— 五个回路（R1/R2/R3 增强，B1/B2 平衡且受抑）+ 一格「不在回路里的并发结果」。
配色取自 dataviz skill 的验证色槽（红=R、蓝=B），已跑 validate_palette.js 六查通过。
坐标全部由脚本计算，避免手画错位。

用法：python 工具/ch19_cld.py
产物：项目/政治经济学/图_通论第19章_因果回路.html
"""
import math
import os

OUT = os.path.join("项目", "政治经济学", "图_通论第19章_因果回路.html")

# ---------- 几何参数 ----------
MARGIN = 28
PANEL_W, PANEL_H = 420, 408
GAP = 20
HEADER_H = 132
COLS = 3
NODE_W, NODE_H = 136, 34
RING_R = 132

W = MARGIN * 2 + COLS * PANEL_W + (COLS - 1) * GAP
H = MARGIN * 2 + HEADER_H + GAP + 2 * PANEL_H + GAP

# ---------- 颜色（dataviz 验证色槽；红=增强 R，蓝=平衡 B） ----------
CSS = """
:root{
  --page:#f9f9f7; --surface:#fcfcfb; --ink:#0b0b0b; --ink2:#52514e;
  --muted:#898781; --hair:#e1e0d9; --ring:#c3c2b7;
  --rloop:#e34948; --bloop:#2a78d6;
}
@media (prefers-color-scheme: dark){
  :root:not([data-theme="light"]){
    --page:#0d0d0d; --surface:#1a1a19; --ink:#ffffff; --ink2:#c3c2b7;
    --muted:#898781; --hair:#2c2c2a; --ring:#383835;
    --rloop:#e66767; --bloop:#3987e5;
  }
}
:root[data-theme="dark"]{
  --page:#0d0d0d; --surface:#1a1a19; --ink:#ffffff; --ink2:#c3c2b7;
  --muted:#898781; --hair:#2c2c2a; --ring:#383835;
  --rloop:#e66767; --bloop:#3987e5;
}
"""

FONT = 'system-ui, -apple-system, "Segoe UI", "Microsoft YaHei", sans-serif'


def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def rect_extent(ux, uy, hw, hh):
    """轴对齐矩形中心到边界、沿方向 (ux,uy) 的距离。"""
    tx = hw / abs(ux) if abs(ux) > 1e-9 else 1e18
    ty = hh / abs(uy) if abs(uy) > 1e-9 else 1e18
    return min(tx, ty)


def ring_positions(n, cx, cy, r):
    pts = []
    for i in range(n):
        a = math.radians(-90 + i * 360.0 / n)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def loop_panel(px, py, spec, idx):
    """一个回路面板：环形节点 + 边 + 极性角标 + 中心回路徽标。"""
    s = []
    color = "var(--rloop)" if spec["family"] == "R" else "var(--bloop)"
    ghost = 0.55 if spec.get("ghost") else 1.0
    n = len(spec["nodes"])
    cx = px + PANEL_W / 2
    cy = py + 58 + (PANEL_H - 58) / 2
    # 圆环半径按节点数微调
    r = RING_R if n <= 5 else RING_R + 6
    pts = ring_positions(n, cx, cy, r)

    s.append(f'<g opacity="{ghost}">')

    # 边（弦）+ 极性角标
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        dx, dy = x2 - x1, y2 - y1
        d = math.hypot(dx, dy)
        ux, uy = dx / d, dy / d
        t1 = rect_extent(ux, uy, NODE_W / 2, NODE_H / 2)
        t2 = rect_extent(ux, uy, NODE_W / 2, NODE_H / 2)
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
            f'<rect x="{x - NODE_W / 2:.1f}" y="{y - NODE_H / 2:.1f}" width="{NODE_W}" '
            f'height="{NODE_H}" rx="8" fill="{fill}" stroke="{color}" stroke-width="1.6"/>'
        )
        if stock:
            s.append(
                f'<line x1="{x - NODE_W / 2 + 5:.1f}" y1="{y - NODE_H / 2:.1f}" '
                f'x2="{x - NODE_W / 2 + 5:.1f}" y2="{y + NODE_H / 2:.1f}" '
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

    # 面板标题（不随 ghost 变淡）
    s.append(
        f'<text x="{px + 16:.1f}" y="{py + 26:.1f}" font-size="15" font-weight="700" '
        f'fill="var(--ink)" font-family=\'{FONT}\'>{esc(spec["title"])}</text>'
    )
    s.append(
        f'<text x="{px + 16:.1f}" y="{py + 44:.1f}" font-size="12" fill="var(--muted)" '
        f'font-family=\'{FONT}\'>{esc(spec["sub"])}</text>'
    )
    if spec.get("pill"):
        pw = 8 + len(spec["pill"]) * 12
        s.append(
            f'<rect x="{px + PANEL_W - pw - 16:.1f}" y="{py + 14:.1f}" width="{pw}" height="21" '
            f'rx="10.5" fill="none" stroke="var(--muted)" stroke-width="1"/>'
            f'<text x="{px + PANEL_W - pw / 2 - 16:.1f}" y="{py + 28.5:.1f}" font-size="11.5" '
            f'fill="var(--muted)" text-anchor="middle" font-family=\'{FONT}\'>{esc(spec["pill"])}</text>'
        )
    # 面板外框
    s.append(
        f'<rect x="{px}" y="{py}" width="{PANEL_W}" height="{PANEL_H}" rx="12" '
        f'fill="none" stroke="var(--hair)" stroke-width="1"/>'
    )
    return "\n".join(s)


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


def header(px, py):
    s = []
    s.append(
        f'<rect x="{px}" y="{py}" width="{W - 2 * MARGIN}" height="{HEADER_H}" rx="12" '
        f'fill="var(--surface)" stroke="var(--hair)" stroke-width="1"/>'
    )
    s.append(
        f'<text x="{px + 18}" y="{py + 26}" font-size="15" font-weight="700" fill="var(--ink)" '
        f'font-family=\'{FONT}\'>§II 的两问结构 —— 这就是全部骨架</text>'
    )
    colw = (W - 2 * MARGIN - 36) / 2
    for k, (t, lines) in enumerate([
        ("① 第一问 · 开环（古典的立足点）",
         ["固定 χ / MEC / r 三因素 → 工资下降的", "直接效应 = 0",
          "古典的错：拿开环（局部）导数冒充闭环响应", "= ignoratio elenchi"]),
        ("② 第二问 · 闭环（凯恩斯的做法）",
         ["放开三因素，看七条渠道的间接影响", "净符号偏负 —— “we can only guess”",
          "能指望的只剩渠道 (4) 预期 与 (5) 利率", "而 (5) 等价于增发货币，受同样限制"]),
    ]):
        bx = px + 18 + k * (colw + 12)
        s.append(
            f'<rect x="{bx}" y="{py + 38}" width="{colw}" height="{HEADER_H - 54}" rx="8" '
            f'fill="none" stroke="var(--hair)" stroke-width="1"/>'
        )
        s.append(
            f'<text x="{bx + 12}" y="{py + 58}" font-size="12.5" font-weight="700" '
            f'fill="var(--ink2)" font-family=\'{FONT}\'>{esc(t)}</text>'
        )
        for i, ln in enumerate(lines):
            wt = "700" if "= 0" in ln or "偏负" in ln else "400"
            s.append(
                f'<text x="{bx + 12}" y="{py + 78 + i * 15}" font-size="11.5" font-weight="{wt}" '
                f'fill="var(--ink2)" font-family=\'{FONT}\'>{esc(ln)}</text>'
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


def build():
    parts = []
    parts.append(f'<svg viewBox="0 0 {W} {H}" width="100%" role="img" '
                 f'aria-label="《通论》第19章因果回路图：三个增强回路与两个受抑的平衡回路" '
                 f'xmlns="http://www.w3.org/2000/svg" font-family=\'{FONT}\'>')
    parts.append(f'''<defs>
<marker id="ah-R" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
  <path d="M 0 0 L 10 5 L 0 10 z" fill="var(--rloop)"/></marker>
<marker id="ah-B" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
  <path d="M 0 0 L 10 5 L 0 10 z" fill="var(--bloop)"/></marker>
<marker id="ah-n" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
  <path d="M 0 0 L 10 5 L 0 10 z" fill="var(--ring)"/></marker>
</defs>''')
    parts.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="var(--page)"/>')
    parts.append(header(MARGIN, MARGIN))

    y0 = MARGIN + HEADER_H + GAP
    cells = [(MARGIN + (i % COLS) * (PANEL_W + GAP),
              y0 + (i // COLS) * (PANEL_H + GAP)) for i in range(6)]
    for i, spec in enumerate(LOOPS):
        parts.append(loop_panel(cells[i][0], cells[i][1], spec, i))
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
    trs = "\n".join(
        "<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>" for r in rows)

    html = f"""<!DOCTYPE html>
<html lang="zh-CN" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>《通论》第19章 · 因果回路图</title>
<style>
{CSS}
*{{box-sizing:border-box}}
body{{margin:0;padding:24px;background:var(--page);color:var(--ink);
  font-family:{FONT};font-size:14px;line-height:1.6}}
h1{{font-size:20px;margin:0 0 6px}}
.sub{{color:var(--ink2);font-size:13px;margin:0 0 18px}}
.card{{background:var(--surface);border:1px solid var(--hair);border-radius:12px;
  padding:16px;margin:18px 0;overflow-x:auto}}
.legend{{display:flex;flex-wrap:wrap;gap:18px;align-items:center;font-size:12.5px;color:var(--ink2)}}
.key{{display:inline-flex;align-items:center;gap:7px}}
.sw{{width:22px;height:0;border-top-width:3px;border-top-style:solid;display:inline-block}}
table{{border-collapse:collapse;width:100%;font-size:12.5px}}
th,td{{text-align:left;padding:8px 10px;border-bottom:1px solid var(--hair);vertical-align:top}}
th{{color:var(--muted);font-weight:600}}
td:first-child{{font-weight:700;white-space:nowrap}}
footer{{color:var(--muted);font-size:12px;margin-top:18px}}
</style>
</head>
<body>
<h1>《通论》第 19 章 · 因果回路图</h1>
<p class="sub">货币工资变化 → 就业量：三个<b>增强</b>回路（红）与两个<b>受抑</b>的平衡回路（蓝）。
负号数偶数为 R、奇数为 B；实线 = +，虚线 = −。</p>
<div class="card">
{chr(10).join(parts)}
</div>
<div class="card legend">
  <span class="key"><span class="sw" style="border-color:var(--rloop)"></span>R 增强回路（红色）</span>
  <span class="key"><span class="sw" style="border-color:var(--bloop)"></span>B 平衡回路（蓝色，弱／受抑）</span>
  <span class="key"><span class="sw" style="border-color:var(--ink2)"></span>＋ 同向边</span>
  <span class="key"><span class="sw" style="border-color:var(--ink2);border-top-style:dashed"></span>− 反向边</span>
  <span class="key">▤ 存量（带左侧竖线）</span>
  <span class="key">‖ 延迟</span>
</div>
<div class="card">
<table>
<thead><tr><th>回路</th><th>类型</th><th>负号数</th><th>环路</th><th>ch.19 锚点</th></tr></thead>
<tbody>
{trs}
</tbody>
</table>
</div>
<footer>诠释性演示：本图只刻画结构关系（无实测数据，非经验预测）。
配色取自 dataviz 验证色槽（红 = 增强 / 蓝 = 平衡），六查通过；颜色跟随实体，同实体同色。
文本锚：<code>原文/政治经济学/extracted/chapters/19_Changes_in_Money_Wages.txt</code>。</footer>
</body>
</html>
"""
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(html)
    print("wrote", OUT, len(html), "chars")
    return OUT


if __name__ == "__main__":
    build()
