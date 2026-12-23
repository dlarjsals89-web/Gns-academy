/* GNS 개념 퀴즈 (예습용) — 진도표 단원 카드에서 연다. 학생 앱(진도표 탭)에서도 그대로 동작.
   · 문제: data/quiz/<단원id>.json  { unit, title, concepts:[{id,title,body}], pool:[{q,type:'mc'|'ox',choices?,answer,concept,why}] }
   · 한 번에 5문제(문제 은행에서 무작위), 5개 모두 맞히면 '📖 개념 예습' 도장 — 코인 없음, 시험 통과와는 별개
   · 모르면 문제마다 '📖 개념 설명 보기'를 눌러 그 문제와 이어진 개념 카드를 본다
   · 도장은 이 기기에만 저장 (localStorage gns-quiz-stamps-v1)  */
(function () {
  'use strict';
  var KEY = 'gns-quiz-stamps-v1', N = 5, PASS = 5;
  var cache = {};
  function load() { try { return JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch (e) { return {}; } }
  function save(o) { try { localStorage.setItem(KEY, JSON.stringify(o)); } catch (e) { } }
  function k(sid, uid) { return (sid || 'guest') + '|' + uid; }
  function stamp(sid, uid) { return load()[k(sid, uid)] || null; }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  /* 간단한 수식 표기: ^2 → 위첨자, sqrt(x) → √x, a/b 는 그대로 */
  /* sqrt( … ) 는 괄호 짝을 맞춰서 √ 로 (안쪽에 괄호·sqrt 가 또 있어도) */
  function roots(t) {
    var out = '', i = 0, k;
    while ((k = t.indexOf('sqrt(', i)) >= 0) {
      var d = 0, j = k + 4, end = -1;
      for (; j < t.length; j++) { if (t[j] === '(') d++; else if (t[j] === ')') { d--; if (d === 0) { end = j; break; } } }
      if (end < 0) break;
      out += t.slice(i, k) + '√<span style="border-top:1.5px solid currentColor;padding:0 1px">' + roots(t.slice(k + 5, end)) + '</span>';
      i = end + 1;
    }
    return out + t.slice(i);
  }
  function fmt(s) {
    return roots(esc(s).replace(/\^\{([^}]+)\}/g, '<sup>$1</sup>').replace(/\^\((-?[^()]+)\)/g, '<sup>$1</sup>').replace(/\^(−?-?[0-9a-zA-Zα-ωπ])/g, '<sup>$1</sup>'))
      .replace(/\n/g, '<br>');
  }
  function shuffle(a) { a = a.slice(); for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
  function fetchUnit(uid) {
    if (cache[uid]) return Promise.resolve(cache[uid]);
    return fetch('data/quiz/' + encodeURIComponent(uid) + '.json', { cache: 'no-cache' }).then(function (r) {
      if (!r.ok) throw new Error('NO_QUIZ');
      return r.json();
    }).then(function (j) { cache[uid] = j; return j; });
  }
  var CSS = '' +
    '#gqz{position:fixed;inset:0;z-index:9999;background:rgba(6,14,24,.72);display:flex;align-items:center;justify-content:center;padding:14px;font-family:inherit}' +
    '#gqz .box{width:min(560px,100%);max-height:100%;overflow:auto;background:#0F2233;color:#EAF4FF;border:1px solid rgba(122,200,255,.28);border-radius:18px;padding:18px 18px 16px;box-shadow:0 20px 60px rgba(0,0,0,.5)}' +
    '#gqz .top{display:flex;align-items:center;gap:8px;margin-bottom:10px}#gqz .top b{font-size:15px;flex:1}#gqz .x{background:none;border:0;color:#9FB8CC;font-size:20px;cursor:pointer;min-width:44px;min-height:44px;margin:-8px -8px -8px 0}' +
    '#gqz .bar{display:flex;gap:5px;margin-bottom:14px}#gqz .bar i{flex:1;height:6px;border-radius:3px;background:rgba(255,255,255,.12)}#gqz .bar i.ok{background:#3DDC97}#gqz .bar i.no{background:#FF7A6B}#gqz .bar i.cur{background:#7AC8FF}' +
    '#gqz .q{font-size:17px;line-height:1.55;font-weight:700;margin:4px 0 14px}' +
    '#gqz .ch{display:grid;gap:8px}#gqz .ch.ox{grid-template-columns:1fr 1fr}#gqz .ch button{text-align:left;padding:12px 14px;border-radius:12px;border:1px solid rgba(255,255,255,.16);background:rgba(255,255,255,.05);color:inherit;font-size:15px;cursor:pointer}' +
    '#gqz .ch.ox button{text-align:center;font-size:26px;font-weight:900}' +
    '#gqz .ch button.right{display:block;border-color:#3DDC97;background:rgba(61,220,151,.18)}#gqz .ch button.wrong{border-color:#FF7A6B;background:rgba(255,122,107,.16)}' +
    '#gqz .ch button:disabled{cursor:default}' +
    '#gqz .help{margin-top:12px;background:none;border:1px dashed rgba(122,200,255,.5);color:#9FD6FF;border-radius:10px;padding:8px 14px;min-height:44px;font-size:14px;cursor:pointer}' +
    '#gqz .card{margin-top:12px;background:rgba(122,200,255,.08);border:1px solid rgba(122,200,255,.28);border-radius:12px;padding:12px 14px;font-size:14px;line-height:1.65}#gqz .card h4{margin:0 0 6px;font-size:14px;color:#9FD6FF}' +
    '#gqz .why{margin-top:12px;font-size:14px;line-height:1.6;padding:10px 12px;border-radius:10px;background:rgba(255,255,255,.05)}' +
    '#gqz .nx{margin-top:14px;width:100%;padding:12px;border:0;border-radius:12px;background:#2E8BFF;color:#fff;font-size:15px;font-weight:800;cursor:pointer}' +
    '#gqz .res{text-align:center;padding:10px 0}#gqz .res .big{font-size:54px}#gqz .res h3{margin:6px 0;font-size:20px}#gqz .res p{color:#B5C9DA;font-size:14px;margin:4px 0}' +
    '#gqz .note{font-size:11.5px;color:#7E9AAF;margin-top:10px;text-align:center}';
  function open(opts) {
    var uid = opts.unit, sid = opts.studentId, title = opts.title || '';
    var old = document.getElementById('gqz'); if (old) old.remove();
    if (!document.getElementById('gqzCss')) { var st = document.createElement('style'); st.id = 'gqzCss'; st.textContent = CSS; document.head.appendChild(st); }
    var wrap = document.createElement('div'); wrap.id = 'gqz';
    wrap.innerHTML = '<div class="box" role="dialog" aria-modal="true"><div class="top"><b>📖 ' + esc(title) + ' · 개념 퀴즈</b><button class="x" type="button" aria-label="닫기">✕</button></div><div class="body">불러오는 중…</div></div>';
    document.body.appendChild(wrap);
    var body = wrap.querySelector('.body');
    function close() { wrap.remove(); if (opts.onClose) try { opts.onClose(); } catch (e) { } }
    wrap.querySelector('.x').onclick = close;
    wrap.addEventListener('click', function (e) { if (e.target === wrap) close(); });
    fetchUnit(uid).then(function (data) {
      var concepts = {}; (data.concepts || []).forEach(function (c) { concepts[c.id] = c; });
      var qs = shuffle(data.pool || []).slice(0, N).map(function (q) {
        var c = Object.assign({}, q);
        if (q.type !== 'ox') { var ord = shuffle(q.choices.map(function (_, i) { return i; })); c.choices = ord.map(function (i) { return q.choices[i]; }); c.answer = ord.indexOf(q.answer); }
        return c;
      });
      var i = 0, marks = [];
      function bar() { return '<div class="bar">' + qs.map(function (_, j) { return '<i class="' + (marks[j] === true ? 'ok' : marks[j] === false ? 'no' : j === i ? 'cur' : '') + '"></i>'; }).join('') + '</div>'; }
      function show() {
        var q = qs[i], ox = q.type === 'ox';
        body.innerHTML = bar() + '<div class="q">' + (i + 1) + '. ' + fmt(q.q) + '</div>' +
          '<div class="ch' + (ox ? ' ox' : '') + '">' + (ox ? ['O', 'X'] : q.choices).map(function (t, j) { return '<button type="button" data-j="' + j + '">' + (ox ? t : fmt(t)) + '</button>'; }).join('') + '</div>' +
          (concepts[q.concept] ? '<button class="help" type="button">📖 모르겠어요 — 개념 설명 보기</button>' : '') + '<div class="after"></div>';
        var help = body.querySelector('.help');
        if (help) help.onclick = function () {
          var c = concepts[q.concept];
          help.insertAdjacentHTML('afterend', '<div class="card"><h4>' + fmt(c.title) + '</h4>' + fmt(c.body) + '</div>');
          help.remove();
        };
        body.querySelectorAll('.ch button').forEach(function (b) {
          b.onclick = function () {
            var j = +b.dataset.j, right = ox ? (j === 0) === !!q.answer : j === q.answer;
            marks[i] = right;
            body.querySelectorAll('.ch button').forEach(function (x) {
              x.disabled = true;
              var xj = +x.dataset.j, isAns = ox ? (xj === 0) === !!q.answer : xj === q.answer;
              if (isAns) x.classList.add('right'); else if (x === b) x.classList.add('wrong');
            });
            body.querySelector('.bar').outerHTML = bar();
            body.querySelector('.after').innerHTML = '<div class="why">' + (right ? '⭕ 맞았어요! ' : '❌ 아쉬워요. ') + fmt(q.why || '') + '</div>' +
              '<button class="nx" type="button">' + (i + 1 < qs.length ? '다음 문제 →' : '결과 보기') + '</button>';
            body.querySelector('.nx').onclick = function () { i++; if (i < qs.length) show(); else result(); };
          };
        });
      }
      function result() {
        var n = marks.filter(Boolean).length, pass = n >= PASS;
        if (pass && opts.onPass) try { opts.onPass(n); } catch (e) { }
        if (pass) { var all = load(), prev = all[k(sid, uid)]; all[k(sid, uid)] = { at: Date.now(), best: Math.max(n, prev ? prev.best || 0 : 0), n: N }; save(all); }
        body.innerHTML = bar() + '<div class="res"><div class="big">' + (pass ? '📖✅' : '📖') + '</div><h3>' + N + '문제 중 ' + n + '개 맞힘</h3>' +
          '<p>' + (pass ? (opts.passText || '개념 예습 도장을 받았어요! 이제 학원에서 개념 시험에 도전해 보세요.') : (PASS >= N ? N + '문제를 모두 맞히면' : PASS + '개 이상 맞히면') + ' 개념 예습 도장을 받아요. 개념 설명을 보고 다시 풀어 볼까요?') + '</p></div>' +
          '<button class="nx" type="button">' + (pass ? '닫기' : '🔁 다시 풀기 (문제가 바뀌어요)') + '</button>' +
          (opts.passText ? '' : '<div class="note">예습용 도장이에요 — 시험 통과와는 별개예요</div>');
        body.querySelector('.nx').onclick = pass ? close : function () { open(opts); };
      }
      show();
    }).catch(function () {
      body.innerHTML = '<p style="line-height:1.6">이 단원의 개념 퀴즈는 아직 준비 중이에요. 곧 열릴게요! 🙂</p><button class="nx" type="button">닫기</button>';
      body.querySelector('.nx').onclick = close;
    });
  }
  window.GnsQuiz = { open: open, stamp: stamp };
})();
