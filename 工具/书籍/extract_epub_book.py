# -*- coding: utf-8 -*-
"""extract_epub_book.py — EPUB → 书稿（按 spine 分节出 txt，另出全文与索引）

用法：
    python 工具/书籍/extract_epub_book.py "<某本.epub>" [输出目录]

默认输出目录：与该 epub 同级的 `extracted/`

产出：
    00_<标题>.txt … NN_<标题>.txt   每节一份（去标签、段落间空行）
    全文.txt                          按 spine 顺序合并，节间以 ===== 分隔
    index.json                        [{idx,title,file,chars,paras,source}]

设计判据：
  · 只走 spine（阅读顺序），manifest 里未入 spine 的资源不读——避免把封面样式表等当正文
  · 段落保留：把 <p> 与块级结束标签换成空行，再压缩空白；不做断词、不改标点
  · 标题取文档内首个 h1–h4；若正文首段即是标题重复，保留（不改写原文）
  · 中译本常把原文词括注在正文里（如「概念（Begriff）」），一律原样保留——这是后续锚定术语的唯一依据
"""
import json
import re
import sys
import zipfile
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HEAD = re.compile(r"<(h[1-4])[^>]*>(.*?)</\1>", re.S | re.I)
BLOCK_END = re.compile(r"(?i)</p>|</div>|</h[1-6]>|<br\s*/?>")
TAG = re.compile(r"<[^>]+>")


def html_to_paras(html: str):
    """返回 (标题, [段落文本])"""
    m = HEAD.search(html)
    title = ""
    if m:
        title = re.sub(r"\s+", " ", TAG.sub(" ", m.group(2))).strip()
    t = re.sub(r"(?is)<(script|style).*?</\1>", " ", html)
    t = BLOCK_END.sub("\n\n", t)
    t = TAG.sub("", t)
    raw = [re.sub(r"\s+", " ", p).strip() for p in t.split("\n")]
    paras = [p for p in raw if p]
    return title, paras


def safe(name: str) -> str:
    name = re.sub(r'[\\/:*?"<>|]', "_", name)
    return re.sub(r"\s+", "", name)[:40] or "未命名"


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    epub = Path(sys.argv[1])
    if not epub.exists():
        print("找不到:", epub)
        return 2
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else (epub.parent / "extracted")
    out.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(epub) as z:
        names = z.namelist()
        opf = next((n for n in names if n.endswith(".opf")), None)
        if not opf:
            print("无 OPF")
            return 1
        opf_text = z.read(opf).decode("utf-8", errors="replace")
        items = re.findall(r"""<item[^>]*?id=["']([^"']+)["'][^>]*?href=["']([^"']+)["']""", opf_text)
        if not items:
            rev = re.findall(r"""<item[^>]*?href=["']([^"']+)["'][^>]*?id=["']([^"']+)["']""", opf_text)
            items = [(i, h) for h, i in rev]
        idmap = dict(items)
        spine = re.findall(r"""<itemref[^>]*?idref=["']([^"']+)["']""", opf_text)
        ordered = [idmap.get(r, r) for r in spine]
        base = opf.rsplit("/", 1)[0] + "/" if "/" in opf else ""

        index, full_parts = [], []
        for idx, href in enumerate(ordered):
            full = base + href
            if full not in names:
                cand = [n for n in names if n.endswith(href.lstrip("./"))]
                if not cand:
                    continue
                full = cand[0]
            html = z.read(full).decode("utf-8", errors="replace")
            title, paras = html_to_paras(html)
            body = "\n\n".join(paras)
            chars = len(re.sub(r"\s", "", body))
            if chars < 50:          # 封面/空白页跳过
                continue
            label = "%02d_%s" % (idx, safe(title or Path(full).stem))
            (out / (label + ".txt")).write_text(body, encoding="utf-8")
            index.append({
                "idx": idx, "title": title or "(无标题)", "file": label + ".txt",
                "chars": chars, "paras": len(paras), "source": full,
            })
            full_parts.append("===== %s =====\n\n%s" % (title or label, body))

        (out / "全文.txt").write_text("\n\n".join(full_parts), encoding="utf-8")
        (out / "index.json").write_text(
            json.dumps(index, ensure_ascii=False, indent=1), encoding="utf-8")

    print("输出:", out)
    print("%-4s %-30s %8s %6s" % ("序", "标题", "字数", "段数"))
    print("-" * 56)
    for it in index:
        print("%-4d %-30s %8d %6d" % (it["idx"], it["title"][:28], it["chars"], it["paras"]))
    print("-" * 56)
    print("节数 %d ｜ 合计 %d 字" % (len(index), sum(i["chars"] for i in index)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
