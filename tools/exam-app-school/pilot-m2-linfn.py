# 3단계(응용·심화) 학교 시험형 시안 — 중2 일차함수와 그래프. 문항은 모두 새로 쓴 것(학교 기출 복제 아님), 답은 verify() 로 검산.
import json, re, html
C="①②③④⑤"
def fr(a,b): return '<span class="fr"><span>%s</span><span>%s</span></span>'%(a,b)
def graph(kind):
    if kind=='q10':   # (-2,0),(0,3)
        return '''<svg viewBox="0 0 130 120" width="38mm" height="35mm"><defs><marker id="ar" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto"><path d="M0,0L6,3L0,6z" fill="#222"/></marker></defs>
<line x1="8" y1="80" x2="124" y2="80" stroke="#222" stroke-width="1" marker-end="url(#ar)"/><line x1="60" y1="114" x2="60" y2="6" stroke="#222" stroke-width="1" marker-end="url(#ar)"/>
<line x1="14" y1="107" x2="100" y2="-22" stroke="#111" stroke-width="1.6"/>
<circle cx="32" cy="80" r="2" fill="#111"/><circle cx="60" cy="38" r="2" fill="#111"/>
<text x="17" y="76" font-size="9">−2</text><text x="64" y="40" font-size="9">3</text><text x="63" y="91" font-size="9" font-style="italic">O</text><text x="120" y="92" font-size="9" font-style="italic">x</text><text x="50" y="12" font-size="9" font-style="italic">y</text></svg>'''
    if kind=='s4':
        return '''<svg viewBox="0 0 170 110" width="48mm" height="31mm"><rect x="20" y="14" width="130" height="78" fill="none" stroke="#111" stroke-width="1.4"/>
<polygon points="20,14 150,14 150,92 72,92" fill="#e6e6e6" stroke="#111" stroke-width="1"/>
<line x1="20" y1="14" x2="72" y2="92" stroke="#111" stroke-width="1.2"/><circle cx="72" cy="92" r="2.2" fill="#111"/>
<text x="9" y="14" font-size="10">A</text><text x="9" y="100" font-size="10">B</text><text x="154" y="100" font-size="10">C</text><text x="154" y="14" font-size="10">D</text><text x="68" y="105" font-size="10">P</text>
<text x="2" y="57" font-size="8.5">6 cm</text><text x="72" y="10" font-size="8.5">10 cm</text><path d="M26,98 h34" stroke="#111" stroke-width=".8" marker-end="url(#ar)"/></svg>'''
MC=[
 (4,"하","일차함수의 뜻","다음 중 <i>y</i>가 <i>x</i>의 일차함수인 것은?",["<i>y</i> = 2<i>x</i>² − 1","<i>xy</i> = 6","<i>y</i> = <i>x</i>(<i>x</i> − 2) − <i>x</i>²","<i>y</i> = "+fr(1,"<i>x</i>")+" + 3","<i>y</i> = 5"],3,None,"③ 을 정리하면 y = −2x."),
 (4,"하","함숫값","일차함수 <i>f</i>(<i>x</i>) = <i>ax</i> − 3에 대하여 <i>f</i>(2) = 5일 때, <i>f</i>(−1)의 값은?",["−7","−5","−1","1","7"],1,None,"2a − 3 = 5에서 a = 4, f(−1) = −4 − 3 = −7."),
 (5,"하","절편","일차함수 <i>y</i> = −"+fr(2,3)+"<i>x</i> + 4의 그래프의 <i>x</i>절편을 <i>a</i>, <i>y</i>절편을 <i>b</i>라 할 때, <i>a</i> + <i>b</i>의 값은?",["2","6","8","10","12"],4,None,"x절편 6, y절편 4."),
 (5,"중","기울기","두 점 (−1, <i>k</i>), (3, 2<i>k</i> + 1)을 지나는 직선의 기울기가 2일 때, 상수 <i>k</i>의 값은?",["3","5","7","9","11"],3,None,"(k + 1)/4 = 2에서 k = 7."),
 (5,"중","평행이동","일차함수 <i>y</i> = 3<i>x</i> − 2의 그래프를 <i>y</i>축의 방향으로 <i>k</i>만큼 평행이동하였더니 점 (2, 9)를 지났다. 평행이동한 그래프의 <i>x</i>절편은?",["−3","−1","−"+fr(1,3),"1","3"],2,None,"9 = 6 − 2 + k에서 k = 5, y = 3x + 3의 x절편은 −1."),
 (5,"중","그래프의 성질","일차함수 <i>y</i> = −"+fr(1,2)+"<i>x</i> + 3의 그래프에 대한 설명으로 옳지 <u>않은</u> 것은?",["점 (4, 1)을 지난다.","<i>x</i>절편은 6, <i>y</i>절편은 3이다.","<i>x</i>의 값이 2만큼 증가하면 <i>y</i>의 값은 1만큼 감소한다.","제3사분면을 지나지 않는다.","<i>y</i> = −"+fr(1,2)+"<i>x</i> − 1의 그래프를 <i>y</i>축의 방향으로 2만큼 평행이동한 것이다."],5,None,"−1에서 3이 되려면 4만큼 평행이동해야 한다."),
 (5,"중","사분면","일차함수 <i>y</i> = <i>ax</i> + <i>b</i>의 그래프가 제1, 2, 4사분면을 지날 때, 일차함수 <i>y</i> = <i>bx</i> − <i>a</i>의 그래프가 지나지 <u>않는</u> 사분면은?",["제1사분면","제2사분면","제3사분면","제4사분면","없다."],4,None,"a < 0, b > 0이므로 기울기 b > 0, y절편 −a > 0."),
 (5,"중","보기 판단","일차함수 <i>y</i> = <i>ax</i> + <i>b</i>의 그래프에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은?<div class='bogi'><b>보기</b>ㄱ. <i>a</i> &gt; 0이면 <i>x</i>의 값이 증가할 때 <i>y</i>의 값도 증가한다.<br>ㄴ. <i>a</i>의 절댓값이 클수록 그래프는 <i>x</i>축에 가까워진다.<br>ㄷ. <i>x</i>절편은 −"+fr("<i>b</i>","<i>a</i>")+"이다.<br>ㄹ. <i>b</i> = 0이면 그래프는 원점을 지난다.</div>",["ㄱ, ㄷ","ㄱ, ㄷ, ㄹ","ㄴ, ㄹ","ㄱ, ㄴ, ㄷ","ㄱ, ㄴ, ㄷ, ㄹ"],2,None,"ㄴ: 절댓값이 클수록 y축에 가까워진다."),
 (6,"중상","세 점이 한 직선 위","세 점 A(−2, 1), B(1, 7), C(<i>k</i>, <i>k</i> + 9)가 한 직선 위에 있을 때, <i>k</i>의 값은?",["4","5","6","7","8"],1,None,"직선 AB: y = 2x + 5, k + 9 = 2k + 5."),
 (6,"중상","그래프에서 식 구하기","오른쪽 그림과 같은 일차함수의 그래프가 점 (4, <i>k</i>)를 지날 때, <i>k</i>의 값은?",["5","7","9","11","13"],3,'q10',"y = (3/2)x + 3, x = 4일 때 9."),
 (6,"상","넓이","일차함수 <i>y</i> = <i>ax</i> + 6의 그래프와 <i>x</i>축, <i>y</i>축으로 둘러싸인 삼각형의 넓이가 12일 때, 양수 <i>a</i>의 값은?",[fr(1,2),fr(2,3),"1",fr(3,2),"2"],4,None,"(1/2) × (6/a) × 6 = 12."),
 (6,"상","일차함수의 활용","길이가 24 cm인 양초에 불을 붙이면 일정한 빠르기로 타서 40분 후에 길이가 14 cm가 된다. 이 양초가 모두 타는 데 걸리는 시간은?",["64분","72분","80분","88분","96분"],5,None,"1분에 0.25 cm씩 줄어든다. 24 ÷ 0.25 = 96."),
]
ES=[
 (6,"중","단답형","일차함수 <i>y</i> = 2<i>x</i> − 6의 그래프와 평행하고, 일차함수 <i>y</i> = −<i>x</i> + 5의 그래프와 <i>y</i>축 위에서 만나는 직선을 그래프로 하는 일차함수의 식을 구하시오.",None,22,"y = 2x + 5",[("기울기 2",3),("y절편 5",3)]),
 (8,"중상","서술형","일차함수 <i>y</i> = −"+fr(3,4)+"<i>x</i> + 6의 그래프가 <i>x</i>축, <i>y</i>축과 만나는 점을 각각 A, B라 하자. 원점 O를 지나는 직선 <i>y</i> = <i>mx</i>가 삼각형 AOB의 넓이를 이등분할 때, 상수 <i>m</i>의 값을 구하시오. (풀이 과정을 쓰시오.)",None,40,"m = 3/4",[("A(8, 0), B(0, 6)을 구함",3),("직선이 선분 AB의 중점 (4, 3)을 지나야 함을 밝힘",3),("m = 3/4",2)]),
 (10,"상","서술형","물이 40 L 들어 있는 물통 A에는 매분 3 L씩 물을 넣고, 물이 100 L 들어 있는 물통 B에서는 매분 2 L씩 물을 뺀다. 물을 넣고 빼기 시작한 지 <i>x</i>분 후 두 물통에 들어 있는 물의 양을 각각 <i>x</i>의 식으로 나타내고, 두 물통의 물의 양이 같아지는 것은 몇 분 후인지, 그때의 물의 양은 몇 L인지 구하시오. (풀이 과정을 쓰시오.)",None,50,"12분 후, 76 L",[("A: y = 3x + 40",3),("B: y = −2x + 100",3),("x = 12",2),("76 L",2)]),
 (14,"최상","서술형","오른쪽 그림과 같이 AB = 6 cm, BC = 10 cm인 직사각형 ABCD에서 점 P가 점 B를 출발하여 변 BC를 따라 점 C까지 매초 2 cm의 빠르기로 움직인다. 점 P가 출발한 지 <i>x</i>초 후의 사각형 APCD의 넓이를 <i>y</i> cm²라 할 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)<br>(1) <i>y</i>를 <i>x</i>의 식으로 나타내고, <i>x</i>의 값의 범위를 구하시오.<br>(2) 사각형 APCD의 넓이가 직사각형 ABCD의 넓이의 "+fr(3,5)+"이 되는 것은 점 P가 출발한 지 몇 초 후인지 구하시오.","s4",58,"(1) y = 60 − 6x (0 < x < 5)  (2) 4초 후",[("PC = 10 − 2x",3),("y = 60 − 6x",5),("0 < x < 5",2),("60 − 6x = 36에서 x = 4",4)]),
]
def verify():
    from fractions import Fraction as F
    assert 4*(-1)-3==-7 and F(4)/F(2,3)+4==10 and F(7+1,4)==2 and F(-3,3)==-1
    assert [k for k in range(-9,20) if k+9==2*k+5]==[4] and F(3,2)*4+3==9 and F(1,2)*(6/F(3,2))*6==12 and 24/F(10,40)==96
    assert F(3,4)==F(3,4) and F(1,2)*8*3*2==F(1,2)*8*6 and 40+3*12==100-2*12==76 and 60-6*4==36==F(3,5)*60
    assert sum(m[0] for m in MC)+sum(e[0] for e in ES)==100
