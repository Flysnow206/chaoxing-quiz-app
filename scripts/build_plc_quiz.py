# -*- coding: utf-8 -*-
"""解析学习通已批阅作业页面（Ctrl+S 保存）为题库 JSON。纯标准库。

支持两种页面格式：
1. 作业详情视图（questionLi 块）：单选/多选/判断/简答/填空/代码分析/程序分析/计算
2. 搜索结果视图（mark_name + hidden input，自动识别）：单选/判断/填空/计算

用法: python build_plc_quiz.py <作业.html> <files目录> [...] [-s 科目名] [-o 题库.json]
html 与 files 目录成对传入，可多组合并；-s 指定科目名（默认取文件名）。
"""
import base64, json, re, os, html as H, sys, argparse

IMG_RE = re.compile(r'src="(?:\./)?([^"]+?)(?:\?.*)?"')

# 每套页面的格式自动识别：优先按块特征判断
SHORT_LABELS = ["简答题", "填空题", "代码分析题", "程序分析题", "计算题", "名词解释"]


def mime_of(path):
    b = open(path, "rb").read(12)
    if b.startswith(b"\x89PNG"): return "image/png"
    if b.startswith(b"\xff\xd8"): return "image/jpeg"
    if b.startswith(b"GIF8"): return "image/gif"
    if b[:4] == b"RIFF" and b[8:12] == b"WEBP": return "image/webp"
    return "image/jpeg"


def strip_tags(s):
    s = re.sub(r"<br\s*/?>", "\n", s)
    s = re.sub(r"</p>\s*<p[^>]*>", "\n", s)
    s = re.sub(r"<[^>]+>", "", s)
    return H.unescape(s).strip()


def detect_type(b):
    head = b[:600]
    if "(多选题)" in head or "（多选题）" in head: return "multi"
    if "(判断题)" in head or "（判断题）" in head: return "judge"
    for t in SHORT_LABELS:
        if "(%s)" % t in head or "（%s）" % t in head:
            return "short"
    return "single"


def type_label(b):
    head = b[:600]
    for t in SHORT_LABELS:
        if "(%s)" % t in head or "（%s）" % t in head:
            return t[:-1]
    return "简答"


def normalize_answer(qtype, ans, opts):
    ans = ans.strip()
    if qtype == "multi":
        return "".join(sorted(set(re.findall(r"[A-J]", ans))))
    if qtype == "judge" and ans not in opts:
        for k, v in opts.items():   # 判断题答案常为文字「对/错」，映射回选项字母
            if v.strip() == ans:
                return k
    return ans


def embed_images(stem_html, fdir, setname, idx, missing):
    def rep(m):
        name = m.group(1).split("/")[-1]
        p = os.path.join(fdir, name)
        if os.path.isfile(p):
            return 'src="data:%s;base64,%s"' % (mime_of(p), base64.b64encode(open(p, "rb").read()).decode())
        missing.append((setname, idx, name))
        return m.group(0)
    return IMG_RE.sub(rep, stem_html)


def parse_set(setname, subject, src, fdir, start_n):
    h = open(src, encoding="utf-8", errors="ignore").read()
    marks = [m.start() for m in re.finditer(r"marBom60 questionLi", h)]
    blocks = [h[s:(marks[i + 1] if i + 1 < len(marks) else len(h))] for i, s in enumerate(marks)]
    blocks = [b for b in blocks if 'id="question' in b]

    qs, missing = [], []
    for idx, b in enumerate(blocks, 1):
        qid = re.search(r'id="question(\d+)"', b)
        qtype = detect_type(b)
        stem_m = re.search(r'<span class="qtContent[^>]*>(.*?)</h3>', b, re.S)
        stem_html = stem_m.group(1).rsplit("</span>", 1)[0].strip() if stem_m else ""
        stem_html = re.sub(r"<script.*?</script>|<style.*?</style>", "", stem_html, flags=re.S)
        stem_html = embed_images(stem_html, fdir, setname, idx, missing)

        opts = {}
        ul_m = re.search(r'<ul class="mark_letter[^>]*>(.*?)</ul>', b, re.S)
        if ul_m:
            for li in re.findall(r"<li[^>]*>(.*?)</li>", ul_m.group(1), re.S):
                m = re.match(r"([A-J])[.、．]\s*(.*)", strip_tags(li.strip()), re.S)
                if m:
                    opts[m.group(1)] = m.group(2).strip()

        def grab(pat):
            m = re.search(pat, b, re.S)
            return strip_tags(m.group(1)) if m else ""

        am = re.search(r'答案解析[:：]?\s*(.*?)</(?:div|p)>', b, re.S)
        analysis = strip_tags(am.group(1)) if am else ""
        if analysis and qtype != "short" and (len(analysis) > 500 or re.search(r"function|\{|\}|=>|var |return|<", analysis)):
            analysis = ""

        qs.append({
            "n": start_n + idx, "subject": subject, "set": setname, "qn": idx,
            "id": qid.group(1) if qid else setname + str(idx),
            "type": qtype,
            "tlab": type_label(b) if qtype == "short" else "",
            "stem_html": stem_html, "stem": strip_tags(stem_html),
            "options": opts,
            "answer": normalize_answer(qtype, grab(r'rightAnswerContent[^>]*>(.*?)</span>'), opts),
            "analysis": analysis,
        })
    return qs, missing


