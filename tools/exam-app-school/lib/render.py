# -*- coding: utf-8 -*-
"""③ 응용·심화 시험지 → HTML/PDF (검수용). 사이트 인쇄 화면과 같은 표기 규칙(rich)을 쓴다."""
import re, html, os, base64
CIRC = "①②③④⑤"
_LOGO = None
ROMAN = {"sin", "cos", "tan", "log", "lim", "ln", "max", "min", "cm", "km", "mm", "kg", "mL", "dx", "dy"}
UNITS = {"m", "g", "cm", "km", "mm", "kg", "L", "t", "a"}
def logo():
    global _LOGO
    if _LOGO is None:
        p = os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "gns-logo.jpg")
        _LOGO = "data:image/jpeg;base64," + base64.b64encode(open(p, "rb").read()).decode() if os.path.exists(p) else ""
    return _LOGO
def rich(s):
    s = html.escape(str(s), quote=False)
    s = re.sub(r"\[\[(.+?)/(.+?)\]\]", r'<span class="fr"><span>\1</span><span>\2</span></span>', s)
    s = re.sub(r"√\{(.+?)\}", r'<span class="sq">√<span>\1</span></span>', s)
    s = re.sub(r"\^\(([^)]+)\)", r"<sup>\1</sup>", s)
    s = re.sub(r"\^(-?[0-9a-z]+)", r"<sup>\1</sup>", s)
    s = re.sub(r"(^|[^\w>])-(?=[\d\[a-z(<√])", r"\1−", s)
    s = s.replace(" - ", " − ").replace("\n", "<br>")
    def ital(m):   # 변수는 기울임. 단위(숫자 뒤 cm·m·kg…)와 함수 이름(sin·log…)은 그대로
        w = m.group(0); pre = s[max(0, m.start() - 2):m.start()]
        if w in ROMAN or len(w) > 3: return w
        if w in UNITS and re.search(r"\d\s?$", pre): return w
        return "<i>%s</i>" % w
    s = re.sub(r"(?<![A-Za-z&</])[a-zα-ω]+(?![A-Za-z;>])", ital, s)
    s = s.replace("&lt;보기&gt;", '<span style="white-space:nowrap">&lt;보기&gt;</span>')
    return s
