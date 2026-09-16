# -*- coding: utf-8 -*-
"""《通论》原文本地预处理（EPUB → 可检索全文 → 按章切分）。

为什么需要它：本项目对拍纪律要求引文以**有文字层的英文本**逐字为准，且要能回查。
EPUB 里的正文被拆在多个 xhtml 里、章节标题形态不统一，直接检索会漏；本工具把
spine 顺序拼成一份全文，再按正文中的 "Chapter N. Title" 行切成 24 个章文件。

用法（工作目录=仓库根）：
    python 工具/keynes_gt_text.py            # 全流程：dump + split
    python 工具/keynes_gt_text.py --dump     # 只生成全文
    python 工具/keynes_gt_text.py --split    # 只用已有全文重新切章

产物（均在 原文/ 下，已被 .gitignore 排除，不入库）：
    原文/政治经济学/extracted/keynes_gt_full.txt
    原文/政治经济学/extracted/chapters/00_目录与版权.txt ... 24_*.txt, _index.txt

已知瑕点：本 EPUB 有零星 OCR 错字（如 "intensifies"/"it we shall call it"/
"chances in money-wages"/"'obvious fact"），引用时按原样保留并标注，不要"顺手改对"。
"""
import argparse
import glob
import html
import os
import re
import zipfile

SRC_GLOB = os.path.join("原文", "政治经济学", "*.epub")
BASE = os.path.join("原文", "政治经济学", "extracted")
FULL = os.path.join(BASE, "keynes_gt_full.txt")
DST = os.path.join(BASE, "chapters")

# 目录/版权区结束于正文之前；正文 Book 1 起于 ~8650 字符处，
# 故以 8000 为界过滤掉目录里那些同名 "Chapter N." 行。
TOC_END = 8000


def strip_html(x: str) -> str:
    """xhtml → 纯文本：去脚本/样式，块级标签转换行，实体解码，压缩空白。"""
    x = re.sub(r"(?is)<(script|style|head).*?</\1>", " ", x)
    x = re.sub(r"(?i)<br\s*/?>", "\n", x)
    x = re.sub(r"(?i)</(p|div|h1|h2|h3|h4|li|tr)>", "\n", x)
    x = re.sub(r"(?s)<[^>]+>", "", x)
    x = html.unescape(x)
    x = re.sub(r"[ \t\xa0]+", " ", x)
    x = re.sub(r"\n{3,}", "\n\n", x)
    return x.strip()


def dump_full() -> str:
    """按 spine 顺序把 EPUB 正文拼成一份全文（章节边界留 ===== [nnn] file ===== 标记）。"""
    src = glob.glob(SRC_GLOB)
    if not src:
        raise SystemExit("未找到 EPUB：%s" % SRC_GLOB)
    src = src[0]
    z = zipfile.ZipFile(src)
    names = [n for n in z.namelist() if n.lower().endswith((".xhtml", ".html", ".htm"))]

    order = []
    opf = [n for n in z.namelist() if n.lower().endswith(".opf")]
    if opf:
        o = z.read(opf[0]).decode("utf-8", "replace")
        idmap = dict(re.findall(r'<item[^>]*id="([^"]+)"[^>]*href="([^"]+)"', o))
        for href, idref in re.findall(r'<item[^>]*href="([^"]+)"[^>]*id="([^"]+)"', o):
            idmap.setdefault(idref, href)
        base = os.path.dirname(opf[0])
        for idref in re.findall(r'<itemref[^>]*idref="([^"]+)"', o):
            h = idmap.get(idref)
            if not h:
                continue
            p = os.path.normpath(os.path.join(base, h)).replace("\\", "/")
            if p in z.namelist():
                order.append(p)

    parts = []
    for i, n in enumerate(order or names):
        t = strip_html(z.read(n).decode("utf-8", "replace"))
        if t:
            parts.append("\n\n===== [%03d] %s =====\n\n" % (i, n) + t)

    os.makedirs(BASE, exist_ok=True)
    full = "\n".join(parts)
    open(FULL, "w", encoding="utf-8").write(full)
    print("全文写出：%s（%d 字符，spine %d 项）" % (FULL, len(full), len(order)))
    return full


def split_chapters(t: str) -> None:
    """按正文中的 'Chapter N. Title' 行切成 24 个章文件（要求章号严格 1..24 连续）。"""
    pat = re.compile(r"(?m)^\s*Chapter\s+(\d+)\.\s*([^\n]{0,120})\s*$")
    marks = [(m.start(), int(m.group(1)), m.group(2).strip())
             for m in pat.finditer(t) if m.start() > TOC_END]

    chosen, seen, last = [], set(), 0
    for off, num, title in marks:
        if num in seen or num != last + 1:
            continue
        chosen.append((off, num, title))
        seen.add(num)
        last = num
    assert [c[1] for c in chosen] == list(range(1, 25)), \
        "章标题锚定失败，命中章号序列：%s" % [c[1] for c in chosen]

    os.makedirs(DST, exist_ok=True)
    for f in os.listdir(DST):
        os.remove(os.path.join(DST, f))

    open(os.path.join(DST, "00_目录与版权.txt"), "w", encoding="utf-8").write(t[:chosen[0][0]])
    index = []
    for i, (off, num, title) in enumerate(chosen):
        end = chosen[i + 1][0] if i + 1 < len(chosen) else len(t)
        body = t[off:end]
        safe = re.sub(r"[^A-Za-z0-9]+", "_", title)[:50].strip("_")
        open(os.path.join(DST, "%02d_%s.txt" % (num, safe)), "w", encoding="utf-8").write(body)
        index.append("%02d  %-72s %7d chars" % (num, title, len(body)))

    open(os.path.join(DST, "_index.txt"), "w", encoding="utf-8").write("\n".join(index) + "\n")
    print("切章写出：%s（%d 章）" % (DST, len(chosen)))


def main() -> None:
    ap = argparse.ArgumentParser(description="《通论》EPUB → 全文 → 分章")
    ap.add_argument("--dump", action="store_true", help="只生成全文")
    ap.add_argument("--split", action="store_true", help="只用已有全文重新切章")
    a = ap.parse_args()

    do_dump = a.dump or not (a.dump or a.split)
    do_split = a.split or not (a.dump or a.split)

    t = dump_full() if do_dump else open(FULL, encoding="utf-8").read()
    if do_split:
        split_chapters(t)


if __name__ == "__main__":
    main()