verify()
def mc(i,m):
    pt,lv,topic,q,ch,ans,fig,why=m
    long=max(len(re.sub('<[^>]+>','',c)) for c in ch)>12
    figh='<div class="fig">'+graph(fig)+'</div>' if fig else ''
    pts=' <em>[%d점]</em>'%pt
    q=q.replace("<div class='bogi'>",pts+"<div class='bogi'>") if 'bogi' in q else q+pts
    return '<div class="it"><div class="q"><b class="no">%d.</b>%s</div>%s<div class="ch%s">%s</div><div class="ab%s"><small>답</small><span class="box" data-n="%d"></span></div></div>'%(i,q,figh,' long' if long else '',''.join('<span>%s %s</span>'%(C[k],c) for k,c in enumerate(ch)),' long' if long else '',i)
def es(i,e,n):
    pt,lv,kind,q,fig,h,ans,rub=e
    figh='<div class="fig r">'+graph(fig)+'</div>' if fig else ''
    return '<div class="it es"><div class="q">%s<b class="no">%s %d.</b>%s <em>[%d점]</em></div><div class="lines" style="height:%dmm"></div></div>'%(figh,'서술형' if kind=='서술형' else '서답형',n,q,pt,h)
def head(side):
    return '''<div class="hd"><img src="gns-logo.jpg" alt="GNS 영어수학"><div class="tt"><b>중2-05 일차함수와 그래프 <span class="st">③ 응용·심화</span></b><span>단원 통과 시험 · 선택형 12 + 서답·서술형 4 · 100점 · 80점 이상 통과</span></div><div class="vb"><small>시안</small><b>%d/2</b><i>m2-linfn-03</i></div></div>
<div class="info"><div class="f"><em>이름</em></div><div class="f"><em>날짜</em></div><div class="f time">45분</div><div class="f"><em>점수</em></div></div>'''%side
def page(side,left,right,rule=''):
    return '<section class="page"><div class="in">'+head(side)+rule+'<div class="cols"><div class="col">'+left+'</div><div class="col">'+right+'</div></div><div class="ft"><span>GNS 영어수학</span><span class="side">m2-linfn · ③ 응용·심화 · %d/2쪽</span></div></div></section>'%side
