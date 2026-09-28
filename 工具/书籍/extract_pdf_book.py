# -*- coding: utf-8 -*-
"""
工具/书籍/extract_pdf_book.py — 扫描/OCR 型 PDF → 结构化书稿 JSON（供 build_pdf_book_epub.py 出 EPUB）

## 该 PDF 的文字层是什么（实测，勿凭常识假设）

它是**图片上的隐藏 OCR 层**，不是版面真实的文本层。三条实测结论：

1. **阅读顺序可用**：逐字框按 y 降序聚合、行内按 x 升序，还原出的文本是连贯的正文
   （`get_text_range()` 同样给出连贯文本，两者一致）。
2. **每页混入约 9.5% 的「杂行」**：`g` / `gg` / `,` / U+FFFE / `-￾` 之类碎片，
   共 1.5 万个；`get_text_range()` 会吞掉它们，逐框重建则看得见 ⇒ **必须显式过滤**。
3. **几何不能用来判段落**（重要更正）：曾以为可用「行首缩进 / 行距」断段，
   但用真值标定后作废——
   · 缩进判据（x0≥104）：真段落命中 **0**、误断 202；
   · 行距判据（gap≥24）：真段落命中 **0**；
   · 行尾空白：5846 个满行行尾里 5847 次出现，无区分度。
   结论：**该层只有阅读顺序，没有可靠版面信息**。

## 段落策略（内容式，不是版面式）

既然版面信息不可用，就按**句子边界 + 长度**切：
在每个「行尾即句末标点」的行尾处，若累积长度 ≥ BLOCK_MIN（220），断一个块。
⇒ 产出的是**内容段落级**的块（不是原书段落）。块偏大、偶有并段，
**卷首「提取说明」必须写明这一条**，不许假装是原书分段。

## 纪律

- 只做**机械修复**（行拼接、页眉页脚、块切分）；
- **错字一律原样保留**（`Wenie`=Wenige、`Ausabe`=Ausgabe 这类掉字母一律不动）——
  一改就无法回查 PDF；《注释规范》八·1「不采用其译文」同理：我们不替 Bubner 写字。

用法:
  python 工具/书籍/extract_pdf_book.py                     # 出结构化 JSON 到 _tmp
  python 工具/书籍/extract_pdf_book.py --pages 6 40        # 只处理页区间（调试）
  python 工具/书籍/extract_pdf_book.py --print 7 8         # 打印某页还原结果（目视核验）
"""
import os, re, sys, json, argparse
from collections import Counter

import pypdfium2 as pdfium

# 控制台按 UTF-8 输出（本书含 » « 与变音字母，Windows 默认 GBK 会崩）
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# ── 书目配置 ──────────────────────────────────────────────────────────
BOOK = {
    "key": "Zur_Sache_der_Dialektik",
    "pdf": os.path.join("二手材料", "Zur Sache der Dialektik (Rüdiger Bubner).pdf"),
    "title": "Zur Sache der Dialektik",
    "author": "Rüdiger Bubner",
    "publisher": "Philipp Reclam jun. Stuttgart",
    "year": "1980",
    "series": "Universal-Bibliothek Nr. 9974 [2]",
    "lang": "de",
    "page_offset": 3,          # 书内页 = PDF 页 − 3（已双锚验证：p.4 首行 Vorwort / p.5 首行「4 Vorwort」）
    "parts": [
        {"id": "vorwort", "label": "Vorwort",
         "first_pdf": 4, "last_pdf": 6, "toc_page": 3},
        {"id": "essay1", "label": "Strukturprobleme dialektischer Logik",
         "first_pdf": 7, "last_pdf": 39, "toc_page": 7},
        {"id": "essay2", "label": "Die »Sache selbst« in Hegels System",
         "first_pdf": 40, "last_pdf": 69, "toc_page": 40},
        {"id": "essay3", "label": "Hegels Logik des Begriffs",
         "first_pdf": 70, "last_pdf": 123, "toc_page": 70},
        {"id": "essay4", "label": "Dialog und Dialektik oder Plato und Hegel",
         "first_pdf": 124, "last_pdf": 160, "toc_page": 124},
        {"id": "biographie", "label": "Biographische Notiz",
         "first_pdf": 161, "last_pdf": 161, "toc_page": 161},
        {"id": "publikationen", "label": "Veröffentlichungen von Rüdiger Bubner",
         "first_pdf": 162, "last_pdf": 163, "toc_page": 162},
        {"id": "inhalt", "label": "Inhalt",
         "first_pdf": 164, "last_pdf": 164, "toc_page": 164},
    ],
    "front_matter_pdf": [1, 2, 3],     # 封面/书名页/版权页（单独成篇）
}

