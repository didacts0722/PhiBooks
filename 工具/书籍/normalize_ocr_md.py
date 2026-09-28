# -*- coding: utf-8 -*-
r"""
工具/书籍/normalize_ocr_md.py — 把 OCR 产出的 md 规范化成书稿

## 只修真的错的（每条判据都由实测得出，见下）

对 PaddleOCR-VL-1.6 转出的 `Zur Sache der Dialektik` 逐类核查后的结论：

| 检查项 | 实测 | 是否修 |
|---|---|---|
| 空格 + 逗号 / 分号 / `)` | **0 处** | — |
| 空格 + 句点（4078 处） | **全部是 `[ . . . ]` 省略号**（合法德文排印） | **不修** |
| `die die`（30 处） | **全部是合法关系从句**（`…Meinung, die die Einheit…`） | **不修** |
| 行尾连字符（27 处） | **全部是断词跨段**（`For-` ⏎ `schung`） | **接回** |
| 单字母词 + 句点（602 处） | 学者缩写（`U.`／`S.`／`a.`） | **不修** |
| 原文引号外侧留白（`\s+»` / `«\s+`） | 德文排印习惯 | **不修** |
| 内容缺失 | 无 | — |

**纪律（沿用《注释规范》八·1 精神）**：不替 Bubner 改字。只做**行拼接**这一件机械事，
其余一律原样保留；改了什么、改了几处，全部落审计 JSON。

## 接回规则

行尾 `-` + 下一行（**允许中间有一个空行**——实测 27 处里 22 处跨了空行，因为 OCR
把「跨页/跨列断词」切成了两个块）：若下一行首字符为**小写字母** ⇒ 去掉连字符直接拼
（`For-` + `schung` → `Forschung`，没有空格）。
若下一行首字符为大写 ⇒ **保留连字符**（复合词断行，例如 `Anundfürsich-` ⏎ `Sein`）。

用法:
  python 工具/书籍/normalize_ocr_md.py --dry            # 只报告将改什么
  python 工具/书籍/normalize_ocr_md.py --write          # 落盘（生成 .norm.md + 审计 JSON）
"""
import os, re, sys, json, argparse, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

SRC = os.path.join(
    ROOT, "二手材料",
    "Zur Sache der Dialektik (Universal-Bibliothek) (German Edition) (Rüdiger Bubner) "
    "(z-library.sk, 1lib.sk, z-lib.sk).pdf_by_PaddleOCR-VL-1.6.md")

LOWER = re.compile(r"^[a-zäöüß]")


def join_hyphen_breaks(text):
    """行尾连字符接回。返回 (新文本, 改动列表)。"""
    lines = text.split("\n")
    out, changes = [], []
    i = 0
    while i < len(lines):
        cur = lines[i]
        if cur.rstrip().endswith("-"):
            # 向后跳过一个空行（若存在）
            j = i + 1
            skipped_blank = False
            while j < len(lines) and lines[j].strip() == "":
                j += 1
                skipped_blank = True
            if j < len(lines):
                nxt = lines[j]
                if LOWER.match(nxt.lstrip()):
                    head = cur.rstrip()[:-1]
                    merged = head + nxt.lstrip()
                    changes.append({
                        "line": i + 1, "skipped_blank": skipped_blank,
                        "before": cur.rstrip()[-40:] + " ⏎ " + nxt.lstrip()[:40],
                        "after": (head[-30:] + nxt.lstrip()[:45]),
                    })
                    out.append(merged)
                    i = j + 1
                    continue
        out.append(cur)
        i += 1
    return "\n".join(out), changes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--src", default=SRC)
    args = ap.parse_args()

    if not os.path.exists(args.src):
        print("ERROR: 找不到源 md:", args.src)
        return 1
    raw = open(args.src, encoding="utf-8").read()
    fixed, changes = join_hyphen_breaks(raw)

    print("源:", os.path.basename(args.src))
    print("字符数 %d → %d（差 %d）" % (len(raw), len(fixed), len(raw) - len(fixed)))
    print("接回断词: %d 处（其中跨空行 %d 处）"
          % (len(changes), sum(1 for c in changes if c["skipped_blank"])))
    for c in changes[:8]:
        print("  L%-5d %s" % (c["line"], c["before"]))
        print("         → %s" % c["after"])
    if len(changes) > 8:
        print("  …（其余 %d 处见审计 JSON）" % (len(changes) - 8))

    # 结构自检：标题与分块数应与源一致（只改了行，不改标题）
    for tag in ("# Strukturprobleme dialektischer Logik", "# Die »Sache selbst«",
                "### Hegels Logik des Begriffs", "## Dialog und Dialektik"):
        n_raw = raw.count(tag)
        n_fix = fixed.count(tag)
        flag = "OK" if n_raw == n_fix else "!! 变了"
        print(f"  结构自检 {flag}  {tag!r}: {n_raw} → {n_fix}")

    if not args.write:
        print("\n（dry-run：未落盘。加 --write 落盘）")
        return 0

    base, ext = os.path.splitext(args.src)
    out_md = base + ".norm.md"
    out_audit = base + ".norm.audit.json"
    shutil.copyfile(args.src, out_md)          # 先复制，再整体覆写规范化文本
    with open(out_md, "w", encoding="utf-8") as f:
        f.write(fixed)
    with open(out_audit, "w", encoding="utf-8") as f:
        json.dump({"src": os.path.basename(args.src), "changes": changes},
                  f, ensure_ascii=False, indent=1)
    print("\n已写:", os.path.basename(out_md), "%.0f KB" % (os.path.getsize(out_md) / 1024))
    print("审计:", os.path.basename(out_audit))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
