# -*- coding: utf-8 -*-
"""解析学习通已批阅作业页面（Ctrl+S 保存）为题库 JSON。纯标准库。

用法: python build_plc_quiz.py <作业详情.html> <作业详情_files目录> [-o 题库.json]
支持多套合并: 传多组 <html> <files_dir> 参数即可。
"""
import base64, json, re, os, html as H, sys, argparse

IMG_RE = re.compile(r'src="(?:\./)?([^"]+?)(?:\?.*)?"')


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


def parse_set(setname, src, fdir, start_n):
    h = open(src, encoding="utf-8", errors="ignore").read()
    marks = [m.start() for m in re.finditer(r"marBom60 questionLi", h)]
    blocks = [h[s:(marks[i + 1] if i + 1 < len(marks) else len(h))]
              for i, s in enumerate(marks)]
    blocks = [b for b in blocks if 'id="question' in b]

    qs, missing = [], []
    for idx, b in enumerate(blocks, 1):
        qid = re.search(r'id="question(\d+)"', b)
        stem_m = re.search(r'<span class="qtContent[^>]*>(.*?)</h3>', b, re.S)
        stem_html = stem_m.group(1).rsplit("</span>", 1)[0].strip() if stem_m else ""
        stem_html = re.sub(r"<script.*?</script>|<style.*?</style>", "", stem_html, flags=re.S)

        def rep(m):
            name = m.group(1).split("/")[-1]
            p = os.path.join(fdir, name)
            if os.path.isfile(p):
                return 'src="data:%s;base64,%s"' % (mime_of(p), base64.b64encode(open(p, "rb").read()).decode())
            missing.append((setname, idx, name))
            return m.group(0)

        stem_html = IMG_RE.sub(rep, stem_html)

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
        # 净化：解析只能是自然语言，含 JS/CSS 特征或超长的直接丢弃
        if analysis and (len(analysis) > 500 or re.search(r"function|\{|\}|=>|var |return|<", analysis)):
            analysis = ""

        qs.append({
            "n": start_n + idx, "set": setname, "qn": idx,
            "id": qid.group(1) if qid else setname + str(idx),
            "stem_html": stem_html, "stem": strip_tags(stem_html),
            "options": opts,
            "answer": grab(r'rightAnswerContent[^>]*>(.*?)</span>'),
            "analysis": analysis,
        })
    return qs, missing


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pairs", nargs="+", help="<html> <files_dir> 成对出现，可多组合并")
    ap.add_argument("-o", "--out", default="题库.json")
    args = ap.parse_args()
    if len(args.pairs) % 2:
        sys.exit("参数错误：需要 html 与 files_dir 成对传入")

    questions, n = [], 0
    for i in range(0, len(args.pairs), 2):
        src, fdir = args.pairs[i], args.pairs[i + 1]
        setname = os.path.splitext(os.path.basename(src))[0]
        qs, missing = parse_set(setname, src, fdir, n)
        for q in qs:
            q["n"] = n + q["qn"]
        n += len(qs)
        questions.extend(qs)
        print("%s 题数: %d | 缺图: %s" % (setname, len(qs), missing or "无"))

    json.dump(questions, open(args.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    noans = [q["n"] for q in questions if not q["answer"]]
    print("总题数:", len(questions), "| 无答案:", noans or "无", "| 输出:", args.out)


if __name__ == "__main__":
    main()