# ── 判据常量（全部由上文的实测得出，改动须重跑标定）────────────────────
WORDY = re.compile(r"[A-Za-zÄÖÜäöüß]{3,}")
LETTERS = re.compile(r"[A-Za-zÄÖÜäöüß]")
SENT_END = re.compile(r"[.!?][»«\"')\]]?$")
Y_TOL = 2.5
BLOCK_MIN = 220            # 块最小长度（内容式切块的阈值）
HF_LEN_RATIO = 0.60        # 页眉页脚判据：短于全页行长中位数的 60%
HF_BAND = 0.10             # 且位于页面 y 范围的上下 10% 带内
BODY_X0_MAX = 560.0


def lines_of_page(pdf, pi):
    """把一页还原成「几何行」：逐字框按 y 聚合、行内按 x 排序、整页按 y 降序。"""
    pg = pdf[pi]
    tp = pg.get_textpage()
    n = tp.count_chars()
    chars = []
    for i in range(n):
        ch = tp.get_text_range(i, 1)
        if ch in ("\r", "\n", ""):
            continue
        try:
            l, b, r, t = tp.get_charbox(i)
        except Exception:
            continue
        chars.append((ch, l, b))

    rows = []
    for ch, l, b in chars:
        for ln in rows:
            if abs(ln["y"] - b) <= Y_TOL:
                ln["cs"].append((l, ch))
                break
        else:
            rows.append({"y": b, "cs": [(l, ch)]})
    for ln in rows:
        ln["cs"].sort(key=lambda p: p[0])
        ln["text"] = "".join(c for _, c in ln["cs"])
        ln["x0"] = ln["cs"][0][0]
        ln["x1"] = ln["cs"][-1][0]
    rows.sort(key=lambda x: -x["y"])
    return rows


def is_real(text):
    """真行判据：≥2 个 3+ 字母词，且字母占比 ≥60%（滤掉 OCR 碎片行）。"""
    t = text.strip()
    if not t:
        return False
    return len(WORDY.findall(t)) >= 2 and len(LETTERS.findall(t)) >= 0.6 * len(t)