def parse_set_special(setname, subject, src, fdir, start_n):
    """搜索结果视图格式：题干在 mark_name h3，答案在 hidden input，参考答案在 textarea。"""
    h = open(src, encoding="utf-8", errors="ignore").read()
    marks = [m.start() for m in re.finditer(r'class="mark_name', h)]
    blocks = [h[s:(marks[i + 1] if i + 1 < len(marks) else len(h))] for i, s in enumerate(marks)]

    qs, missing = [], []
    for idx, b in enumerate(blocks, 1):
        qid = re.search(r'id="answertype(\d+)"[^>]*value="(\d+)"', b)
        qnum, atype = (qid.group(1), qid.group(2)) if qid else ("", "0")

        stem_m = re.search(r'(?:<h3[^>]*>)?class="mark_name[^"]*"[^>]*>(.*?)</h3>', b, re.S)
        stem_html = stem_m.group(1) if stem_m else ""
        stem_html = re.sub(r'<span class="colorShallow[^>]*>\([^)]+\)</span>', "", stem_html)
        stem_html = re.sub(r"^\s*\d+\.\s*", "", H.unescape(re.sub(r"<[^>]+>", "", stem_html))).strip()
        stem_html = embed_images(stem_html, fdir, setname, idx, missing)

        ans_m = re.search(r'id="answer\d+"[^>]*value="([^"]*)"', b)
        raw_ans = H.unescape(ans_m.group(1)).strip() if ans_m else ""

        opts, qtype, tlab = {}, "short", ""
        if atype == "0":  # 单选
            qtype = "single"
            for m in re.finditer(r'data="([A-J])" class="choice\d+[^"]*"[^>]*>[A-J]</span>\s*<div[^>]*class="fl answer_p"[^>]*>(.*?)</div>', b, re.S):
                opts[m.group(1)] = strip_tags(m.group(2)).strip()
        elif atype == "3":  # 判断
            qtype = "judge"
            opts = {"A": "对", "B": "错"}
            raw_ans = {"true": "A", "false": "B"}.get(raw_ans.lower(), raw_ans)
        else:  # 填空/计算 → 浏览卡，参考答案在 textarea（转义 HTML）
            lab = re.search(r'<span class="colorShallow"[^>]*>\(([^)]+题)\)</span>', b)
            tlab = lab.group(1)[:-1] if lab else "简答"
            refs = []
            for tm in re.finditer(r"<textarea[^>]*>(.*?)</textarea>", b, re.S):
                t = strip_tags(H.unescape(tm.group(1)))
                if t and "UEDITOR" not in t:
                    refs.append(t)
            raw_ans = "；".join(refs)

        qs.append({
            "n": start_n + idx, "subject": subject, "set": setname, "qn": idx,
            "id": qnum or setname + str(idx),
            "type": qtype,
            "tlab": tlab,
            "stem_html": stem_html, "stem": strip_tags(stem_html),
            "options": opts,
            "answer": raw_ans,
            "analysis": "",
        })
    return qs, missing


def looks_special(h):
    """页面特征判断：搜索结果视图（无 questionLi 块，有 answertype input）。"""
    return 'id="answertype' in h and "marBom60 questionLi" not in h


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pairs", nargs="+", help="<html> <files_dir> 成对出现，可多组合并")
    ap.add_argument("-s", "--subject", default=None, help="科目名（默认取各文件名）")
    ap.add_argument("-o", "--out", default="题库.json")
    args = ap.parse_args()
    if len(args.pairs) % 2:
        sys.exit("参数错误：需要 html 与 files_dir 成对传入")

    questions, n = [], 0
    for i in range(0, len(args.pairs), 2):
        src, fdir = args.pairs[i], args.pairs[i + 1]
        setname = os.path.splitext(os.path.basename(src))[0]
        subject = args.subject or setname
        fmt = "special" if looks_special(open(src, encoding="utf-8", errors="ignore").read()) else "normal"
        parser = parse_set_special if fmt == "special" else parse_set
        qs, missing = parser(setname, subject, src, fdir, n)
        n += len(qs)
        questions.extend(qs)
        print("%s [%s] 题数: %d | 缺图: %s" % (setname, fmt, len(qs), missing or "无"))

    json.dump(questions, open(args.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    noans = [q["n"] for q in questions if not q["answer"]]
    print("总题数:", len(questions), "| 无答案:", noans or "无", "| 输出:", args.out)


if __name__ == "__main__":
    main()