CSS = '''@page{size:A4;margin:0}*{box-sizing:border-box}body{margin:0;font-family:"Noto Serif CJK KR","Noto Sans CJK KR",serif;color:#111}
.page{width:210mm;height:297mm;padding:10mm 11mm 9mm;page-break-after:always;overflow:hidden}.in{height:100%;display:flex;flex-direction:column}
.hd{display:flex;align-items:center;gap:4mm;border-bottom:.9mm double #111;padding-bottom:2mm}.hd img{height:9.5mm}.tt{flex:1}.tt b{display:block;font-size:15pt;font-family:"Noto Sans CJK KR",sans-serif}.tt .st{font-size:10pt;font-weight:500;margin-left:2mm}.tt span{font-size:8.4pt;color:#333;font-family:"Noto Sans CJK KR",sans-serif}
.vb{border:.5mm solid #111;border-radius:2mm;text-align:center;padding:1mm 2.4mm;font-family:"Noto Sans CJK KR",sans-serif}.vb small{display:block;font-size:7pt}.vb b{font-size:13pt;line-height:1.1;display:block}.vb i{display:block;font-style:normal;font-size:6.5pt;font-family:monospace}
.info{display:flex;gap:3mm;margin:2mm 0 1.4mm;font-size:9pt;font-family:"Noto Sans CJK KR",sans-serif}.info .f{flex:1;border:.3mm solid #555;border-radius:1.4mm;padding:1mm 2.4mm;min-height:8mm}.info em{font-style:normal;font-weight:700}.info .time{flex:0 0 auto;background:#111;color:#fff;font-weight:700}
.rule{font-size:8.2pt;background:#eee;border-radius:1.4mm;padding:1.2mm 2.4mm;margin-bottom:1.6mm;font-family:"Noto Sans CJK KR",sans-serif}
.cols{flex:1;min-height:0;display:flex}.col{flex:1;min-width:0;display:flex;flex-direction:column;padding:0 4mm}.col:first-child{border-right:.3mm solid #111;padding-left:0}.col:last-child{padding-right:0}
.it{flex:1 0 auto;position:relative;padding:1.6mm 0 1mm;border-bottom:.2mm dotted #999}.it:last-child{border-bottom:0}.it.es{flex:0 0 auto}
.q{font-size:10pt;line-height:1.55;word-break:keep-all}.q .no{font-family:"Noto Sans CJK KR",sans-serif;font-size:11.5pt;margin-right:1.4mm}.q em{font-style:normal;font-size:8.4pt;color:#333}
i{font-family:"Times New Roman","Noto Serif CJK KR",serif;font-style:italic}
.ch{display:flex;flex-wrap:wrap;gap:.8mm 5.5mm;margin:1.6mm 0 0;font-size:10pt;padding-right:17mm;min-height:10mm}.ch.long{flex-direction:column;padding-right:0;line-height:1.5;gap:.2mm}
.ab{display:flex;justify-content:flex-end;align-items:center;gap:1mm;margin-top:-9.5mm}.ab.long{margin-top:.6mm}.ab small{font-size:7pt;font-family:"Noto Sans CJK KR",sans-serif}
.box{display:inline-block;width:14mm;height:9.5mm;border:.5mm solid #111;border-radius:1.4mm;position:relative;background:#fff}.box.w{width:38mm}.box::before{content:attr(data-n);position:absolute;left:.7mm;top:0;font-size:6pt;font-family:sans-serif}
.fr{display:inline-flex;flex-direction:column;vertical-align:middle;text-align:center;line-height:1.05;margin:0 .4mm;font-size:.9em}.fr span:first-child{border-bottom:.28mm solid currentColor;padding:0 .6mm}
.sq span{border-top:.28mm solid currentColor;padding:0 .4mm}sup{font-size:.7em;line-height:0}
.bogi{border:.3mm solid #111;margin:2.4mm 0 .6mm;padding:1.8mm 2.4mm 1.2mm;font-size:9.3pt;line-height:1.5;position:relative}.bogi b{position:absolute;top:-2.6mm;left:50%;transform:translateX(-50%);background:#fff;padding:0 2mm;font-size:8.6pt;font-family:"Noto Sans CJK KR",sans-serif}
.tb{border-collapse:collapse;margin:1.6mm auto .6mm;font-size:9pt}.tb td,.tb th{border:.25mm solid #111;padding:.8mm 2.2mm;text-align:center;font-weight:400}.tb th{background:#eee}
.fig{text-align:center;margin:.6mm 0 0}.fig svg{max-width:100%}
.lines{border:.4mm solid #111;border-radius:1.4mm;margin-top:1.4mm;clear:both;background:repeating-linear-gradient(#fff 0 8.4mm,#ddd 8.4mm 8.6mm)}
.ft{display:flex;justify-content:space-between;border-top:.4mm solid #111;padding-top:1.2mm;font-size:7.6pt;font-family:"Noto Sans CJK KR",sans-serif}.ft .side{font-family:monospace;font-weight:700}
.key{border-collapse:collapse;width:100%;font-size:8pt;margin-top:3mm;font-family:"Noto Sans CJK KR",sans-serif}.key th,.key td{border:.25mm solid #555;padding:1mm 1.4mm;text-align:left;vertical-align:top}.key th{background:#eee}.note{font-size:8.6pt;line-height:1.6;font-family:"Noto Sans CJK KR",sans-serif}'''
def extras(it):
    h = ""
    if it.get("table"):
        t = it["table"]; h += '<table class="tb">' + ("<tr>" + "".join("<th>%s</th>" % rich(c) for c in t["head"]) + "</tr>" if t.get("head") else "") + "".join("<tr>" + "".join("<td>%s</td>" % rich(c) for c in row) + "</tr>" for row in t["rows"]) + "</table>"
    if it.get("box"):
        b = it["box"]; h += '<div class="bogi">' + ("<b>%s</b>" % html.escape(b["title"]) if b.get("title") else "") + "<br>".join(rich(l) for l in b["lines"]) + "</div>"
    if it.get("figure"): h += '<div class="fig">' + it["figure"] + "</div>"
    return h
def item(it, sub):
    pts = ' <em>[%s점]</em>' % it["points"]
    if it["type"] == "mc":
        long = max(len(re.sub(r"\[\[|\]\]|√\{|\}", "", c)) for c in it["choices"]) > 11
        return '<div class="it"><div class="q"><b class="no">%d.</b>%s%s</div>%s<div class="ch%s">%s</div><div class="ab%s"><small>답</small><span class="box" data-n="%d"></span></div></div>' % (it["no"], rich(it["prompt"]), pts, extras(it), " long" if long else "", "".join("<span>%s %s</span>" % (CIRC[k], rich(c)) for k, c in enumerate(it["choices"])), " long" if long else "", it["no"])
    if it["type"] == "short":
        return '<div class="it es"><div class="q"><b class="no">서답형 %d.</b>%s%s</div>%s<div class="ab long"><small>답%s</small><span class="box w" data-n="%d"></span></div></div>' % (sub, rich(it["prompt"]), pts, extras(it), (" (" + html.escape(it["unit"]) + ")") if it.get("unit") else "", it["no"])
    return '<div class="it es"><div class="q"><b class="no">서술형 %d.</b>%s%s</div>%s<div class="lines" style="height:%dmm"></div></div>' % (sub, rich(it["prompt"]), pts, extras(it), it.get("h", 44))