def split_header_footer(rows):
    """按位置＋长度剔除页眉页脚（页码、书名页眉）。返回 (正文行, 剔除列表)。"""
    real = [ln for ln in rows if is_real(ln["text"]) and ln["x0"] < BODY_X0_MAX]
    if not real:
        return [], []
    ys = [ln["y"] for ln in real]
    lo, hi = min(ys), max(ys)
    band = (hi - lo) * HF_BAND
    lens = sorted(len(ln["text"]) for ln in real)
    med = lens[len(lens) // 2]
    body, dropped = [], []
    for ln in real:
        near_edge = (hi - ln["y"]) <= band or (ln["y"] - lo) <= band
        if near_edge and len(ln["text"]) < HF_LEN_RATIO * med:
            dropped.append(ln["text"].strip())
            continue
        body.append(ln)
    return body, dropped


def join_lines(prev, nxt):
    """行拼接：行尾连字符接回（词内断词），其余补一个空格。"""
    p, n = prev.rstrip(), nxt.lstrip()
    if not p:
        return n
    if p.endswith("-") and n[:1].islower():
        return p[:-1] + n
    return p + " " + n


def paras_of_page(body, audit):
    """一页正文行 → 内容式块（句子边界 + 最小长度）。返回块文本列表。"""
    blocks, cur = [], ""
    for ln in body:
        cur = join_lines(cur, ln["text"])
        ends_sentence = bool(SENT_END.search(cur.strip()))
        if ends_sentence and len(cur) >= BLOCK_MIN:
            # 引号未闭合时不断（避免在直接引语中途断开）
            if cur.count("»") > cur.count("«"):
                continue
            blocks.append(cur.strip())
            audit["breaks_sentence"] += 1
            cur = ""
    if cur.strip():
        blocks.append(cur.strip())
    return blocks


def render_pages(pdf, pdf_pages, offset):
    """给定 PDF 页号列表 → [(pdf页, [块...])]，附审计。"""
    out, audit = [], Counter()
    for pi in pdf_pages:
        rows = lines_of_page(pdf, pi)
        body, dropped = split_header_footer(rows)
        audit["junk_dropped"] += len([r for r in rows if is_real(r["text"])]) - len(body) - len(dropped)
        audit["hf_dropped"] += len(dropped)
        audit["body_lines"] += len(body)
        blocks = paras_of_page(body, audit)
        out.append((pi, blocks))
    return out, audit


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", nargs=2, type=int, default=None, help="PDF 页区间（1 基闭区间）")
    ap.add_argument("--print", nargs=2, type=int, default=None, help="打印该区间还原结果后退出")
    ap.add_argument("--out", default=os.path.join(ROOT, "_tmp", "bubner_book.json"))
    args = ap.parse_args()

    pdf_path = os.path.join(ROOT, BOOK["pdf"])
    if not os.path.exists(pdf_path):
        print("ERROR: 找不到 PDF:", pdf_path)
        return 1
    pdf = pdfium.PdfDocument(pdf_path)
    total = len(pdf)

    if args.print:
        res, audit = render_pages(pdf, list(range(args.print[0] - 1, args.print[1])), BOOK["page_offset"])
        for pi, blocks in res:
            print(f"########## PDF p.{pi+1}（书内 p.{pi+1-BOOK['page_offset']}）")
            for k, b in enumerate(blocks):
                print(f"  [{k}] ({len(b)}字) {b}")
            print()
        print("审计:", dict(audit))
        return 0

    lo, hi = (args.pages[0], args.pages[1]) if args.pages else (1, total)

    parts_out = []
    total_audit = Counter()
    front = []
    for p in BOOK["parts"]:
        pages = [i - 1 for i in range(max(p["first_pdf"], lo), min(p["last_pdf"], hi) + 1)]
        res, audit = render_pages(pdf, pages, BOOK["page_offset"])
        total_audit.update(audit)
        parts_out.append({
            "id": p["id"], "label": p["label"], "toc_page": p["toc_page"],
            "pages": [{"pdf": pi + 1, "printed": pi + 1 - BOOK["page_offset"], "blocks": b}
                      for pi, b in res],
        })
    if lo <= 1:
        res, audit = render_pages(pdf, [i - 1 for i in BOOK["front_matter_pdf"]], BOOK["page_offset"])
        total_audit.update(audit)
        front = [{"pdf": pi + 1, "blocks": b} for pi, b in res]

    data = {
        "book": {k: v for k, v in BOOK.items() if k != "parts"},
        "front_matter": front,
        "parts": parts_out,
        "audit": dict(total_audit),
    }
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)

    n_parts = len(parts_out)
    n_blocks = sum(len(pg["blocks"]) for p in parts_out for pg in p["pages"])
    n_chars = sum(len(b) for p in parts_out for pg in p["pages"] for b in pg["blocks"])
    print("PDF 页数:", total, "| 处理区间: %d–%d" % (lo, hi))
    print("篇:", n_parts, "| 块:", n_blocks, "| 正文字符:", n_chars)
    print("审计:", dict(total_audit))
    print("已写:", args.out, "%.0f KB" % (os.path.getsize(args.out) / 1024))
    return 0


if __name__ == "__main__":
    sys.exit(main())
