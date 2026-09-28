# -*- coding: utf-8 -*-
"""
工具/书籍/ocr_engine.py — OCR 后端适配层（多后端，自动探测）

## 为什么需要这一层

本机实测（2026-09-06）：
  · `paddleocr` 未装；**`paddlepaddle` 已坏**——`import paddle` 报
    `ImportError: DLL load failed while importing libpaddle` ⇒ PaddleOCR 路线有风险；
  · `rapidocr-onnxruntime`（= 旧版 rapidocr 1.2.3）未装，德文支持弱；
  · **`rapidocr>=3.9` 才带 PP-OCRv6，语种表含 `german`**（德文专用识别模型）。
    来源：https://rapidai.github.io/RapidOCRDocs/main/en/model_list/

所以本层**不绑定任何一家**：按优先级探测可用的后端，统一吐出同一种结构
`[(box, text, score), ...]`，上层（重 OCR 脚本）不需要知道后面是谁。

## 统一输出

`recognize(image)` → `list[dict]`，每项：
    {"box": [[x,y]×4], "text": str, "score": float}
已按「先上后下、再左到右」排序（行重建用它）。

## 支持的调用路径（按签名差异逐个试，不猜）

1. `rapidocr.RapidOCR`（v3.x）：`engine(img)` → `result.txts/.boxes/.scores`
2. `rapidocr_onnxruntime.RapidOCR`（v1.x）：`engine(img)` → `(result, elapse)`，
   `result` = `[[box, text, score], ...]`
3. `paddleocr.PaddleOCR`（v3.x）：`engine.predict(img)` → `[{"rec_texts","rec_scores","rec_polys"}]`
4. `paddleocr.PaddleOCR`（v2.x）：`engine.ocr(img)` → `[[[box, (text, score)], ...]]`
"""
import sys


def _sort_items(items):
    """按阅读顺序排序：行（y 中心 10px 分桶）自上而下，行内自左而右。"""
    def key(it):
        ys = [p[1] for p in it["box"]]
        xs = [p[0] for p in it["box"]]
        return (round(sum(ys) / len(ys) / 10.0), sum(xs) / len(xs))
    return sorted(items, key=key)


class RapidOCRBackend:
    name = "rapidocr"

    def __init__(self, lang="german", **kw):
        from rapidocr import RapidOCR          # v3.x
        self.engine = RapidOCR()
        self.lang = lang

    def recognize(self, image):
        res = self.engine(image)
        txts = getattr(res, "txts", None) or []
        boxes = getattr(res, "boxes", None)
        scores = getattr(res, "scores", None) or [1.0] * len(txts)
        items = []
        for t, b, s in zip(txts, boxes if boxes is not None else [None] * len(txts), scores):
            if b is None:
                continue
            items.append({"box": [[float(x), float(y)] for x, y in b],
                          "text": str(t), "score": float(s)})
        return _sort_items(items)


class RapidOCROnnxBackend:
    name = "rapidocr_onnxruntime"

    def __init__(self, **kw):
        from rapidocr_onnxruntime import RapidOCR
        self.engine = RapidOCR()

    def recognize(self, image):
        out = self.engine(image)
        result = out[0] if isinstance(out, tuple) else out
        items = []
        for row in (result or []):
            if not row or len(row) < 3:
                continue
            box, text, score = row[0], row[1], row[2]
            items.append({"box": [[float(x), float(y)] for x, y in box],
                          "text": str(text), "score": float(score)})
        return _sort_items(items)


class PaddleOCRBackend:
    name = "paddleocr"

    def __init__(self, lang="german", **kw):
        from paddleocr import PaddleOCR
        self.lang = lang
        # v3/v2 的构造参数不同：逐个试，不猜
        for kwargs in ({"lang": lang, "use_textline_orientation": False},
                       {"lang": lang, "use_angle_cls": False},
                       {"lang": lang}):
            try:
                self.engine = PaddleOCR(**kwargs)
                self.engine_kwargs = kwargs
                break
            except Exception:
                continue
        else:
            raise RuntimeError("PaddleOCR 构造失败（参数不兼容）")

    def recognize(self, image):
        # v3.x：predict
        if hasattr(self.engine, "predict"):
            try:
                out = self.engine.predict(image)
                items = []
                for page in (out or []):
                    d = page if isinstance(page, dict) else getattr(page, "json", {})
                    d = d.get("res", d) if isinstance(d, dict) else d
                    txts = d.get("rec_texts", [])
                    scores = d.get("rec_scores", [1.0] * len(txts))
                    polys = d.get("rec_polys", d.get("rec_boxes", [None] * len(txts)))
                    for t, s, p in zip(txts, scores, polys):
                        if p is None:
                            continue
                        items.append({"box": [[float(x), float(y)] for x, y in p],
                                      "text": str(t), "score": float(s)})
                if items:
                    return _sort_items(items)
            except Exception:
                pass
        # v2.x：ocr
        out = self.engine.ocr(image)
        items = []
        for page in (out or []):
            for row in (page or []):
                box, (text, score) = row[0], row[1]
                items.append({"box": [[float(x), float(y)] for x, y in box],
                              "text": str(text), "score": float(score)})
        return _sort_items(items)


BACKENDS = [RapidOCRBackend, PaddleOCRBackend, RapidOCROnnxBackend]


def probe(verbose=True):
    """探测哪些后端真的可用。返回 (可用后端类列表, 报告行列表)。

    判据：**真的构造一次**（不是只看 import）——构造失败即不可用，
    并把异常原文带出来（照 AGENTS.md「凡未真实执行，即不得报通过」）。
    """
    ok, report = [], []
    for cls in BACKENDS:
        try:
            import importlib
            mod = {"rapidocr": "rapidocr",
                   "rapidocr_onnxruntime": "rapidocr_onnxruntime",
                   "paddleocr": "paddleocr"}[cls.name]
            importlib.import_module(mod)
        except Exception as e:
            report.append((cls.name, "缺包", f"{type(e).__name__}: {e}"))
            continue
        try:
            inst = cls()
            ok.append((cls, inst))
            report.append((cls.name, "可用", f"构造成功 {getattr(inst, 'engine_kwargs', '')}"))
        except Exception as e:
            report.append((cls.name, "构造失败", f"{type(e).__name__}: {e}"))
    if verbose:
        print("OCR 后端探测：")
        for name, state, detail in report:
            print(f"  [{state:4s}] {name:24s} {detail[:110]}")
    return ok, report


def get_backend(prefer=None):
    """取第一个可用后端实例；prefer 可指定名字。全部不可用则抛异常。"""
    ok, report = probe(verbose=False)
    if prefer:
        for cls, inst in ok:
            if cls.name == prefer:
                return inst
    if not ok:
        lines = "\n".join(f"  [{s}] {n}: {d}" for n, s, d in report)
        raise RuntimeError("没有可用的 OCR 后端：\n" + lines
                           + "\n请装其一：pip install -U rapidocr onnxruntime"
                           + "（德文用 PP-OCRv6，语种表含 german）")
    return ok[0][1]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ok, _ = probe(verbose=True)
    print(f"\n可用后端 {len(ok)} 个。")
    if ok:
        print("提示：rapidocr>=3.9 的 PP-OCRv6 才明确支持 german；"
              "旧 rapidocr-onnxruntime(1.2.3) 对德文较弱。")
