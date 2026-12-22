#!/usr/bin/env node
/* gns-curriculum.js(단원 원본) → 사이트 곳곳의 단원 목록을 맞춘다.  node tools/sync-units.js
   · math-3d.html 안의 교육과정 블록(const GNS …)을 gns-curriculum.js 내용으로 통째로 바꾼다
   · world.html  : var UNITS / STRAND_OF / PREREQ
   · exam-zone.html : window.__GNS_UNITS__
   · report.html : UNIT_NAME (예전 단원 이름은 지우지 않는다 — 옛 성적표용)
   · android units.json (예전 단원도 남김 — 알림 이름용) */
const fs = require('fs'), path = require('path');
const R = path.join(__dirname, '..');
const rd = f => fs.readFileSync(path.join(R, f), 'utf8');
const wr = (f, s) => fs.writeFileSync(path.join(R, f), s);
const src = rd('gns-curriculum.js');
const G = new Function('window', src + ';return GNS;')({});
const TL = {}; G.TIERS.forEach(t => TL[t.id] = t.label);
const NC = G.UNIT_NO_CALC || {};
const U = G.UNITS.map(u => ({ id: u[0], name: u[1], tier: u[2], dom: u[3], desc: u[4] }));
function swap(file, re, val) {
  let s = rd(file); const m = s.match(re);
  if (!m) throw new Error(file + ' 에서 ' + re + ' 못 찾음');
  s = s.replace(re, (all, a, b, c) => a + val + c); wr(file, s);
}
/* 1) math-3d  (SKIP_3D=1 이면 건너뜀 — 3D 파일을 다른 작업이 고치는 중일 때) */
if (!process.env.SKIP_3D) {
  let s = rd('math-3d.html');
  const re = /<script>(\/\* GNS 영어수학 · 2022 개정 수학 교육과정 3D 맵 — curriculum data[\s\S]*?\n\}\)\(\);\n(?:window\.GNS = GNS;\n)?)<\/script>/;
  const m = s.match(re); if (!m) throw new Error('math-3d 블록 없음');
  const body = src.replace(/^\/\* 자동 생성[\s\S]*?\*\/\n/, '');
  if (!/^\/\* GNS 영어수학 · 2022 개정/.test(body)) throw new Error('gns-curriculum 머리말 형식이 다름');
  s = s.replace(m[1], () => body.endsWith('\n') ? body : body + '\n'); wr('math-3d.html', s);
}
/* 2) world */
swap('world.html', /(  var UNITS = )(\[.*?\])(;\n)/, JSON.stringify(U.map(u => ({ id: u.id, n: u.name, t: u.tier, nc: !!NC[u.id] }))));
swap('world.html', /(  var STRAND_OF = )(\{.*?\})(;\n)/, JSON.stringify(Object.fromEntries(U.map(u => [u.id, u.dom]))));
const pre = {}; U.forEach(u => { const p = G.PRE[u.id]; if (p && [...p].length) pre[u.id] = [...p]; });
swap('world.html', /(  var PREREQ = )(\{.*?\})(;\n)/, JSON.stringify(pre));
/* 3) exam-zone */
const LEG = (G.LEGACY_UNITS || []).map(u => ({ id: u[0], name: u[1], tier: u[2], tierLabel: TL[u[2]], noCalc: true, legacy: true }));   /* 옛 단원 — 이미 뽑은 옛 시험지 채점용(고르기 목록엔 숨김) */
swap('exam-zone.html', /(<script>window\.__GNS_UNITS__ = )(\[.*?\])(;?<\/script>)/, JSON.stringify(U.map(u => ({ id: u.id, name: u.name, tier: u.tier, tierLabel: TL[u.tier], noCalc: !!NC[u.id] })).concat(LEG)));
/* 4) report */
{
  const re = /(const UNIT_NAME=)(\{.*?\})(;)/; const old = JSON.parse(rd('report.html').match(re)[2]);
  U.forEach(u => old[u.id] = { n: u.name, g: TL[u.tier] });
  swap('report.html', re, JSON.stringify(old));
}
/* 5) android */
{
  const f = 'android-student-app/app/src/main/assets/units.json'; const old = JSON.parse(rd(f)); const by = {};
  old.forEach(x => by[x.id] = x); U.forEach(u => by[u.id] = { id: u.id, name: u.name, tierLabel: TL[u.tier] });
  const order = U.map(u => u.id).concat(old.map(x => x.id).filter(id => !U.find(u => u.id === id)));
  wr(f, JSON.stringify(order.map(id => by[id])));
}
console.log('synced', U.length, 'units');