def sheet_html(sh, key=None):
    its = [it for pg in sh["pages"] for pt in pg["parts"] for it in pt["items"]]
    def head(side):
        return ('<div class="hd"><img src="%s" alt="GNS 영어수학"><div class="tt"><b>%s %s <span class="st">③ 응용·심화</span></b><span>단원 통과 시험 · 선택형 12 + 서답·서술형 4 · 100점 · %d점 이상 통과</span></div><div class="vb"><small>③ 응용·심화</small><b>제 %02d회</b><i>%s</i></div></div>'
                '<div class="info"><div class="f"><em>이름</em></div><div class="f"><em>날짜</em></div><div class="f time">%d분</div><div class="f"><em>점수</em></div></div>') % (logo(), html.escape(sh["tag"]), html.escape(sh["title"]), sh.get("pass", 80), sh["version"], sh["code"], sh["minutes"])
    def page(side, left, right, rule=""):
        return '<section class="page" data-code="%s" data-side="%d"><div class="in">%s%s<div class="cols"><div class="col">%s</div><div class="col">%s</div></div><div class="ft"><span>GNS 영어수학</span><span class="side">%s · %d/2쪽</span></div></div></section>' % (sh["code"], side, head(side), rule, left, right, sh["code"], side)
    n = 0; h = []
    for it in its:
        if it["type"] != "mc": n += 1
        h.append(item(it, n))
    rule = '<div class="rule">선택형은 고른 번호를 <b>답 칸에 숫자로</b> 쓰세요. 서술형은 <b>풀이 과정</b>을 쓰지 않으면 점수가 없습니다. 계산은 빈 곳에 하세요.</div>'
    out = page(1, "".join(h[0:5]), "".join(h[5:9]), rule) + page(2, "".join(h[9:14]), "".join(h[14:16]))
    if key:
        ks = [it for pg in key["pages"] for pt in pg["parts"] for it in pt["items"]]
        def ans(it):
            if it["type"] == "mc": return CIRC[int(it["answer"]) - 1]
            return rich(it["answer"]) + ((" / " + " / ".join(rich(a) for a in it.get("accept", []))) if it.get("accept") else "")
        def note(it):
            if it["type"] == "essay": return rich(it["model"]) + "<br>" + " · ".join("%s (%s점)" % (rich(r["text"]), r["points"]) for r in it["rubric"])
            return rich(it.get("why", ""))
        rows = "".join("<tr><td>%d</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % (it["no"], ans(it), it["level"], it["points"], html.escape(it["topic"]), note(it)) for it in ks)
        out += '<section class="page"><div class="in"><div class="hd"><div class="tt"><b>정답과 채점 기준 <span class="st">교사용 · %s</span></b></div></div><table class="key"><tr><th>번호</th><th>정답</th><th>난이도</th><th>배점</th><th>유형</th><th>풀이 요점 / 채점 기준</th></tr>%s</table></div></section>' % (sh["code"], rows)
    return out
def doc(body): return '<!doctype html><html lang="ko"><meta charset="utf-8"><style>' + CSS + "</style><body>" + body + "</body></html>"
def to_pdf(pairs, path, with_key=True):
    """pairs = [(sheet, key)] → PDF. 넘치는 쪽이 있으면 [(code, side, 넘친 px)] 를 돌려준다."""
    from playwright.sync_api import sync_playwright
    hp = path.replace(".pdf", ".html")
    open(hp, "w", encoding="utf-8").write(doc("".join(sheet_html(s, k if with_key else None) for s, k in pairs)))
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--no-sandbox"]); pg = b.new_page(viewport={"width": 794, "height": 1123}); pg.goto("file://" + os.path.abspath(hp)); pg.wait_for_timeout(300)
        over = pg.evaluate("()=>[...document.querySelectorAll('.page[data-code]')].flatMap(s=>[...s.querySelectorAll('.col')].map((c,i)=>[s.dataset.code,+s.dataset.side,i+1,c.scrollHeight-c.clientHeight])).filter(x=>x[3]>2)")
        pg.pdf(path=path, format="A4", print_background=True); b.close()
    return over
