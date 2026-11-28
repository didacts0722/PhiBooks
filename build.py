# -*- coding: utf-8 -*-
"""唯一构建入口（根目录只此一个可执行文件）。

用法：
  python build.py pheno            # 现象学 → 笔记/精神现象学_注释版.html
  python build.py lp [part]        # 小逻辑（可只建某编：vorbegriff/sein/essence/begriff）
  python build.py recht [part]     # 法哲学（vorrede/abstrakt/moral/sittlich…）
  python build.py plato            # 巴门尼德 → 笔记/柏拉图_巴门尼德篇_注释版.html
  python build.py engine           # 引擎 → 笔记/黑格尔哲学引擎.html
  python build.py glossary         # 术语主表构建
  python build.py epub             # docs → 移动阅读/哲学工作笔记.epub
  python build.py all              # 全部构建
  python build.py verify           # 校验：工具/校验/全跑.py（必须 PASS 16）
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BUILD = ROOT / "工具" / "构建"

TARGETS = {
    "pheno": "build_pheno_ch123.py",
    "lp": "build_lp.py",
    "recht": "build_recht.py",
    "plato": "build_plato.py",
    "engine": "hegel_build.py",
    "glossary": "build_glossary.py",
    "epub": "build_docs_epub.py",
}
ORDER = ["pheno", "lp", "recht", "plato", "engine", "glossary", "epub"]


def run_one(name: str, extra: list) -> int:
    script = BUILD / TARGETS[name]
    print(f"\n=== build {name}: {script.relative_to(ROOT).as_posix()} {' '.join(extra)} ===")
    return subprocess.call([sys.executable, str(script), *extra], cwd=str(ROOT))


def main() -> int:
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    target, extra = args[0], args[1:]
    if target == "verify":
        return subprocess.call([sys.executable, str(ROOT / "工具" / "校验" / "全跑.py")], cwd=str(ROOT))
    if target == "all":
        rc = 0
        for n in ORDER:
            rc = run_one(n, []) or rc
        return rc
    if target not in TARGETS:
        print(f"未知目标: {target}\n{__doc__}")
        return 2
    return run_one(target, extra)


if __name__ == "__main__":
    sys.exit(main())
