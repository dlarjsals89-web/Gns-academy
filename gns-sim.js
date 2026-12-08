/* 🧪 GNS 6년 시뮬레이션 — exam-zone.html?sim=1 에서만 켜진다.
   가상 학생 5명(초5 입학)이 2026~2031년 6년 동안 학년별 단원 시험(1·2·3단계)을 차례로 치는 상황을 흉내 낸다.
   · 스캔 대신: Claude가 만든 시험지(정답표의 문제 그대로)에 학생 답을 손글씨체로 써 넣은 시험지 그림을 만든다.
   · 채점: 시험장의 실제 AI 채점(gns-grade → Gemini)을 그대로 부른다. 가짜 점수는 쓰지 않는다.
   · 확정: 시험장의 확정 과정(진도·채점 기록·코인)을 그대로 거치고, 날짜만 시뮬레이션 날짜로 바꾼다.
   · 모든 기록은 gnssim: 칸(gns-sim-sandbox.js)에만 쌓인다 — 실제 원생·클라우드와 섞이지 않는다. */
(function () {
  if (!window.GNS_SIM) return;
  const RUN_KEY = "gns-sim-run-v1", STU_KEY = "gns-students-v1", EX_KEY = "gns-exams-v1", CLOUD_KEY = "gns-cloud-v1";
  const YEARS = [
    { g: "e5", label: "초5", y: 2026, tiers: ["e5"] },
    { g: "e6", label: "초6", y: 2027, tiers: ["e6"] },
    { g: "m1", label: "중1", y: 2028, tiers: ["m1"] },
    { g: "m2", label: "중2", y: 2029, tiers: ["m2"] },
    { g: "m3", label: "중3", y: 2030, tiers: ["m3"] },
    { g: "ch1", label: "고1", y: 2031, tiers: ["ch1", "ch2"] }
  ];
  /* 가상 학생 — 학년별 실력(문항을 맞힐 확률 기준), 약점 */
  const PEOPLE = [
    { id: "sim-1", name: "한지우(가상)", type: "최상위 꾸준형", th: [.94, .94, .93, .93, .92, .90] },
    { id: "sim-2", name: "오민재(가상)", type: "상위 성장형", th: [.80, .83, .86, .88, .90, .88] },
    { id: "sim-3", name: "윤서아(가상)", type: "중위 · 도형 약함", th: [.76, .75, .74, .74, .72, .70], geo: -.12 },
    { id: "sim-4", name: "정도윤(가상)", type: "하위 → 크게 성장", th: [.55, .60, .67, .73, .79, .82] },
    { id: "sim-5", name: "백하린(가상)", type: "중상위 → 중3부터 하락 · 계산 실수", th: [.84, .82, .79, .74, .68, .64], calc: -.08 }
  ];
  const STAGES = ["concept", "calc", "app"];
  const STAGE_K = { concept: 1, calc: 2, app: 3 };
  const STAGE_KO = { concept: "1단계 개념", calc: "2단계 계산", app: "3단계 응용" };
  const H = () => window.__GNS_EXAM__;
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const lsGet = k => { try { return JSON.parse(localStorage.getItem(k) || "null"); } catch (e) { return null; } };
  const lsSet = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); return true; } catch (e) { return false; } };

  /* ---------- 재현 가능한 난수 ---------- */
  function rng(seed) {
    let a = 0;
    for (let i = 0; i < seed.length; i++) a = (Math.imul(31, a) + seed.charCodeAt(i)) | 0;
    return function () { a |= 0; a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  }

  /* ---------- 실행 상태 ---------- */
  let R = lsGet(RUN_KEY) || null;
  function save() { if (R) R.at = Date.now(); lsSet(RUN_KEY, R); }
  function units(year) {
    return (window.__GNS_UNITS__ || []).filter(u => year.tiers.indexOf(u.tier) >= 0);
  }
  function geoUnit(u) { return !!u.noCalc; }
  function buildJobs() {
    const jobs = [];
    YEARS.forEach((yr, yi) => {
      const list = units(yr);
      const start = Date.UTC(yr.y, 2, 3), span = 320 * 864e5;
      list.forEach((u, i) => {
        const base = start + Math.floor(i * span / Math.max(1, list.length));
        PEOPLE.forEach((p, pi) => {
          STAGES.forEach((st, si) => {
            if (st === "calc" && u.noCalc) return;
            const day = new Date(base + (si * 2 + (pi % 2)) * 864e5).toISOString().slice(0, 10);
            jobs.push({ yi: yi, sid: p.id, unit: u.id, stage: st, date: day, hs: /^ch/.test(u.tier) });
          });
        });
      });
    });
    return jobs;
  }
  function fresh() {
    return { v: 1, running: false, idx: 0, jobs: buildJobs(), res: [], log: [], startedAt: 0, year: -1, fails: 0, okN: 0 };
  }

  /* ---------- 학생 등록 ---------- */
  function ensureStudents(yi) {
    const doc = lsGet(STU_KEY) || { app: "GNS 수학 교육과정 3D 보드게임 여정 맵 · 학생 진도 백업", version: 4, students: [] };
    if (!Array.isArray(doc.students)) doc.students = [];
    let added = 0;
    PEOPLE.forEach(p => {
      let s = doc.students.find(x => String(x.id) === p.id);
      if (!s) { s = { id: p.id, name: p.name, grade: YEARS[0].g, conquest: {}, statuses: {}, exams: [], memo: "시뮬레이션 가상 학생 · " + p.type }; doc.students.push(s); added++; }
      if (yi != null) s.grade = YEARS[yi].g;
    });
    lsSet(STU_KEY, doc);
    return added;
  }

  /* ---------- 학생 답 만들기 ---------- */
  function mutate(ans, r, pool) {
    const a = String(ans == null ? "" : ans);
    const nums = a.match(/-?\d+(\.\d+)?/g);
    if (nums && nums.length) {
      const pick = Math.floor(r() * nums.length);
      let n = 0;
      return a.replace(/-?\d+(\.\d+)?/g, m => {
        if (n++ !== pick) return m;
        const v = Number(m), mode = r();
        if (mode < .18 && v !== 0) return String(-v);
        if (mode < .30) return String(v * 10);
        const d = 1 + Math.floor(r() * 3);
        const w = r() < .5 ? v + d : v - d;
        return String(Math.round(w * 100) / 100);
      });
    }
    const others = (pool || []).filter(x => x && x !== a);
    if (others.length && r() < .7) return others[Math.floor(r() * others.length)];
    return r() < .5 ? "" : "모르겠음";
  }
  function clip(t, n) { t = String(t || "").replace(/\s+/g, " ").trim(); return t.length > n ? t.slice(0, n - 1) + "…" : t; }
  function answerFor(it, kind, p, r, pool) {
    if (kind === "essay" || it.type === "essay") {
      const rub = Array.isArray(it.rubric) && it.rubric.length ? it.rubric : [{ text: "", points: Number(it.points) || 1 }];
      const kp = Array.isArray(it.keyPoints) ? it.keyPoints : [];
      const model = String(it.model || "").split(/(?<=[.다])\s+/);
      let earned = 0;
      const lines = [];
      rub.forEach((x, i) => {
        if (r() < p) { earned += Number(x.points) || 0; lines.push(kp[i] || model[i] || x.text); }
      });
      if (!lines.length) lines.push(r() < .5 ? "잘 모르겠다." : "공식을 써서 구하면 된다.");
      return { text: lines.join(". "), earned: earned, max: Number(it.points) || rub.reduce((a, b) => a + (Number(b.points) || 0), 0), essay: true };
    }
    const max = Number(it.points) || 0;
    const ok = r() < p;
    const right = String(it.answer == null ? "" : it.answer);
    if (ok) {
      const acc = Array.isArray(it.accept) && it.accept.length && r() < .25 ? it.accept[Math.floor(r() * it.accept.length)] : right;
      const t = (kind === "app" && it.why && r() < .6) ? clip(it.why, 46) + "   답: " + acc : acc;
      return { text: t, earned: max, max: max };
    }
    const w = mutate(right, r, pool);
    return { text: kind === "app" && w ? "답: " + w : w, earned: 0, max: max };
  }

  /* ---------- 시험지 그림 (A4 · 손글씨) ---------- */
  const W = 1240, PH = 1754;
  function wrap(ctx, text, maxW) {
    const out = [];
    String(text || "").split("\n").forEach(par => {
      let line = "";
      for (const ch of par) {
        const t = line + ch;
        if (ctx.measureText(t).width > maxW && line) { out.push(line); line = ch; } else line = t;
      }
      out.push(line);
    });
    return out;
  }
  async function fontsReady() {
    if (!document.getElementById("simFont")) {
      const l = document.createElement("link");
      l.id = "simFont"; l.rel = "stylesheet";
      l.href = "https://fonts.googleapis.com/css2?family=Nanum+Pen+Script&display=swap";
      document.head.appendChild(l);
    }
    try { await document.fonts.load('32px "Nanum Pen Script"', "가나다123"); } catch (e) { }
  }
  function drawPage(meta, page, rows, r) {
    const cv = document.createElement("canvas");
    cv.width = W; cv.height = PH;
    const c = cv.getContext("2d");
    c.fillStyle = "#FCFBF7"; c.fillRect(0, 0, W, PH);
    c.fillStyle = "#222"; c.font = "800 30px 'Malgun Gothic', sans-serif";
    c.fillText("GNS 영어수학 · " + meta.unitLabel, 60, 70);
    c.font = "600 22px 'Malgun Gothic', sans-serif"; c.fillStyle = "#444";
    c.fillText(meta.stageLabel + " · " + (page.label || page.slot + "쪽"), 60, 106);
    c.strokeStyle = "#222"; c.lineWidth = 2; c.strokeRect(W - 330, 36, 270, 62);
    c.font = "800 26px Consolas, monospace"; c.fillStyle = "#111"; c.fillText(meta.code + " · " + page.slot + "쪽", W - 318, 77);
    c.font = "600 20px 'Malgun Gothic', sans-serif"; c.fillStyle = "#444"; c.fillText("이름", 60, 150);
    c.font = "38px 'Nanum Pen Script', cursive"; c.fillStyle = "#1B2F6B"; c.fillText(meta.student, 120, 152);
    c.font = "600 20px 'Malgun Gothic', sans-serif"; c.fillStyle = "#444"; c.fillText("날짜  " + meta.date, 420, 150);
    c.beginPath(); c.moveTo(60, 172); c.lineTo(W - 60, 172); c.stroke();
    /* 크기 맞추기 — 문항 수가 많으면 글씨를 줄인다 */
    let scale = 1, layout = null;
    for (let tries = 0; tries < 8; tries++) {
      const pf = Math.round(21 * scale), af = Math.round(34 * scale), y0 = 200;
      let y = y0; const L = [];
      rows.forEach(row => {
        if (row.head) { y += pf * 1.6; L.push({ head: row.head, y: y }); return; }
        c.font = "500 " + pf + "px 'Malgun Gothic', sans-serif";
        const pl = wrap(c, row.label + "  " + clip(row.prompt, row.essay ? 150 : 90), W - 160).slice(0, row.essay ? 3 : 2);
        c.font = af + "px 'Nanum Pen Script', cursive";
        const al = wrap(c, row.ans || " ", W - 220).slice(0, row.essay ? 6 : 2);
        const h = pl.length * pf * 1.3 + al.length * af * 1.05 + 14 * scale;
        L.push({ row: row, y: y, pl: pl, al: al, pf: pf, af: af });
        y += h;
      });
      layout = L;
      if (y < PH - 60) break;
      scale *= 0.88;
    }
    layout.forEach(o => {
      if (o.head) { c.font = "800 22px 'Malgun Gothic', sans-serif"; c.fillStyle = "#333"; c.fillText(o.head, 60, o.y); return; }
      let y = o.y;
      c.font = "500 " + o.pf + "px 'Malgun Gothic', sans-serif"; c.fillStyle = "#222";
      o.pl.forEach(t => { y += o.pf * 1.3; c.fillText(t, 70, y); });
      c.font = o.af + "px 'Nanum Pen Script', cursive"; c.fillStyle = r() < .5 ? "#1B2F6B" : "#23232B";
      o.al.forEach(t => { y += o.af * 1.05; c.save(); c.translate(130 + r() * 14, y); c.rotate((r() - .5) * .025); c.fillText(t, 0, 0); c.restore(); });
    });
    return cv.toDataURL("image/jpeg", 0.9);
  }

  /* ---------- 고등(회차) 정답 — 서버에만 있는 정답표라 페이지에 올리지 않는다.
     시뮬레이션을 돌릴 때만 window.__SIM_HS[코드] = {"1:A:3": "정답", ...} 로 넣어 준다. ---------- */
  function hsAnswer(code, slot, part, no) {
    const m = window.__SIM_HS && window.__SIM_HS[code];
    if (!m) return null;
    return m[slot + ":" + (part || "") + ":" + no] || m[slot + "::" + no] || null;
  }
  try { if (!window.__SIM_HS) window.__SIM_HS = lsGet("gns-sim-hs-v1"); } catch (e) { }

  /* ---------- 한 건 실행 ---------- */
  function ability(p, j, u, it, kind) {
    let a = p.th[j.yi];
    if (j.stage === "app") a -= .08;
    if (j.stage === "calc") a += .03 + (p.calc || 0);
    if (kind === "essay") a -= .05;
    if (u && geoUnit(u) && p.geo) a += p.geo;
    if (j.retake) a += .08;
    return Math.max(.12, Math.min(.985, a));
  }
  async function waitFor(fn, ms, step) {
    const t0 = Date.now();
    while (Date.now() - t0 < ms) { const v = fn(); if (v) return v; await sleep(step || 250); }
    return null;
  }
  function patchDates(j, score) {
    const at = Date.parse(j.date + "T07:30:00Z") + Math.floor(Math.random() * 3600e3);
    const now = Date.now();
    const ex = lsGet(EX_KEY);
    if (ex && Array.isArray(ex.records)) {
      for (let i = ex.records.length - 1; i >= 0; i--) {
        const x = ex.records[i];
        if (x && String(x.studentId) === j.sid && x.unit === j.unit && x.stage === j.stage && x.at > now - 15 * 60e3) { x.at = at; x.sim = true; break; }
      }
      lsSet(EX_KEY, ex);
    }
    const doc = lsGet(STU_KEY);
    const s = doc && (doc.students || []).find(x => String(x.id) === j.sid);
    if (s) {
      (s.exams || []).slice().reverse().some(x => { if (x.unit === j.unit && x.stage === j.stage && x.at > now - 15 * 60e3) { x.at = at; return true; } return false; });
      Object.keys(s.exVer || {}).forEach(c => { const v = s.exVer[c]; if (v && v.at > now - 15 * 60e3) v.at = at; });
      s.grade = YEARS[j.yi].g;
      lsSet(STU_KEY, doc);
    }
  }
  async function doJob(j) {
    const h = H();
    const p = PEOPLE.find(x => x.id === j.sid);
    const u = (window.__GNS_UNITS__ || []).find(x => x.id === j.unit);
    const r = rng(j.sid + j.unit + j.stage + (j.retake || ""));
    if (h.current() !== j.sid) h.switchStudent(j.sid);
    if (h.unit() !== j.unit) h.switchUnit(j.unit);
    const k = STAGE_K[j.stage];
    h.station(k);
    h.preset(k, { unit: j.unit, stage: j.stage, side: null, photo: null, photo2: null, thumb: null, thumb2: null, store: null, store2: null, result: null, confirmed: false, score: null, timeMs: null, src: null, at: 0, hasPhoto: false, hasPhoto2: false, archived: null, ver: null, lastError: "", _paperPick: null, partialOnly: false });
    if (j.hs) {
      h.setVer(k, 1);
      const okp = await waitFor(() => h.plan(k), 25000, 400);
      if (!okp) throw new Error("고등 회차 정답표(서버)를 받지 못했습니다");
    }
    const plan = await waitFor(() => h.plan(k), 8000, 200);
    if (!plan) throw new Error("정답표가 없는 단원·단계입니다");
    /* 학생 답 → 시험지 그림 */
    let earned = 0, max = 0, nItems = 0, nOk = 0;
    const meta = { unitLabel: (u ? u.tierLabel + " " + u.name : j.unit), stageLabel: STAGE_KO[j.stage] + (j.retake ? " (재시험)" : ""), code: plan.code, student: p.name.replace("(가상)", ""), date: j.date.replace(/-/g, ". ") };
    await fontsReady();
    const imgs = [];
    for (const pg of plan.pages) {
      const rows = [];
      (pg.parts || []).forEach(part => {
        const pool = (part.items || []).map(x => String(x.answer || "")).filter(Boolean);
        if (part.name) rows.push({ head: (part.id ? part.id + " · " : "") + part.name });
        (part.items || []).forEach(it => {
          let item = it;
          if (j.hs) { const a = hsAnswer(plan.code, pg.slot, part.id, it.no); if (a) item = Object.assign({}, it, a); }
          const kind = part.kind || it.type || "";
          const res = answerFor(item, kind, ability(p, j, u, it, kind), r, pool);
          earned += res.earned; max += res.max; nItems++; if (res.earned >= res.max && res.max > 0) nOk++;
          rows.push({ label: (part.id || "") + it.no + ".", prompt: item.prompt || item.label || "", ans: res.text, essay: !!res.essay });
        });
      });
      imgs.push({ slot: pg.slot, url: drawPage(meta, pg, rows, r) });
    }
    const truth = max > 0 ? Math.round(earned / max * 100) : 0;
    for (const im of imgs) await h.setPhoto(k, im.url, "file", im.slot === 2 ? 2 : 1);
    showSheet(imgs[0] && imgs[0].url);
    if (k === 2) {
      const base = (plan.pages.length > 1 ? 20 : 10) * 60e3;
      h.preset(2, { timeMs: Math.round(base * (1.25 - p.th[j.yi] * .5) * (0.85 + r() * .3)) });
    }
    setNow(j, "🤖 AI 채점 중…");
    await h.grade(k);
    const done = await waitFor(() => { const e = h.entry(k); return (e.result || e.lastError) ? e : null; }, 420000, 500);
    if (!done || !done.result) throw new Error((done && done.lastError) || "AI 채점 결과가 없습니다");
    if (done.result.src !== "ai") throw new Error("AI 채점이 아닙니다 (" + done.result.src + ")");
    if (done.result.wrongPaper) throw new Error("AI가 '다른 시험지'로 판정 — 확정하지 않음");
    const ai = Math.round(Number(done.result.score) || 0);
    const ok = h.confirmNow(k);
    if (!ok) throw new Error("확정하지 못했습니다");
    patchDates(j, ai);
    setTimeout(() => { const b = document.getElementById("cutinStay"); if (b && b.offsetParent) b.click(); }, 700);
    return { ai: ai, truth: truth, items: nItems, ok: nOk, code: plan.code };
  }

  /* ---------- 실행 루프 ---------- */
  let busy = false;
  async function loop() {
    if (busy) return;
    busy = true;
    try {
      while (R && R.running && R.idx < R.jobs.length) {
        const j = R.jobs[R.idx];
        if (j.hs && !(window.__SIM_HS && Object.keys(window.__SIM_HS).length)) {
          addLog("⏸ 고1(고등 회차) 차례 — 고등 정답 데이터가 들어오면 이어서 칩니다");
          R.running = false; save(); break;
        }
        if (j.yi !== R.year) { R.year = j.yi; ensureStudents(j.yi); addLog("🎒 " + YEARS[j.yi].y + "년 — " + YEARS[j.yi].label + " 학년 시작"); }
        setNow(j, "시험지 만드는 중…");
        let out = null, err = null;
        try { out = await doJob(j); } catch (e) { err = e; }
        const p = PEOPLE.find(x => x.id === j.sid);
        if (out) {
          R.okN++;
          R.res.push({ i: R.idx, sid: j.sid, yi: j.yi, unit: j.unit, stage: j.stage, date: j.date, ai: out.ai, truth: out.truth, retake: !!j.retake });
          addLog((out.ai >= 80 ? "✅ " : "❌ ") + j.date + " " + p.name.replace("(가상)", "") + " · " + unitShort(j.unit) + " " + STAGE_KO[j.stage] + (j.retake ? "(재)" : "") + " → AI " + out.ai + "점 (실제 " + out.truth + ")");
          if (out.ai < 80 && !j.retake) {
            const d = new Date(Date.parse(j.date) + 7 * 864e5).toISOString().slice(0, 10);
            R.jobs.splice(R.idx + 1, 0, Object.assign({}, j, { retake: 1, date: d }));
          }
          R.idx++; R.errRun = 0;
        } else {
          const msg = String(err && err.message || err);
          R.fails++; R.errRun = (R.errRun || 0) + 1;
          addLog("⚠ " + p.name.replace("(가상)", "") + " · " + unitShort(j.unit) + " " + STAGE_KO[j.stage] + " — " + msg.slice(0, 90));
          if (/429|quota|RESOURCE_EXHAUSTED|한도|HTTP 5\d\d|시간 초과|abort/i.test(msg) && R.errRun < 6) {
            setNow(j, "⏳ 서버가 바빠서 " + (30 * R.errRun) + "초 쉬고 다시 시도");
            save(); render();
            await sleep(30000 * R.errRun);
            continue;
          }
          if (R.errRun >= 6) { addLog("⏸ 연속 실패 6번 — 멈춥니다 (AI 사용 한도일 수 있어요)"); R.running = false; save(); break; }
          R.idx++;
        }
        save(); render();
        await sleep(600);
      }
      if (R && R.idx >= R.jobs.length) { R.running = false; addLog("🎓 6년 시뮬레이션 끝!"); save(); }
    } finally { busy = false; render(); }
  }

  /* ---------- 화면 ---------- */
  function unitShort(id) { const u = (window.__GNS_UNITS__ || []).find(x => x.id === id); return u ? u.tierLabel.replace(/\(.*\)/, "") + " " + u.name : id; }
  function addLog(t) { R.log.unshift(t); R.log = R.log.slice(0, 60); save(); render(); }
  let nowText = "";
  function setNow(j, t) {
    const p = PEOPLE.find(x => x.id === j.sid);
    nowText = YEARS[j.yi].y + "년 " + YEARS[j.yi].label + " · " + j.date + "\n" + p.name + " · " + unitShort(j.unit) + " · " + STAGE_KO[j.stage] + (j.retake ? " (재시험)" : "") + "\n" + t;
    render();
  }
  function showSheet(url) { const im = document.getElementById("simSheet"); if (im && url) { im.src = url; im.hidden = false; } }
  function stats() {
    return PEOPLE.map(p => {
      const rs = R.res.filter(x => x.sid === p.id);
      const last = rs.slice(-12);
      const avg = a => a.length ? Math.round(a.reduce((s, x) => s + x.ai, 0) / a.length) : "—";
      const diff = rs.length ? Math.round(rs.reduce((s, x) => s + Math.abs(x.ai - x.truth), 0) / rs.length * 10) / 10 : "—";
      return { p: p, n: rs.length, avg: avg(rs), recent: avg(last), pass: rs.length ? Math.round(rs.filter(x => x.ai >= 80).length / rs.length * 100) + "%" : "—", diff: diff };
    });
  }
  function render() {
    const box = document.getElementById("simPanel");
    if (!box || !R) return;
    const done = R.idx, all = R.jobs.length;
    box.querySelector("#simBar").style.width = (all ? (done / all * 100) : 0).toFixed(1) + "%";
    box.querySelector("#simProg").textContent = done + " / " + all + "건 · 성공 " + R.okN + " · 실패 " + R.fails;
    box.querySelector("#simNow").textContent = R.running ? (nowText || "준비 중…") : (R.idx >= all ? "끝났습니다" : "멈춤 — ▶ 시작을 누르면 이어서 칩니다");
    box.querySelector("#simGo").textContent = R.running ? "⏸ 멈춤" : (R.idx ? "▶ 이어서" : "▶ 시작");
    const allDiff = R.res.length ? Math.round(R.res.reduce((s, x) => s + Math.abs(x.ai - x.truth), 0) / R.res.length * 10) / 10 : null;
    box.querySelector("#simAcc").textContent = allDiff == null ? "" : "AI 점수와 실제(가상 학생이 맞힌 만큼) 점수 차이 평균 " + allDiff + "점";
    box.querySelector("#simTbl").innerHTML = "<tr><th>학생</th><th>응시</th><th>평균</th><th>최근</th><th>통과율</th></tr>" +
      stats().map(s => "<tr><td title='" + s.p.type + "'>" + s.p.name.replace("(가상)", "") + "</td><td>" + s.n + "</td><td>" + s.avg + "</td><td>" + s.recent + "</td><td>" + s.pass + "</td></tr>").join("");
    box.querySelector("#simLog").textContent = R.log.slice(0, 14).join("\n");
  }
  function mount() {
    const box = document.createElement("div");
    box.id = "simPanel";
    box.innerHTML =
      '<style>#simPanel{position:fixed;right:12px;bottom:12px;z-index:2147483500;width:380px;max-height:86vh;overflow:auto;background:#17112B;color:#EDE7FF;border:1px solid #6E4BC2;border-radius:14px;box-shadow:0 18px 40px rgba(0,0,0,.45);font:600 12.5px/1.45 system-ui,"Malgun Gothic",sans-serif;padding:12px}' +
      '#simPanel h3{margin:0 0 6px;font-size:15px}#simPanel button{font:800 12.5px system-ui,"Malgun Gothic";border:0;border-radius:9px;padding:7px 10px;cursor:pointer;background:#7A4FE0;color:#fff;margin:2px}' +
      '#simPanel button.g{background:#2E2650}#simPanel table{width:100%;border-collapse:collapse;margin:6px 0}#simPanel td,#simPanel th{padding:3px 4px;border-bottom:1px solid #33295A;text-align:center}#simPanel td:first-child{text-align:left}' +
      '#simPanel pre{white-space:pre-wrap;margin:6px 0;font:600 11.5px/1.45 system-ui,"Malgun Gothic";color:#CFC5F0;max-height:200px;overflow:auto}#simPanel .bar{height:8px;background:#2E2650;border-radius:5px;overflow:hidden}#simPanel .bar i{display:block;height:100%;background:#9C7BFF;width:0}' +
      '#simPanel.min>*:not(h3){display:none}#simSheet{width:100%;border-radius:8px;margin-top:6px;border:1px solid #33295A}</style>' +
      '<h3>🧪 6년 시뮬레이션 <span style="font-size:11px;font-weight:600;color:#B9A8F0">가상 학생 5명 · 초5→고1</span> <button class="g" id="simMin" style="float:right;padding:3px 8px">접기</button></h3>' +
      '<div class="bar"><i id="simBar"></i></div><div id="simProg" style="margin:4px 0"></div>' +
      '<pre id="simNow" style="color:#fff;font-size:12.5px"></pre>' +
      '<div><button id="simGo">▶ 시작</button><button class="g" id="simRep">📊 성적표 보기</button><button class="g" id="simReset">🗑 처음부터</button></div>' +
      '<div id="simAcc" style="color:#FFD98A;margin-top:4px"></div>' +
      '<table id="simTbl"></table><pre id="simLog"></pre><img id="simSheet" alt="방금 만든 시험지" hidden>';
    document.body.appendChild(box);
    box.querySelector("#simMin").onclick = () => { box.classList.toggle("min"); box.querySelector("#simMin").textContent = box.classList.contains("min") ? "펼치기" : "접기"; };
    box.querySelector("#simRep").onclick = () => window.open("report.html?sim=1", "_blank");
    box.querySelector("#simReset").onclick = () => {
      if (!confirm("시뮬레이션 기록(가상 학생·점수)을 모두 지우고 처음부터 할까요? 실제 원생 자료는 건드리지 않습니다.")) return;
      Object.keys(localStorage).filter(k => k.indexOf("gnssim:") === 0 && k !== "gnssim:" + CLOUD_KEY && k !== "gnssim:gns-exam-settings-v1").forEach(k => localStorage.removeItem(k.slice(7)));
      try { indexedDB.deleteDatabase("gns-exam-photos"); } catch (e) { }
      location.reload();
    };
    box.querySelector("#simGo").onclick = () => start();
    render();
  }
  async function start() {
    if (R.running) { R.running = false; save(); render(); return; }
    const h = H();
    if (!h.aiReady()) {
      const code = prompt("AI 채점 서버 연결이 필요합니다 — 시험장 ‘10초 세팅 코드’(GNS1-…)를 붙여 넣어 주세요.\n(시뮬레이션 칸에만 저장됩니다)");
      if (!code) return;
      try {
        const t = String(code).trim().slice(5).replace(/-/g, "+").replace(/_/g, "/");
        const o = JSON.parse(decodeURIComponent(escape(atob(t + "===".slice((t.length + 3) % 4)))));
        lsSet(CLOUD_KEY, { v: 1, url: o.u, key: o.k });
      } catch (e) { alert("세팅 코드를 읽지 못했어요"); return; }
      if (!h.aiReady()) { alert("서버 채점 설정이 꺼져 있습니다 — ⚙ 설정에서 ‘서버 채점’을 켜 주세요"); return; }
    }
    if (ensureStudents(R.year >= 0 ? R.year : 0) > 0) { R.running = true; save(); location.reload(); return; }
    h.setAutoUnitOff();
    try { if (window.GNS_LOCK) { window.GNS_LOCK.require = function (o, fn) { try { fn && fn(); } catch (e) { } return true; }; } } catch (e) { }
    quietPc();
    R.running = true; if (!R.startedAt) R.startedAt = Date.now(); save(); render();
    loop();
  }
  window.GNS_SIM_RUN = { start: start, state: () => R, stop: () => { R.running = false; save(); },
    setHS: o => { window.__SIM_HS = o; lsSet("gns-sim-hs-v1", o); return Object.keys(o || {}).length; }, people: PEOPLE, years: YEARS };
  /* 확정할 때마다 뜨는 PC 백업·사진 내려받기(저장 창)를 시뮬레이션에서는 끈다 */
  function quietPc() {
    const pc = window.GNS_PC;
    if (!pc || pc.__simQuiet) return;
    const no = () => Promise.resolve({ ok: false, sim: true });
    pc.backup = no; pc.download = no; pc.write = no; pc.savePhoto = no;
    pc.status = () => Promise.resolve({ connected: false });
    pc.__simQuiet = true;
  }
  function boot() {
    quietPc();
    if (!R || !Array.isArray(R.jobs)) { R = fresh(); save(); }
    mount();
    if (R.running) {
      R.running = false;
      waitFor(() => H() && H().keys && H().keys().ready, 20000, 300).then(() => start());
    }
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot); else setTimeout(boot, 0);
})();