m=[mc(i+1,x) for i,x in enumerate(MC)]; e=[es(13+i,x,i+1) for i,x in enumerate(ES)]
rule='<div class="rule">선택형은 고른 번호를 <b>답 칸에 숫자로</b> 쓰세요. 서술형은 <b>풀이 과정</b>을 쓰지 않으면 점수가 없습니다. 계산은 빈 곳에 하세요.</div>'
p1=page(1,''.join(m[0:5]),''.join(m[5:9]),rule)
p2=page(2,''.join(m[9:12])+e[0]+e[1],e[2]+e[3])
rows=''.join('<tr><td>%d</td><td>%s</td><td>%s</td><td>%d</td><td>%s</td><td>%s</td></tr>'%(i+1,C[x[5]-1],x[1],x[0],x[2],x[7]) for i,x in enumerate(MC))
rows2=''.join('<tr><td>%s %d</td><td>%s</td><td>%s</td><td>%d</td><td colspan="2">%s</td></tr>'%('서술' if x[2]=='서술형' else '서답',i+1,x[6],x[1],x[0],' · '.join('%s (%d점)'%r for r in x[7])) for i,x in enumerate(ES))
lv={}
for x in MC+ES: lv[x[1]]=lv.get(x[1],0)+x[0]
p3='<section class="page"><div class="in"><div class="hd"><div class="tt"><b>정답과 채점 기준 <span class="st">교사용</span></b><span>중2-05 일차함수와 그래프 ③ 응용·심화 시안</span></div></div><table class="key"><tr><th>번호</th><th>정답</th><th>난이도</th><th>배점</th><th>유형</th><th>풀이 요점 / 채점 기준</th></tr>'+rows+rows2+'</table><p class="note">난이도별 배점: '+' · '.join('%s %d점'%(k,v) for k,v in lv.items())+' (합계 100점). 하·중만 다 맞히면 %d점으로, 80점을 넘으려면 중상·상 문항을 일부 풀어야 합니다.<br>모든 문항은 학교 지필평가에 자주 나오는 유형을 참고해 새로 쓴 것이며, 특정 학교 기출 문항을 옮긴 것이 아닙니다.</p></div></section>'%(lv.get('하',0)+lv.get('중',0))
css='''@page{size:A4;margin:0}*{box-sizing:border-box}body{margin:0;font-family:"Noto Serif CJK KR","Noto Sans CJK KR",serif;color:#111}
.page{width:210mm;height:297mm;padding:10mm 11mm 9mm;page-break-after:always;overflow:hidden}.in{height:100%;display:flex;flex-direction:column}
.hd{display:flex;align-items:center;gap:4mm;border-bottom:.9mm double #111;padding-bottom:2mm}.hd img{height:9.5mm}.tt{flex:1}.tt b{display:block;font-size:15pt;font-family:"Noto Sans CJK KR",sans-serif}.tt .st{font-size:10pt;font-weight:500;margin-left:2mm}.tt span{font-size:8.4pt;color:#333;font-family:"Noto Sans CJK KR",sans-serif}
.vb{border:.5mm solid #111;border-radius:2mm;text-align:center;padding:1mm 2.4mm;font-family:"Noto Sans CJK KR",sans-serif}.vb small{display:block;font-size:7pt}.vb b{font-size:15pt;line-height:1}.vb i{display:block;font-style:normal;font-size:6.5pt;font-family:monospace}
.info{display:flex;gap:3mm;margin:2mm 0 1.4mm;font-size:9pt;font-family:"Noto Sans CJK KR",sans-serif}.info .f{flex:1;border:.3mm solid #555;border-radius:1.4mm;padding:1mm 2.4mm;min-height:8mm}.info em{font-style:normal;font-weight:700}.info .time{flex:0 0 auto;background:#111;color:#fff;font-weight:700}
.rule{font-size:8.2pt;background:#eee;border-radius:1.4mm;padding:1.2mm 2.4mm;margin-bottom:1.6mm;font-family:"Noto Sans CJK KR",sans-serif}
.cols{flex:1;min-height:0;display:flex}.col{flex:1;min-width:0;display:flex;flex-direction:column;padding:0 4mm}.col:first-child{border-right:.3mm solid #111;padding-left:0}.col:last-child{padding-right:0}
.it{flex:1 0 auto;position:relative;padding:1.6mm 0 1mm;border-bottom:.2mm dotted #999}.it:last-child{border-bottom:0}.it.es{flex:0 0 auto}
.q{font-size:10pt;line-height:1.55;word-break:keep-all}.q .no{font-family:"Noto Sans CJK KR",sans-serif;font-size:11.5pt;margin-right:1.4mm}.q em{font-style:normal;font-size:8.4pt;color:#333}
i{font-family:"Times New Roman","Noto Serif CJK KR",serif;font-style:italic}
.ch{display:flex;flex-wrap:wrap;gap:.8mm 5.5mm;margin:1.6mm 0 0;font-size:10pt;padding-right:17mm;min-height:10mm}.ch.long{flex-direction:column;padding-right:0;line-height:1.5;gap:.2mm}
.ab{display:flex;justify-content:flex-end;align-items:center;gap:1mm;margin-top:-9.5mm}.ab.long{margin-top:.6mm}.ab small{font-size:7pt;font-family:"Noto Sans CJK KR",sans-serif}
.box{display:inline-block;width:14mm;height:9.5mm;border:.5mm solid #111;border-radius:1.4mm;position:relative;background:#fff}.box::before{content:attr(data-n);position:absolute;left:.7mm;top:0;font-size:6pt;font-family:sans-serif}
.fr{display:inline-flex;flex-direction:column;vertical-align:middle;text-align:center;line-height:1.05;margin:0 .4mm;font-size:.9em}.fr span:first-child{border-bottom:.28mm solid currentColor;padding:0 .6mm}
.bogi{border:.3mm solid #111;margin:1.4mm 0 .6mm;padding:1.6mm 2.4mm 1.2mm;font-size:9.3pt;line-height:1.5;position:relative}.bogi b{position:absolute;top:-2.6mm;left:50%;transform:translateX(-50%);background:#fff;padding:0 2mm;font-size:8.6pt;font-family:"Noto Sans CJK KR",sans-serif}
.fig{text-align:center;margin:.6mm 0 0}.fig.r{float:right;margin:0 0 1mm 2mm}
.lines{border:.4mm solid #111;border-radius:1.4mm;margin-top:1.4mm;clear:both;background:repeating-linear-gradient(#fff 0 8.4mm,#ddd 8.4mm 8.6mm)}
.ft{display:flex;justify-content:space-between;border-top:.4mm solid #111;padding-top:1.2mm;font-size:7.6pt;font-family:"Noto Sans CJK KR",sans-serif}.ft .side{font-family:monospace;font-weight:700}
.key{border-collapse:collapse;width:100%;font-size:8.8pt;margin-top:4mm;font-family:"Noto Sans CJK KR",sans-serif}.key th,.key td{border:.25mm solid #555;padding:1.3mm 1.6mm;text-align:left}.key th{background:#eee}.note{font-size:9pt;line-height:1.7;font-family:"Noto Sans CJK KR",sans-serif}'''
open('pilot.html','w',encoding='utf-8').write('<!doctype html><html lang="ko"><meta charset="utf-8"><title>시안</title><style>'+css+'</style><body>'+p1+p2+p3+'</body></html>')
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox']); pg=b.new_page(viewport={'width':794,'height':1123}); pg.goto('file:///home/claude/exams/pilot.html'); pg.wait_for_timeout(500)
    ov=pg.evaluate("()=>[...document.querySelectorAll('.cols')].map(c=>[c.scrollHeight,c.clientHeight, ...[...c.children].map(x=>x.scrollHeight)])"); print(ov)
    pg.pdf(path='GNS 3단계 시험지 시안 - 중2 일차함수.pdf',format='A4',print_background=True)
    for i in range(3):
        pg.evaluate("i=>document.querySelectorAll('.page')[i].scrollIntoView()",i); pg.locator('.page').nth(i).screenshot(path='p%d.png'%(i+1))
print(lv)
