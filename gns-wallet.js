/* =====================================================================
   GNS · 학생별 게임 지갑  (gns-wallet.js)

   · 코인 · 보유 위인(레벨/★) · XP · 펫 · 디펜스 챕터 진행을
     '활성 학생(gns-students-v1 의 selected)' 별로 나누어 보관한다.
       저장소  gns_shared_by_student_v1  = { v, byStudent:{ [학생id]: 상태 }, migrated:{…} }
   · 예전 단일 저장소(gns_shared_v1)에 쌓인 자료는 최초 1회 활성 학생에게 옮긴다.
     옮긴 뒤에도 gns_shared_v1 은 '지금 학생의 상태'를 비춰 두어(거울)
     구버전 캐시 화면이 읽어도 같은 잔고가 보이게 한다.
   · Supabase gns_state 표의 gns-games 행(students.sharedByStudent)으로
     학생별 상태를 올려 다른 기기와 맞춘다. (표 구조 변경 없음)
   ===================================================================== */
(function () {
  'use strict';
  if (window.GNS_WALLET) return;

  var KEY = 'gns_shared_by_student_v1';     /* 학생별 본 저장소 */
  var LEGACY = 'gns_shared_v1';             /* 예전 공용 지갑 · 지금 학생의 거울 */
  var STU = 'gns-students-v1';              /* 학생 명부 (math-3d 와 공유) */
  var ACTIVE = 'gns-active-student-v1';     /* 활성 학생 (없으면 students.selected) */
  var CLOUD_CFG = 'gns-cloud-v1';
  var CLOUD_TABLE = 'gns_state';
  var CLOUD_ROW = 'gns-games';
  var CLOUD_EVERY = 60000;                  /* 살아 있는 탭에서 서버 확인 주기 */
  var STARTER = ['imhotep'];   /* 처음부터 주는 위인은 임호테프 하나 — 나머지는 모두 코인으로 산다 (2026-12-25 원장님) */
  var MAX_LV = 20, MAX_STAR = 5;
  var DEF_KEY = 'gns_def_v1';               /* 디펜스 진행 (예전 키 — 마이그레이션용) */
  var PET_KEY = 'gns-pet-proto-v1';         /* 펫 아지트 방 (예전 키 — 마이그레이션용) */

  var listeners = [];

  /* ----------------------------------------------------------- 기본 도구 */
  function lsGet(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function lsSet(k, v) { try { localStorage.setItem(k, v); return true; } catch (e) { return false; } }
  function parse(s) {
    if (s == null) return null;
    try { var v = JSON.parse(s); return (v && typeof v === 'object') ? v : null; }
    catch (e) { return null; }
  }
  function isObj(v) { return !!v && typeof v === 'object' && !Array.isArray(v); }
  function num(v, d) { v = +v; return isFinite(v) ? Math.round(v) : (d || 0); }
  function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }
  /* 전체 문자열 FNV-1a — 앞뒤 64자만 보던 지문을 대신한다 (가운데만 바뀐 자료도 잡아낸다) */
  function fnv1a(str) {
    var s = String(str == null ? '' : str), h = 0x811c9dc5;
    for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193) >>> 0; }
    return h >>> 0;
  }

  /* ----------------------------------------------------------- 🪙 코인 감사 로그
     수동 조정·환불·적립처럼 코인이 움직인 순간을 최근 200건 남긴다 (학생별 최근 20건 열람).
     지갑 저장(write/writeOf)에서 자동으로 기록되므로 어느 화면에서 바꿔도 남는다. */
  var COIN_LOG = 'gns-coin-logs-v1';
  var COIN_LOG_MAX = 200;
  function studentNameOf(sid) {
    var st = findStudent(sid);
    return st ? String(st.name || '') : '';
  }
  function coinLogDiff(sid, before, after, why) {
    if (!before || !after) return;
    var b0 = Math.max(0, num(before.coins, 0)), a0 = Math.max(0, num(after.coins, 0));
    if (b0 === a0) return;
    coinLogAdd(sid, b0, a0, why);
  }
  function coinLogAdd(sid, before, after, why) {
    var list = [];
    try { var raw = parse(lsGet(COIN_LOG)); if (raw && Array.isArray(raw.logs)) list = raw.logs; } catch (e) { }
    list.unshift({
      sid: String(sid), name: studentNameOf(sid), before: num(before, 0), after: num(after, 0),
      d: num(after, 0) - num(before, 0), why: String(why || '').slice(0, 60), at: Date.now()
    });
    if (list.length > COIN_LOG_MAX) list.length = COIN_LOG_MAX;
    lsSet(COIN_LOG, JSON.stringify({ v: 1, logs: list }));
    return list[0];
  }
  function coinLogs(sid, n) {
    var list = [];
    try { var raw = parse(lsGet(COIN_LOG)); if (raw && Array.isArray(raw.logs)) list = raw.logs; } catch (e) { }
    if (sid != null && sid !== '') list = list.filter(function (x) { return String(x.sid) === String(sid); });
    return list.slice(0, n || 20);
  }

  /* ----------------------------------------------------------- 학생 명부 */
  function studentsDoc() {
    var d = parse(lsGet(STU));
    if (!d || !Array.isArray(d.students)) return { students: [] };
    return d;
  }
  function studentList() {
    return studentsDoc().students.filter(function (s) { return s && s.id; });
  }
  function findStudent(id) {
    if (id == null || id === '') return null;
    var l = studentList();
    for (var i = 0; i < l.length; i++) if (String(l[i].id) === String(id)) return l[i];
    return null;
  }
  function activeId() {
    var l = studentList();
    if (!l.length) return 'guest';
    /* 기준은 학생 명부(gns-students-v1)의 selected — math-3d · world 와 같은 값 */
    var sel = studentsDoc().selected;
    if (sel && findStudent(sel)) return String(sel);
    var ov = String(lsGet(ACTIVE) == null ? '' : lsGet(ACTIVE)).replace(/^"|"$/g, '').trim();
    if (ov && findStudent(ov)) return String(ov);
    return String(l[0].id);
  }
  function setActive(id) {
    var st = findStudent(id);
    if (!st) return false;
    var sid = String(st.id);
    lsSet(ACTIVE, sid);
    var d = studentsDoc();
    if (String(d.selected || '') !== sid) {          /* math-3d · world 와 같은 명부를 쓴다 */
      d.selected = sid;
      d.exportedAt = new Date().toISOString();
      lsSet(STU, JSON.stringify(d));
    }
    ensure();                                         /* 옮길 자료가 있으면 이 학생에게 */
    emit();
    return true;
  }
  function activeStudent() { var st = findStudent(activeId()); return st ? { id: String(st.id), name: st.name || '', grade: st.grade || '' } : null; }

  /* ----------------------------------------------------------- 상태 모양 */
  function defaultDef() { return { cleared: {}, chapter: 1, diff: 'normal' }; }
  function defaultState() {
    return {
      v: 2, coins: 0, xp: 0,
      pet: { species: 'dragon', lv: 1, name: '청룡', icon: '🐉' },
      wins: 0, pvpWins: 0, battleClears: 0, defenseWave: 0, coopClears: 0,
      owned: {}, def: defaultDef(), cosmetics: { owned: {} }, updated: 0
    };
  }
  function normDef(raw) {
    var d = isObj(raw) ? raw : {};
    var out = { cleared: isObj(d.cleared) ? d.cleared : {}, chapter: clamp(num(d.chapter, 1), 1, 7), diff: 'normal' };
    if (d.diff === 'easy' || d.diff === 'hard') out.diff = d.diff;
    return out;
  }
  function normOwned(raw) {
    var o = {};
    if (isObj(raw)) {
      Object.keys(raw).forEach(function (id) {
        var v = raw[id];
        if (!isObj(v)) return;
        o[id] = { lv: clamp(num(v.lv, 1), 1, MAX_LV), star: clamp(num(v.star, 1), 1, MAX_STAR) };
        /* 코인으로 산 표시(buy)가 있는 것만 보유로 친다 — 2026-12-25 이전 보유는 공짜 6명과 원장님이 시험 삼아 산 것이라 모두 비웠다 */
        if (!v.buy) { delete o[id]; return; }
        o[id].buy = 1;
        /* 🏙 3D 대도시에서 이 캐릭터가 사는 층(학년 섬 id) — 산 순간의 학년, 3D 에서 옮기면 바뀐다 */
        if (typeof v.floor === 'string' && /^[a-z][a-z0-9]{0,5}$/.test(v.floor)) o[id].floor = v.floor;
      });
    }
    STARTER.forEach(function (id) { if (!o[id]) o[id] = { lv: 1, star: 1 }; });
    return o;
  }
  /* 🎖 대표 캐릭터 — 108 상점(shop-proto)에서 장착한 위인.
     3D(math-3d)의 학생 캐릭터가 이 위인의 속성 색 휘장을 달고 걷는다.
     지갑의 다른 값과 마찬가지로 학생별로 따로 저장된다. */
  function normRep(raw) {
    if (!isObj(raw)) return null;
    var id = (typeof raw.id === 'string' && /^[a-z0-9_]{1,24}$/.test(raw.id)) ? raw.id : '';
    if (!id) return null;
    return {
      id: id,
      name: String(raw.name == null ? '' : raw.name).slice(0, 20),
      color: /^#[0-9a-f]{6}$/i.test(String(raw.color || '')) ? String(raw.color).toLowerCase() : '',
      elem: /^(fire|water|grass|light|dark)$/.test(String(raw.elem || '')) ? String(raw.elem) : '',
      stage: clamp(num(raw.stage, 1), 1, 5),
      star: clamp(num(raw.star, 1), 1, MAX_STAR),
      lv: clamp(num(raw.lv, 1), 1, MAX_LV),
      at: +raw.at || 0
    };
  }
  function norm(raw) {
    var s = Object.assign(defaultState(), isObj(raw) ? raw : {});
    s.rep = normRep(s.rep);
    ['coins', 'xp', 'wins', 'pvpWins', 'battleClears', 'defenseWave', 'coopClears'].forEach(function (k) {
      s[k] = Math.max(0, num(s[k], 0));
    });
    s.owned = normOwned(s.owned);
    if (s.rep && !s.owned[s.rep.id]) s.rep = null;   /* 이제 보유가 아닌 위인은 대표에서도 내린다 */
    var p = isObj(s.pet) ? s.pet : {};
    /* 펫 종 — 사신수 4종 + 12간지 12종 + 큐티 펫 6종 (예전 여우/드래곤/부엉이는 새 종으로 옮긴다) */
    var LEGACY_PET = { fox: 'tiger', owl: 'phoenix', dragon: 'dragon' };
    var sp = (typeof p.species === 'string' && /^[a-z][a-z_]{1,31}$/.test(p.species)) ? p.species : 'dragon';
    var moved = !!LEGACY_PET[sp];
    if (moved) sp = LEGACY_PET[sp];
    var DEF_SP = { tiger: '백호', phoenix: '주작', tortoise: '현무', dragon: '청룡',
      strawberry_bunny: '딸기토끼', macaron_cat: '마카롱냥', starlight_unicorn: '별빛유니콘',
      sakura_fox: '벚꽃여우', mermaid_seahorse: '인어해마', cotton_alpaca: '솜사탕알파카' };
    var DEF_IC = { tiger: '🐯', phoenix: '🐦‍🔥', tortoise: '🐢', dragon: '🐉',
      strawberry_bunny: '🍓', macaron_cat: '🐱', starlight_unicorn: '🦄',
      sakura_fox: '🦊', mermaid_seahorse: '🧜‍♀️', cotton_alpaca: '🦙' };
    s.pet = {
      species: sp,
      lv: clamp(num(p.lv, 1), 1, 9),
      name: String((moved ? '' : p.name) || DEF_SP[sp] || '펫'),
      icon: String((moved ? '' : p.icon) || DEF_IC[sp] || '🐾'),
      coinPct: (typeof p.coinPct === 'number') ? p.coinPct : undefined
    };
    if (s.pet.coinPct === undefined) delete s.pet.coinPct;
    s.def = normDef(s.def);
    var cw = isObj(s.cosmetics) ? s.cosmetics : {};
    var owned = {};
    if (isObj(cw.owned)) {
      Object.keys(cw.owned).forEach(function (id) { if (cosItem(id) && cw.owned[id]) owned[id] = true; });
    }
    s.cosmetics = { owned: owned };
    return s;
  }

  /* ----------------------------------------------------------- 저장소 */
  var boxCache = { raw: null, box: null };
  function loadBox() {
    var raw = lsGet(KEY);
    if (boxCache.raw === raw && boxCache.box) return boxCache.box;
    var b = parse(raw);
    if (!isObj(b)) b = { v: 1, byStudent: {} };
    if (!isObj(b.byStudent)) b.byStudent = {};
    boxCache = { raw: raw, box: b };
    return b;
  }
  function saveBox(b) {
    b.v = 1;
    b.updated = Date.now();
    var raw = JSON.stringify(b);
    var ok = lsSet(KEY, raw);
    boxCache = { raw: raw, box: b };
    if (!ok) {
      /* 저장공간(quota)이 꽉 찬 경우 — 화면들이 조용히 지나가지 않게 알린다 */
      try { document.dispatchEvent(new CustomEvent('gns:storage-full', { detail: { key: KEY } })); } catch (e) { }
      try { console.warn('GNS 지갑을 저장하지 못했습니다 (localStorage quota)'); } catch (e) { }
    }
    return b;
  }
  /* 예전 공용 지갑 · 디펜스 · 펫 방에 남은 자료를 새 상태로 옮긴다 */
  function importLegacyState(legacy) {
    var s = norm(legacy);
    var d = parse(lsGet(DEF_KEY));
    if (isObj(d)) s.def = normDef(d);
    return s;
  }
  function ensure() {
    var b = loadBox(), aid = activeId(), dirty = false;
    if (aid === 'guest') {
      /* 학생이 없을 때만, 그리고 아직 한 번도 옮기지 않았을 때만 옛 공용 지갑을 물려받는다 */
      if (!b.byStudent.guest && !b.migrated) {
        var lg = parse(lsGet(LEGACY));
        if (lg) { b.byStudent.guest = importLegacyState(lg); dirty = true; }
      }
    } else if (!b.byStudent[aid]) {
      if (b.byStudent.guest) {                        /* 학생 없이 쌓은 자료 → 첫 학생에게 */
        b.byStudent[aid] = b.byStudent.guest;
        delete b.byStudent.guest;
        b.migrated = { to: aid, from: 'guest', at: Date.now() };
        dirty = true;
      } else if (!b.migrated) {                       /* 옛 공용 지갑은 최초 1회만 옮긴다 */
        var lg2 = parse(lsGet(LEGACY));
        if (lg2) {
          b.byStudent[aid] = importLegacyState(lg2);
          b.migrated = { to: aid, from: LEGACY, at: Date.now() };
          dirty = true;
        }
      }
    }
    if (dirty) saveBox(b);
    return b;
  }
  function record(id) {
    var b = ensure(), sid = id == null ? activeId() : String(id);
    return b.byStudent[sid] ? norm(b.byStudent[sid]) : null;
  }
  function state() {
    var r = record();
    return r || norm(null);
  }
  /* 구버전 화면 호환용 거울 — 지금 학생의 상태를 gns_shared_v1 에 그대로 비춘다 */
  function mirror(rec) {
    var who = activeStudent();
    var out = Object.assign({}, rec, {
      v: 1, at: new Date().toISOString(), updated: Date.now(),
      source: 'gns-wallet · 학생별 지갑', mirrorOf: who ? who.id : 'guest',
      student: who ? { id: who.id, name: who.name, grade: who.grade } : null
    });
    lsSet(LEGACY, JSON.stringify(out));
    return out;
  }
  /* 🏙 구매 층 도장 — 새로 생긴 캐릭터에는 그 학생의 지금 학년 층을 적고,
     레벨업·승급처럼 {lv,star}만 다시 쓰는 경로에서도 예전 층을 잃지 않게 이어 준다 */
  function stampFloors(sid, prev, rec) {
    if (!rec || !isObj(rec.owned)) return;
    var po = (prev && isObj(prev.owned)) ? prev.owned : null;
    var st = findStudent(sid), g = st && typeof st.grade === 'string' ? st.grade : '';
    Object.keys(rec.owned).forEach(function (id) {
      var o = rec.owned[id];
      if (!o || o.floor) return;
      var p = po ? po[id] : null;
      if (p && typeof p.floor === 'string' && p.floor) { o.floor = p.floor; return; }
      if (!p && po && g && STARTER.indexOf(id) < 0) o.floor = g;   /* 이번에 새로 산 캐릭터 */
    });
  }
  /* 화면이 열릴 때 같은 내용을 다시 적는 일이 있다 — 내용이 그대로면 '바뀐 시각'을 올리지 않아 서버에 또 올리지 않는다 (2026-12-24) */
  function stampTime(prev, rec) {
    var same = false, flat = function (o) { return JSON.stringify(Object.assign({}, o, { updated: 0, at: 0, source: 0 })); };
    if (isObj(prev) && num(prev.updated, 0) > 0) {
      try { same = flat(norm(prev)) === flat(rec); } catch (e) { }
    }
    if (same) { if (prev.at !== undefined) rec.at = prev.at; if (prev.source !== undefined) rec.source = prev.source; }
    rec.updated = same ? prev.updated : Date.now();
  }
  function write(s, why) {
    var b = ensure(), aid = activeId();
    var rec = norm(Object.assign({}, s));
    stampFloors(aid, b.byStudent[aid], rec);
    stampTime(b.byStudent[aid], rec);
    coinLogDiff(aid, b.byStudent[aid], rec, why);
    b.byStudent[aid] = rec;
    saveBox(b);
    mirror(rec);
    emit();
    cloudTouch();
    return rec;
  }
  function writeOf(id, s, why) {
    var b = ensure(), sid = String(id);
    var rec = norm(Object.assign({}, s));
    stampFloors(sid, b.byStudent[sid], rec);
    stampTime(b.byStudent[sid], rec);
    coinLogDiff(sid, b.byStudent[sid], rec, why);
    b.byStudent[sid] = rec;
    saveBox(b);
    if (sid === activeId()) mirror(rec);
    emit();
    cloudTouch();
    return rec;
  }
  function exists() {
    var b = ensure();
    return !!b.byStudent[activeId()];
  }

  /* ----------------------------------------------------------- 🎖 대표 캐릭터 */
  function repOf(sid) {
    var r = record(sid);
    return (r && r.rep) ? Object.assign({}, r.rep) : null;
  }
  function setRep(rep, sid) {
    var id = sid == null ? activeId() : String(sid);
    var r = record(id);
    if (!r) return { ok: false, reason: 'student' };
    var next = Object.assign({}, r);
    var v = normRep(rep);
    if (v) next.rep = v; else delete next.rep;
    var saved = writeOf(id, next, 'rep');
    return { ok: true, rep: saved ? (saved.rep || null) : null };
  }

  /* ----------------------------------------------------------- 디펜스 챕터 (학생별) */
  function defGet() {
    var r = record();
    return normDef(r ? r.def : null);
  }
  function defSet(v) {
    var r = state();
    r.def = normDef(v);
    return write(r);
  }

  /* ----------------------------------------------------------- 펫 아지트 방 (학생별) */
  function roomKey(name) { return name + '::' + activeId(); }
  function roomRead(name) {
    var k = roomKey(name), raw = lsGet(k);
    if (raw != null) return parse(raw);
    var b = loadBox();
    if (b.migrated && String(b.migrated.to) === activeId()) {   /* 옮긴 학생만 예전 방을 물려받는다 */
      var lg = lsGet(name);
      if (lg != null) { lsSet(k, lg); return parse(lg); }
    }
    return null;
  }
  function roomWrite(name, val) {
    var ok = lsSet(roomKey(name), JSON.stringify(val));
    cloudTouch();
    return ok;
  }
  function roomClear(name) { try { localStorage.removeItem(roomKey(name)); } catch (e) { } }

  /* ----------------------------------------------------------- 알림 */
  function emit() {
    for (var i = 0; i < listeners.length; i++) {
      try { listeners[i](state()); } catch (e) { }
    }
  }
  function on(fn) {
    if (typeof fn !== 'function') return function () { };
    listeners.push(fn);
    return function () { var i = listeners.indexOf(fn); if (i >= 0) listeners.splice(i, 1); };
  }
  window.addEventListener('storage', function (e) {
    if (!e.key) { emit(); return; }
    if (e.key === KEY || e.key === LEGACY || e.key === STU || e.key === ACTIVE) { repaintSwitcher(); emit(); }
  });

  /* ----------------------------------------------------------- Supabase 동기화 */
  var cb = { busy: false, timer: null, tick: null, state: 'off', msg: '', sig: '', upd: '' };
  function cloudNormUrl(v) {
    var s = String(v == null ? '' : v).trim();
    if (!s) return '';
    s = s.replace(/\s+/g, '').replace(/\/+$/, '');
    s = s.replace(/\/rest\/v1(\/.*)?$/i, '');
    if (!/^https?:\/\//i.test(s)) s = 'https://' + s;
    return s;
  }
  function cloudCfg() {
    var raw = parse(lsGet(CLOUD_CFG)) || {};
    return { url: cloudNormUrl(raw.url), key: String(raw.key == null ? '' : raw.key).trim() };
  }
  function cloudConfigured() { var c = cloudCfg(); return !!(c.url && c.key); }
  function cloudHeaders(key, extra) {
    return Object.assign({ apikey: key, Authorization: 'Bearer ' + key, 'Content-Type': 'application/json' }, extra || {});
  }
  function fetchTimeout(url, opt, ms) {
    var ctl = new AbortController();
    var t = setTimeout(function () { ctl.abort(); }, ms);
    opt = opt || {}; opt.signal = ctl.signal;
    return fetch(url, opt).then(function (r) { clearTimeout(t); return r; }, function (e) { clearTimeout(t); throw e; });
  }
  function cloudErr(status, text) {
    if (status === 401 || status === 403) return '키가 맞지 않거나 표 정책(RLS)이 막았습니다 (HTTP ' + status + ')';
    if (status === 404) return 'gns_state 표가 없습니다 (HTTP 404)';
    var m = '';
    try { var j = JSON.parse(text); m = (j && (j.message || j.hint)) || ''; } catch (e) { m = String(text || ''); }
    return 'HTTP ' + status + (m ? ' · ' + String(m).replace(/\s+/g, ' ').slice(0, 120) : '');
  }
  function cloudPull() {
    var c = cloudCfg();
    var url = c.url + '/rest/v1/' + CLOUD_TABLE + '?id=eq.' + encodeURIComponent(CLOUD_ROW) + '&select=students,updated_at';
    return fetchTimeout(url, { method: 'GET', headers: cloudHeaders(c.key), cache: 'no-store' }, 12000)
      .then(function (r) {
        if (!r.ok) return r.text().catch(function () { return ''; }).then(function (t) { throw new Error(cloudErr(r.status, t)); });
        return r.json().then(function (l) { return (Array.isArray(l) && l[0]) ? l[0] : null; });
      });
  }
  /* 🪶 바뀌었나 확인용 — 서버의 updated_at(약 48B)만 본다. 응답이 없거나 실패하면 null(→ 기존처럼 본문 받기) */
  function cloudHead() {
    var c = cloudCfg();
    if (!c.url || !c.key) return Promise.resolve(null);
    var url = c.url + '/rest/v1/' + CLOUD_TABLE + '?id=eq.' + encodeURIComponent(CLOUD_ROW) + '&select=updated_at';
    return fetchTimeout(url, { method: 'GET', headers: cloudHeaders(c.key), cache: 'no-store' }, 8000)
      .then(function (r) {
        if (!r.ok) return null;
        return r.json().then(function (l) { var row = Array.isArray(l) && l[0]; return (row && row.updated_at) ? String(row.updated_at) : null; }, function () { return null; });
      }, function () { return null; });
  }
  function cloudDoc() {
    var b = loadBox();
    var by = {};
    Object.keys(b.byStudent).forEach(function (sid) { by[sid] = norm(b.byStudent[sid]); });
    return { v: 1, app: 'GNS 학생별 게임 지갑', sharedByStudent: by, updated: new Date().toISOString() };
  }
  function cloudPush() {
    var c = cloudCfg(), sent = new Date().toISOString();
    var body = JSON.stringify({
      id: CLOUD_ROW, students: cloudDoc(), exams: { v: 1, records: [] }, updated_at: sent
    });
    /* 돌려받을 것은 updated_at 한 칸뿐(약 50B) — 행 전체(52KB)를 돌려받지 않는다 */
    return fetchTimeout(c.url + '/rest/v1/' + CLOUD_TABLE + '?on_conflict=id&select=updated_at', {
      method: 'POST',
      headers: cloudHeaders(c.key, { Prefer: 'resolution=merge-duplicates,return=representation' }),
      body: body
    }, 15000).then(function (r) {
      return r.text().catch(function () { return ''; }).then(function (t) {
        if (!r.ok) throw new Error(cloudErr(r.status, t));
        var row = null; try { var j = JSON.parse(t); row = Array.isArray(j) ? j[0] : j; } catch (e) { }
        return (row && row.updated_at) ? String(row.updated_at) : sent;
      });
    });
  }
  /* 서버에서 받은 학생별 상태를 합친다 — 학생마다 updated 가 더 새것을 남긴다 */
  function cloudMerge(row) {
    var doc = row && isObj(row.students) ? row.students : null;
    var remote = doc && isObj(doc.sharedByStudent) ? doc.sharedByStudent : null;
    if (!remote) return 0;
    var b = loadBox(), n = 0;
    Object.keys(remote).forEach(function (sid) {
      var r = remote[sid];
      if (!isObj(r)) return;
      var mine = b.byStudent[sid];
      if (!mine || num(r.updated, 0) > num(mine.updated, 0)) {
        b.byStudent[sid] = norm(r);
        n++;
      }
    });
    if (n) {
      saveBox(b);
      var aid = activeId(), live = b.byStudent[aid];
      if (live) mirror(norm(live));
      emit();
    }
    return n;
  }
  function cloudSig() {
    var s = '';
    try { s = JSON.stringify(cloudDoc().sharedByStudent); } catch (e) { s = ''; }
    /* 전체 문자열 해시 — 중간 학생의 코인만 바뀌어도 지문이 달라진다 */
    return s.length + '|' + fnv1a(s).toString(16).padStart(8, '0');
  }
  /* 🪶 마지막으로 서버와 맞춘 상태를 이 기기에 함께 적어 둔다 — 화면을 옮기거나 창을 여러 개 띄워도
     지갑(52KB)을 창마다 다시 받고 다시 올리지 않는다 (2026-12-24 Supabase 전송량) */
  var CLOUD_META = 'gns-wallet-cloud-meta-v1';
  function metaRead() { var m = parse(lsGet(CLOUD_META)); return (isObj(m) && m.url === cloudCfg().url) ? m : null; }
  function metaLoad() { var m = metaRead(); if (m) { cb.sig = String(m.sig || ''); cb.upd = String(m.upd || ''); } return m; }
  function metaSave() { lsSet(CLOUD_META, JSON.stringify({ url: cloudCfg().url, sig: cb.sig, upd: cb.upd, at: Date.now() })); }
  /* 다른 창이 방금 맞췄고 그 뒤로 바뀐 것이 없으면 이 창은 쉬어도 된다 */
  function metaFresh() { var m = metaLoad(); return !!(m && cb.sig && Math.abs(Date.now() - num(m.at, 0)) < CLOUD_EVERY - 8000 && cloudSig() === cb.sig); }
  /* 서버 것보다 이 기기 것이 새로운 학생이 있나 (다른 기기가 옛것으로 덮었을 때 다시 올리려고) */
  function localAhead(row) {
    var r = row && isObj(row.students) && isObj(row.students.sharedByStudent) ? row.students.sharedByStudent : {}, by = loadBox().byStudent;
    return Object.keys(by).some(function (sid) { return !isObj(r[sid]) || num(by[sid].updated, 0) > num(r[sid].updated, 0); });
  }
  function cloudSync() {
    if (!cloudConfigured()) { cb.state = 'off'; return Promise.resolve({ ok: false, reason: 'nocfg' }); }
    if (cb.busy) return Promise.resolve({ ok: false, reason: 'busy' });
    cb.busy = true;
    metaLoad();
    /* 🪶 서버 updated_at 확인 — 마지막으로 받은 값과 같고 이 기기에서 바꾼 것이 없으면 본문(52KB)은 받지 않는다 (2026-12-24) */
    var dirty0 = !cb.sig || cloudSig() !== cb.sig;
    var changed0 = !!cb.sig && dirty0;
    var pre = (!dirty0 && cb.upd) ? cloudHead().then(function (h) { return (!!h && h === cb.upd) ? 'same' : ''; }) : Promise.resolve('');
    return pre.then(function (same) {
      if (same === 'same') { metaSave(); return; }
      return cloudPull().then(function (row) {
        var merged = cloudMerge(row);
        var sig = cloudSig();
        var upd = (row && row.updated_at) ? String(row.updated_at) : '';
        if (!row || localAhead(row) || (changed0 && !merged)) {
          return cloudPush().then(function (u) { cb.sig = sig; cb.upd = u || upd; metaSave(); });   /* 올리는 사이 바뀐 것은 다음에 또 올라간다 */
        }
        cb.sig = sig; cb.upd = upd; metaSave();
      });
    }).then(function () {
      cb.busy = false; cb.state = 'ok'; cb.msg = '';
      return { ok: true };
    }, function (e) {
      cb.busy = false; cb.state = 'err'; cb.msg = String((e && e.message) || e);
      return { ok: false, reason: 'error', error: cb.msg };
    });
  }
  function cloudTouch() {
    if (!cloudConfigured()) return;
    clearTimeout(cb.timer);
    cb.timer = setTimeout(function () {
      if (typeof document !== 'undefined' && document.hidden) return;
      metaLoad();
      if (cb.sig && cloudSig() === cb.sig) return;      /* 달라진 것이 없으면 올리지 않는다 */
      cloudSync();
    }, 1600);
  }
  function cloudStart() {
    if (!cloudConfigured()) return;
    setTimeout(function () { if (!metaFresh()) cloudSync(); }, 400);
    if (cb.tick) clearInterval(cb.tick);
    cb.tick = setInterval(function () {
      if (typeof document !== 'undefined' && document.hidden) return;
      if (!cloudConfigured() || cb.busy || metaFresh()) return;
      cloudSync();
    }, CLOUD_EVERY);
  }

  /* ----------------------------------------------------------- 학생 전환 칩 (게임 상단 바) */
  function mountSwitcher() {
    var nav = document.getElementById('gnsNav');
    if (!nav || document.getElementById('gsStudentSel')) return;
    var wrap = document.createElement('label');
    wrap.className = 'gstu';
    wrap.title = '이 기기의 활성 학생 — 여기서 바꾸면 코인·위인·펫·챕터가 그 학생 것으로 바뀝니다';
    var ic = document.createElement('span');
    ic.className = 'gstu-ic'; ic.setAttribute('aria-hidden', 'true'); ic.textContent = '👦';
    var sel = document.createElement('select');
    sel.id = 'gsStudentSel';
    sel.setAttribute('aria-label', '활성 학생 선택');
    wrap.appendChild(ic); wrap.appendChild(sel);
    var coin = nav.querySelector('.gcoin');
    if (coin && coin.parentNode === nav) nav.insertBefore(wrap, coin);
    else nav.appendChild(wrap);
    if (!document.getElementById('gsWalletCss')) {
      var css = document.createElement('style');
      css.id = 'gsWalletCss';
      css.textContent =
        '#gnsNav .gstu{flex:0 0 auto; display:inline-flex; align-items:center; gap:2px; height:21px; padding:0 2px 0 5px;' +
        'border-radius:999px; background:rgba(255,255,255,.07); border:1px solid rgba(255,255,255,.12); max-width:96px}' +
        '#gnsNav .gstu-ic{font-size:10px; line-height:1}' +
        '#gnsNav .gstu select{appearance:none; -webkit-appearance:none; border:0; background:transparent; color:#EADFF6;' +
        'font:inherit; font-size:9.5px; font-weight:900; max-width:76px; height:19px; padding:0 2px; outline:none}' +
        '#gnsNav .gstu select:focus-visible{outline:2px solid #E7B84F; outline-offset:1px}';
      document.head.appendChild(css);
    }
    sel.addEventListener('change', function () {
      var want = sel.value;
      function go() {
        if (setActive(want)) {
          try { document.dispatchEvent(new CustomEvent('gns:student-change', { detail: { id: want } })); } catch (e) { }
          emit();
        }
        repaintSwitcher();
      }
      /* 부스 설정: 학생이 마음대로 다른 학생 지갑으로 넘어가지 못하게 (원장님 설정에서 켜는 선택) */
      if (adminCfg().lockSwitch && !isAdmin()) {
        repaintSwitcher();
        requireAdmin({ sub: '학생을 바꾸려면 원장님 PIN이 필요합니다.' }, go);
        return;
      }
      go();
    });
    repaintSwitcher();
  }
  function repaintSwitcher() {
    var sel = document.getElementById('gsStudentSel');
    if (!sel) return;
    var l = studentList(), aid = activeId();
    var html = l.map(function (s) {
      return '<option value="' + String(s.id).replace(/"/g, '&quot;') + '"' + (String(s.id) === aid ? ' selected' : '') + '>' +
        String(s.name || '이름 없음').replace(/[<>&]/g, '') + '</option>';
    }).join('');
    if (!html) html = '<option value="">학생 없음</option>';
    if (sel.innerHTML !== html) sel.innerHTML = html;
    sel.disabled = !l.length;
    sel.value = l.length ? aid : '';
  }

  /* =========================================================== 원장 PIN 잠금
     · 4자리 PIN은 해시(FNV-1a)로만 남긴다. 처음 값(9393)으로는 원장 모드가 열리지 않고 새 PIN을 정해야 열린다.
       자리 수가 짧으니 부스에서 남의 설정·코인을 못 건드리게 하는 잠금이지, 계정 보안은 아니다.
     · 원장 인증은 기본이 탭을 닫으면 풀리는 sessionStorage. '12시간 유지'를 켜면 localStorage.
     · 학생 전환(설정에서 켤 때) · 점수 수정 · 강제 확정 · world 잠금 해제 · 코인 조정 · 학생 명부는
       이 인증을 거친다.
     ============================================================ */
  var ADMIN_KEY = 'gns-admin-v1';
  var ADMIN_SESS = 'gns-admin-session';
  var ADMIN_KEEP = 'gns-admin-keep';
  var ADMIN_KEEP_MS = 12 * 60 * 60 * 1000;
  var DEFAULT_PIN = '9393';
  /* 틀린 횟수·잠금 시각은 localStorage 에 남긴다 — 새로고침으로 횟수를 지울 수 없게.
     5번 틀릴 때마다 30초 → 2분 → 10분 → 30분으로 잠금이 길어진다. */
  var ADMIN_FAIL = 'gns-admin-fail';
  var pinFail = (function () {
    var f = parse(lsGet(ADMIN_FAIL)) || {};
    return { n: num(f.n, 0), until: num(f.until, 0), lv: num(f.lv, 0) };
  })();
  function pinFailSave() { lsSet(ADMIN_FAIL, JSON.stringify(pinFail)); }
  var PIN_LOCK_STEPS = [30000, 120000, 600000, 1800000];
  /* 너무 쉬운 PIN(기본값·같은 숫자·연속 숫자)은 새 PIN으로 받지 않는다 */
  function weakPin(p) {
    p = String(p || '');
    if (p === DEFAULT_PIN || /^(\d)\1{3}$/.test(p)) return true;
    return '0123456789 9876543210'.indexOf(p) >= 0;
  }

  function ssGet(k) { try { return sessionStorage.getItem(k); } catch (e) { return null; } }
  function ssSet(k, v) { try { sessionStorage.setItem(k, v); return true; } catch (e) { return false; } }
  function ssDel(k) { try { sessionStorage.removeItem(k); } catch (e) { } }
  function pinHash(v) {
    var s = 'gns.9393::' + String(v == null ? '' : v), h = 0x811c9dc5;
    for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193) >>> 0; }
    return ('00000000' + h.toString(16)).slice(-8);
  }
  function adminCfg() {
    var raw = parse(lsGet(ADMIN_KEY)) || {};
    var hash = (typeof raw.hash === 'string' && /^[0-9a-f]{8}$/.test(raw.hash)) ? raw.hash : pinHash(DEFAULT_PIN);
    return {
      hash: hash,
      custom: !!raw.custom || hash !== pinHash(DEFAULT_PIN),
      keep: !!raw.keep,
      /* 부스 기본값 — 학생이 마음대로 다른 학생 지갑으로 넘어가지 못하게 잠근다 (원장님이 끌 수 있다) */
      lockSwitch: (raw.lockSwitch === undefined || raw.lockSwitch === null) ? true : !!raw.lockSwitch,
      confirmPin: !!raw.confirmPin,
      /* 🖥 원장님 PC — 이 기기는 원장님만 쓰는 컴퓨터. 탭을 옮겨도·자리를 비워도 12시간 동안 PIN을 다시 묻지 않는다 */
      desk: !!raw.desk,
      at: num(raw.at, 0)
    };
  }
  function adminSave(patch) {
    var c = adminCfg();
    var o = { hash: c.hash, custom: c.custom, keep: c.keep, lockSwitch: c.lockSwitch, confirmPin: c.confirmPin, desk: c.desk, at: c.at };
    if (patch) Object.assign(o, patch);
    lsSet(ADMIN_KEY, JSON.stringify(o));
    adminEvent(isAdmin());
    return o;
  }
  function adminEvent(on) {
    try { document.dispatchEvent(new CustomEvent('gns:admin-change', { detail: { admin: !!on } })); } catch (e) { }
  }
  function isAdmin() {
    if (ssGet(ADMIN_SESS)) return true;
    var c = adminCfg();
    if (c.keep || c.desk) { var t = +lsGet(ADMIN_KEEP) || 0; if (t > Date.now()) return true; }
    return false;
  }
  function grantAdmin(keep) {
    ssSet(ADMIN_SESS, String(Date.now()));
    lsSet(ADMIN_KEEP, (keep || adminCfg().desk) ? String(Date.now() + ADMIN_KEEP_MS) : '0');
    adminEvent(true);
    idleReset();
  }
  function lockAdmin() {
    ssDel(ADMIN_SESS);
    lsSet(ADMIN_KEEP, '0');
    clearTimeout(idleTimer); idleTimer = 0;
    adminEvent(false);
  }

  /* ---------- ⏱ 무조작 3분 자동 잠금 ----------
     원장 모드로 열어 둔 채 자리를 떠나도 부스에 원장 권한이 남지 않게 한다.
     (탭을 닫으면 sessionStorage 가 사라지므로 그때도 풀린다) */
  var IDLE_MS = 3 * 60 * 1000;
  var idleTimer = 0;
  function idleReset() {
    if (idleTimer) { clearTimeout(idleTimer); idleTimer = 0; }
    if (!isAdmin()) return;
    if (adminCfg().desk) return;              /* 🖥 원장님 PC — 무조작 잠금 없음 (🔒 잠그기 버튼으로만 잠근다) */
    idleTimer = setTimeout(function () {
      idleTimer = 0;
      if (!isAdmin()) return;
      lockAdmin();
      try { document.dispatchEvent(new CustomEvent('gns:admin-idle-lock')); } catch (e) { }
    }, IDLE_MS);
  }
  if (typeof document !== 'undefined' && document.addEventListener) {
    ['pointerdown', 'keydown', 'touchstart', 'input', 'wheel'].forEach(function (ev) {
      document.addEventListener(ev, function () { if (isAdmin()) idleReset(); }, { passive: true, capture: true });
    });
  }
  /* 🖥 원장님 PC — 다른 탭에서 열거나 잠그면 이 탭도 바로 따라간다 */
  if (typeof window !== 'undefined' && window.addEventListener) {
    window.addEventListener('storage', function (ev) {
      if (!ev || ev.key !== ADMIN_KEEP) return;
      var t = +ev.newValue || 0;
      if (t > Date.now()) { if (adminCfg().desk) { adminEvent(true); idleReset(); } }
      else { ssDel(ADMIN_SESS); clearTimeout(idleTimer); idleTimer = 0; adminEvent(false); }
    });
  }
  function checkPin(v) { return pinHash(String(v == null ? '' : v).replace(/\D/g, '')) === adminCfg().hash; }
  function setPin(current, next) {
    if (!checkPin(current)) return { ok: false, reason: 'current' };
    if (!/^\d{4}$/.test(String(next == null ? '' : next))) return { ok: false, reason: 'format' };
    if (weakPin(next)) return { ok: false, reason: 'weak' };
    adminSave({ hash: pinHash(String(next)), custom: true, at: Date.now() });
    return { ok: true };
  }

  /* ---------- PIN 입력 창 (두 화면 어디에나 얹히는 독립 레이어) ---------- */
  var adminCssDone = false;
  function adminCss() {
    if (adminCssDone || typeof document === 'undefined' || document.getElementById('gnsAdminCss')) { adminCssDone = true; return; }
    var css = document.createElement('style');
    css.id = 'gnsAdminCss';
    css.textContent =
      '.gp-wrap{position:fixed;inset:0;z-index:90000;display:flex;align-items:center;justify-content:center;padding:18px}' +
      '.gp-veil{position:absolute;inset:0;background:rgba(7,11,20,.62);-webkit-backdrop-filter:blur(3px);backdrop-filter:blur(3px)}' +
      '.gp-card{position:relative;width:min(340px,100%);border-radius:18px;padding:17px 17px 14px;box-sizing:border-box;' +
      'background:linear-gradient(165deg,#1C2437,#12172a 72%);border:1px solid rgba(231,184,79,.4);color:#F4EFF9;' +
      'box-shadow:0 24px 60px rgba(0,0,0,.55),inset 0 1px 0 rgba(255,255,255,.07);font-family:inherit}' +
      '.gp-head{display:flex;align-items:center;justify-content:space-between;gap:8px}' +
      '.gp-head b{font-size:14px;font-weight:900;letter-spacing:.2px}' +
      '.gp-x{border:0;background:transparent;color:#9FA9C0;font-size:15px;line-height:1;cursor:pointer;padding:5px 7px;border-radius:8px}' +
      '.gp-sub{margin:7px 0 12px;font-size:11.5px;line-height:1.55;color:#AEB8CD;font-weight:600;word-break:keep-all}' +
      '.gp-in{width:100%;box-sizing:border-box;height:52px;border-radius:12px;border:1px solid rgba(255,255,255,.18);' +
      'background:rgba(255,255,255,.06);color:#fff;text-align:center;font-size:24px;letter-spacing:10px;text-indent:10px;' +
      'font-weight:900;outline:none;font-family:inherit}' +
      '.gp-in:focus{border-color:#E7B84F;box-shadow:0 0 0 3px rgba(231,184,79,.22)}' +
      '.gp-err{min-height:15px;margin:7px 2px 0;font-size:11px;font-weight:800;color:#FF9A85}' +
      '.gp-keep{display:flex;align-items:center;gap:7px;margin:6px 2px 13px;font-size:11px;font-weight:700;color:#C3CCDE;cursor:pointer}' +
      '.gp-keep input{width:15px;height:15px;accent-color:#E7B84F}' +
      '.gp-keep.gp-desk{align-items:flex-start;line-height:1.55;margin-top:-5px;padding:8px 9px;border:1px solid rgba(231,184,79,.45);border-radius:10px;background:rgba(231,184,79,.08)}' +
      '.gp-keep.gp-desk input{flex:0 0 auto;margin-top:2px}.gp-keep.gp-desk b{color:#F3D58A}' +
      '.gp-btns{display:flex;gap:8px}' +
      '.gp-btn{flex:1;height:42px;border-radius:12px;border:1px solid rgba(255,255,255,.16);background:rgba(255,255,255,.05);' +
      'color:#E9EEF7;font-size:13px;font-weight:900;cursor:pointer;font-family:inherit}' +
      '.gp-btn.pri{border:0;background:linear-gradient(180deg,#F0C963,#D9A32C);color:#241B05}' +
      '.gp-shake{animation:gpShake .32s}' +
      '@keyframes gpShake{0%,100%{transform:translateX(0)}25%{transform:translateX(-6px)}75%{transform:translateX(6px)}}' +
      /* 학생 명부 (밝은·어두운 화면 공용) */
      '.gsm{font-size:12px;color:inherit}' +
      '.gsm-list{display:flex;flex-direction:column;gap:5px;max-height:190px;overflow:auto;margin-bottom:8px}' +
      '.gsm-row{display:flex;align-items:center;gap:8px;padding:7px 9px;border-radius:10px;' +
      'background:rgba(128,128,128,.11);border:1px solid rgba(128,128,128,.24)}' +
      '.gsm-nm{flex:1;font-weight:800;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
      '.gsm-gr{font-size:10.5px;font-weight:700;opacity:.72;flex:0 0 auto}' +
      '.gsm-del{flex:0 0 auto;border:1px solid rgba(214,86,62,.45);background:rgba(214,86,62,.1);color:#C9503A;' +
      'font-size:10.5px;font-weight:800;padding:3px 8px;border-radius:8px;cursor:pointer;font-family:inherit}' +
      '.gsm-none{margin:2px 0 8px;font-size:11.5px;opacity:.72;font-weight:700}' +
      '.gsm-add{display:flex;gap:5px;flex-wrap:wrap}' +
      '.gsm-name{flex:1 1 90px;min-width:0;height:34px;padding:0 9px;border-radius:9px;border:1px solid rgba(128,128,128,.4);' +
      'background:rgba(128,128,128,.1);color:inherit;font-size:12px;font-weight:700;font-family:inherit;outline:none}' +
      '.gsm-grade{flex:0 0 auto;height:34px;padding:0 6px;border-radius:9px;border:1px solid rgba(128,128,128,.4);' +
      'background:rgba(128,128,128,.1);color:inherit;font-size:11.5px;font-weight:800;font-family:inherit;outline:none}' +
      '.gsm-addbtn{flex:0 0 auto;height:34px;padding:0 12px;border-radius:9px;border:0;cursor:pointer;font-family:inherit;' +
      'background:linear-gradient(180deg,#F0C963,#D9A32C);color:#241B05;font-size:11.5px;font-weight:900}' +
      /* 학생 캐릭터(🎨) — 명부 썸네일 · 고르개 */
      '.gsm-row .gsm-av{flex:0 0 auto;width:24px;height:32px;border-radius:6px;background:rgba(128,128,128,.18)}' +
      '.gsm-row .gsm-art{flex:0 0 auto;border:1px solid rgba(242,200,104,.42);background:rgba(242,200,104,.12);color:inherit;' +
      'font-size:11px;line-height:1;padding:4px 6px;border-radius:8px;cursor:pointer;font-family:inherit;opacity:.9}' +
      '.gsm-row .gsm-art.on{background:rgba(242,200,104,.30);border-color:rgba(242,200,104,.9);opacity:1}' +
      '.gsm-avp{margin:-3px 0 5px;padding:0 0 0 4px}' +
      '.gsm-avp[hidden]{display:none}' +
      '.gsm-avt{display:block;margin:-2px 0 6px 4px;font-size:9.5px;font-weight:700;opacity:.56;letter-spacing:-.01em}' +
      '.gsm-avt:empty{display:none}' +
      '.gsm-artbtn{display:block;width:100%;margin:6px 0 0;padding:7px 9px;border-radius:9px;cursor:pointer;font-family:inherit;' +
      'font-size:11px;font-weight:800;color:inherit;background:rgba(242,200,104,.10);border:1px dashed rgba(242,200,104,.46)}' +
      '.gsm-artbtn:hover{background:rgba(242,200,104,.18);border-style:solid}';
    document.head.appendChild(css); adminCssDone = true;
  }

  function askPin(opt) {
    opt = opt || {};
    return new Promise(function (resolve) {
      if (isAdmin()) { resolve(true); return; }
      if (typeof document === 'undefined' || !document.body) { resolve(false); return; }
      adminCss();
      var wrap = document.createElement('div');
      wrap.className = 'gp-wrap';
      wrap.innerHTML =
        '<div class="gp-veil" data-gp-x></div>' +
        '<div class="gp-card" role="dialog" aria-modal="true" aria-labelledby="gpTitle">' +
        '<div class="gp-head"><b id="gpTitle">🔐 원장님 PIN</b><button type="button" class="gp-x" data-gp-x aria-label="닫기">✕</button></div>' +
        '<p class="gp-sub" id="gpSub"></p>' +
        '<input class="gp-in" id="gpIn" type="password" inputmode="numeric" autocomplete="off" maxlength="4" placeholder="••••" aria-label="원장님 PIN 4자리">' +
        '<div class="gp-err" id="gpErr"></div>' +
        '<label class="gp-keep"><input type="checkbox" id="gpKeep"> 이 기기에서 원장 모드 유지 (최대 12시간 · 무조작 3분이면 잠금)</label>' +
        '<label class="gp-keep gp-desk"><input type="checkbox" id="gpDesk"><span>🖥 이 기기는 <b>원장님 PC</b> — 탭을 옮기거나 자리를 비워도 12시간 동안 PIN을 다시 묻지 않기 (학생이 쓰는 태블릿에서는 켜지 마세요)</span></label>' +
        '<div class="gp-btns"><button type="button" class="gp-btn" data-gp-x>취소</button><button type="button" class="gp-btn pri" id="gpOk">확인</button></div>' +
        '</div>';
      document.body.appendChild(wrap);
      var sub = wrap.querySelector('#gpSub'), input = wrap.querySelector('#gpIn'), err = wrap.querySelector('#gpErr');
      var keep = wrap.querySelector('#gpKeep'), card = wrap.querySelector('.gp-card');
      sub.textContent = opt.sub || '원장님만 바꿀 수 있는 기능입니다. 4자리 PIN을 넣어 주세요.';
      keep.checked = !!adminCfg().keep;
      var desk = wrap.querySelector('#gpDesk');
      desk.checked = !!adminCfg().desk;
      function saveDesk() { if (!!desk.checked !== !!adminCfg().desk) adminSave({ desk: !!desk.checked }); }
      var done = false;
      function close(ok) {
        if (done) return;
        done = true;
        document.removeEventListener('keydown', onKey, true);
        if (wrap.parentNode) wrap.parentNode.removeChild(wrap);
        resolve(ok);
      }
      function shake() {
        card.classList.remove('gp-shake');
        void card.offsetWidth;
        card.classList.add('gp-shake');
      }
      /* mode: 'pin' 평소 입력 → (기본 PIN이면) 'new1' 새 PIN → 'new2' 한 번 더 */
      var mode = 'pin', firstNew = '';
      function lockLeft() { return Math.max(0, pinFail.until - Date.now()); }
      function lockMsg() {
        var s = Math.ceil(lockLeft() / 1000);
        return '여러 번 틀려 잠겼습니다 · ' + (s >= 60 ? Math.ceil(s / 60) + '분' : s + '초') + ' 뒤에 다시 시도해 주세요';
      }
      if (lockLeft()) { err.textContent = lockMsg(); input.disabled = true; setTimeout(function () { if (!done) { input.disabled = false; err.textContent = ''; input.focus(); } }, lockLeft() + 50); }
      function askNew(text) {
        mode = 'new1'; firstNew = '';
        wrap.querySelector('#gpTitle').textContent = '🔐 새 원장님 PIN 정하기';
        sub.textContent = '지금 PIN은 처음 설치할 때의 기본값이라 누구나 알 수 있어요. 원장님만 아는 새 4자리를 정해 주세요. (같은 숫자·1234 같은 연속 숫자는 안 돼요)';
        err.textContent = text || '';
        input.value = ''; input.focus();
      }
      function submit() {
        var v = String(input.value || '').replace(/\D/g, '');
        if (v.length !== 4) { err.textContent = '숫자 4자리를 넣어 주세요'; shake(); input.focus(); return; }
        if (mode === 'new1') {
          if (weakPin(v)) { input.value = ''; err.textContent = '너무 쉬운 번호예요 · 다른 4자리를 넣어 주세요'; shake(); return; }
          firstNew = v; mode = 'new2'; input.value = ''; err.textContent = '';
          sub.textContent = '확인을 위해 새 PIN을 한 번 더 넣어 주세요.';
          input.focus(); return;
        }
        if (mode === 'new2') {
          if (v !== firstNew) { askNew('두 번 넣은 번호가 달라요 · 처음부터 다시 정해 주세요'); shake(); return; }
          adminSave({ hash: pinHash(v), custom: true, at: Date.now() });
          saveDesk();
          grantAdmin(!!keep.checked); close(true); return;
        }
        if (lockLeft()) { input.value = ''; err.textContent = lockMsg(); shake(); return; }
        if (checkPin(v)) {
          pinFail.n = 0; pinFail.until = 0; pinFail.lv = 0; pinFailSave();
          /* 기본 PIN(9393)으로는 원장 모드를 열지 않고, 새 PIN을 정해야만 열린다 */
          if (!adminCfg().custom) { askNew(); return; }
          saveDesk();
          grantAdmin(!!keep.checked); close(true); return;
        }
        pinFail.n++;
        input.value = '';
        if (pinFail.n >= 5) {
          pinFail.n = 0;
          pinFail.until = Date.now() + PIN_LOCK_STEPS[Math.min(pinFail.lv, PIN_LOCK_STEPS.length - 1)];
          pinFail.lv++;
          pinFailSave();
          err.textContent = lockMsg();
          shake();
          return;
        }
        pinFailSave();
        err.textContent = 'PIN이 맞지 않습니다 (' + pinFail.n + '/5)';
        shake();
        input.focus();
      }
      function onKey(ev) {
        if (ev.key === 'Escape') { ev.stopPropagation(); close(false); }
      }
      wrap.querySelectorAll('[data-gp-x]').forEach(function (b) { b.addEventListener('click', function () { close(false); }); });
      wrap.querySelector('#gpOk').addEventListener('click', submit);
      input.addEventListener('input', function () {
        var d = String(input.value || '').replace(/\D/g, '').slice(0, 4);
        if (input.value !== d) input.value = d;
        if (d.length === 4) submit();
      });
      input.addEventListener('keydown', function (ev) { if (ev.key === 'Enter') { ev.preventDefault(); submit(); } });
      document.addEventListener('keydown', onKey, true);
      setTimeout(function () { try { input.focus(); } catch (e) { } }, 40);
    });
  }

  /* 원장 인증이 필요하면 창을 띄우고, 통과하면 fn 을 실행한다 (열렸으면 true) */
  function requireAdmin(opt, fn) {
    if (typeof opt === 'function') { fn = opt; opt = {}; }
    if (isAdmin()) { if (fn) { try { fn(); } catch (e) { } } return true; }
    askPin(opt).then(function (ok) { if (ok && fn) { try { fn(); } catch (e) { } } });
    return false;
  }

  /* =========================================================== 학생 비밀번호 (4자리)
     · math-3d.html 이 학생마다 정해 둔 pin {salt, hash, alg} 을 그대로 확인한다.
       (exam-zone · world · coin-shop 도 같은 명부를 읽으므로 같은 번호로 열린다)
     · 번호가 없는 학생은 바로 통과한다. 원장 모드이면 묻지 않는다.
     ============================================================ */
  function fnvHex(str) {
    var h1 = 0x811c9dc5, h2 = 0x01000193, i, out = '';
    for (i = 0; i < str.length; i++) {
      h1 ^= str.charCodeAt(i); h1 = Math.imul(h1, 0x01000193) >>> 0;
      h2 = (Math.imul(h2 ^ (h1 >>> 7), 0x85ebca6b)) >>> 0;
    }
    for (i = 0; i < 8; i++) {
      out += ('0000000' + ((h1 ^ (h2 >>> i)) >>> 0).toString(16)).slice(-8);
      h1 = Math.imul(h1 ^ 0x9e3779b9, 0x85ebca6b) >>> 0;
    }
    return out;
  }
  function digestPin(pin, salt, alg) {
    var text = 'gns-pin:' + salt + ':' + pin;
    var subtle = (window.crypto && window.crypto.subtle) ? window.crypto.subtle : null;
    if (alg !== 'fnv' && subtle && window.TextEncoder) {
      try {
        return subtle.digest('SHA-256', new TextEncoder().encode(text)).then(function (buf) {
          var b = new Uint8Array(buf), out = '', i;
          for (i = 0; i < b.length; i++) out += ('0' + b[i].toString(16)).slice(-2);
          return { hash: out, alg: 'sha256' };
        }).catch(function () { return { hash: fnvHex(text), alg: 'fnv' }; });
      } catch (e) { }
    }
    return Promise.resolve({ hash: fnvHex(text), alg: 'fnv' });
  }
  function studentPinOf(sid) {
    var st = findStudent(sid);
    if (!st || !st.pin || !st.pin.hash) return null;
    return st.pin;
  }
  function verifyStudentPin(sid, pin) {
    var rec = studentPinOf(sid);
    if (!rec) return Promise.resolve(true);
    var alg = rec.alg || 'sha256';
    return digestPin(String(pin == null ? '' : pin).replace(/\D/g, ''), rec.salt, alg).then(function (r) {
      if (r.alg !== alg) return false;
      return r.hash === rec.hash;
    });
  }
  var STU_UNLOCK = 'gns-stu-unlocked-v1';
  var STU_UNLOCK_MS = 10 * 60 * 1000;
  function stuUnlockMap() {
    var m = {};
    try { var raw = JSON.parse(ssGet(STU_UNLOCK) || '{}'); if (isObj(raw)) m = raw; } catch (e) { }
    return m;
  }
  function stuIsOpen(sid) {
    var m = stuUnlockMap(), t = +m[String(sid)] || 0;
    return t > Date.now();
  }
  function stuOpen(sid) {
    var m = stuUnlockMap();
    m[String(sid)] = Date.now() + STU_UNLOCK_MS;
    ssSet(STU_UNLOCK, JSON.stringify(m));
  }
  /* 학생 비밀번호 입력 창 — 맞으면 true */
  function askStudentPin(sid, opt) {
    opt = opt || {};
    var st = findStudent(sid);
    if (!st) return Promise.resolve(false);
    if (!studentPinOf(sid) || isAdmin()) return Promise.resolve(true);
    return new Promise(function (resolve) {
      if (typeof document === 'undefined' || !document.body) { resolve(false); return; }
      adminCss();
      var wrap = document.createElement('div');
      wrap.className = 'gp-wrap';
      wrap.innerHTML =
        '<div class="gp-veil" data-sp-x></div>' +
        '<div class="gp-card" role="dialog" aria-modal="true" aria-labelledby="spTitle">' +
        '<div class="gp-head"><b id="spTitle">🔒 ' + String(st.name || '학생').replace(/[<>&]/g, '') + ' 학생 비밀번호</b>' +
        '<button type="button" class="gp-x" data-sp-x aria-label="닫기">✕</button></div>' +
        '<p class="gp-sub">' + (opt.sub || '이 학생의 진도·코인은 4자리 비밀번호로 잠겨 있습니다.') + '</p>' +
        '<input class="gp-in" id="spIn" type="password" inputmode="numeric" autocomplete="off" maxlength="4" placeholder="••••" aria-label="학생 비밀번호 4자리">' +
        '<div class="gp-err" id="spErr"></div>' +
        '<div class="gp-btns"><button type="button" class="gp-btn" data-sp-x>취소</button>' +
        '<button type="button" class="gp-btn pri" id="spOk">열기</button></div>' +
        '</div>';
      document.body.appendChild(wrap);
      var input = wrap.querySelector('#spIn'), err = wrap.querySelector('#spErr'), card = wrap.querySelector('.gp-card');
      var done = false, tries = 0;
      function close(ok) {
        if (done) return;
        done = true;
        if (wrap.parentNode) wrap.parentNode.removeChild(wrap);
        resolve(ok);
      }
      function shake() { card.classList.remove('gp-shake'); void card.offsetWidth; card.classList.add('gp-shake'); }
      function submit() {
        var v = String(input.value || '').replace(/\D/g, '');
        if (v.length !== 4) { err.textContent = '숫자 4자리를 넣어 주세요'; shake(); input.focus(); return; }
        verifyStudentPin(sid, v).then(function (ok) {
          if (ok) { stuOpen(sid); close(true); return; }
          tries++;
          input.value = '';
          if (tries >= 5) { err.textContent = '5번 틀렸습니다 · 원장님께 다시 정해 달라고 하세요'; close(false); return; }
          err.textContent = '비밀번호가 맞지 않습니다 (' + tries + '/5)';
          shake(); input.focus();
        });
      }
      wrap.querySelectorAll('[data-sp-x]').forEach(function (b) { b.addEventListener('click', function () { close(false); }); });
      wrap.querySelector('#spOk').addEventListener('click', submit);
      input.addEventListener('input', function () {
        var d = String(input.value || '').replace(/\D/g, '').slice(0, 4);
        if (input.value !== d) input.value = d;
        if (d.length === 4) submit();
      });
      input.addEventListener('keydown', function (ev) { if (ev.key === 'Enter') { ev.preventDefault(); submit(); } });
      setTimeout(function () { try { input.focus(); } catch (e) { } }, 40);
    });
  }
  /* 학생 전환 관문 — 비밀번호가 없거나 이미 연 학생·원장 모드면 그대로 실행 */
  function gateStudent(sid, go, opt) {
    var st = findStudent(sid);
    if (!st) return false;
    if (!studentPinOf(sid) || stuIsOpen(sid) || isAdmin()) { try { go(); } catch (e) { } return true; }
    askStudentPin(sid, opt).then(function (ok) { if (ok) { try { go(); } catch (e) { } } });
    return false;
  }

  /* ----------------------------------------------------------- 학생 명부 (추가·삭제)
     math-3d · world 와 같은 gns-students-v1 을 그대로 고친다 — 모르는 항목은 건드리지 않는다. */
  var STU_GRADES = [['e4', '초4'], ['e5', '초5'], ['e6', '초6'], ['m1', '중1'], ['m2', '중2'], ['m3', '중3'],
    ['ch1', '공통수학1'], ['ch2', '공통수학2'], ['alg', '대수'], ['cal', '미적분1'], ['prob', '확률과통계'], ['adv', '기하·미적분2']];
  function stuRawDoc() {
    var d = parse(lsGet(STU));
    if (!isObj(d) || !Array.isArray(d.students)) {
      d = { app: 'GNS 수학 교육과정 3D 보드게임 여정 맵 · 학생 진도 백업', version: 4, students: [], selected: null };
    }
    return d;
  }
  function stuSaveRaw(d) {
    d.exportedAt = new Date().toISOString();
    var ok = lsSet(STU, JSON.stringify(d));
    emit();
    return ok;
  }
  /* unitId 를 주면 그 단원을 ‘지금 하는 단원(진행중)’으로 두고, 학년은 그 단원의 학년으로 정한다 */
  function stuAdd(name, grade, avatar, unitId) {
    var d = stuRawDoc();
    var g = STU_GRADES.some(function (x) { return x[0] === grade; }) ? grade : 'm1';
    var statuses = {};
    if (unitId) statuses[String(unitId)] = 'active';
    var st = {
      id: 'stu-' + Date.now().toString(36) + '-' + Math.random().toString(36).slice(2, 6),
      name: String(name || '').trim().slice(0, 20) || '이름 없음',
      grade: g, memo: '', createdAt: Date.now(),
      statuses: statuses, conquest: {}, exams: [], pin: null, demo: false,
      avatar: normAvatar(avatar)
    };
    if (unitId) st.startUnit = String(unitId);
    d.students.push(st);
    if (!d.selected) d.selected = st.id;
    stuSaveRaw(d);
    return st;
  }
  /* 🗑 지운 학생 표 — 한 기기에서 지운 학생이 클라우드 병합으로 되살아나지 않게 한다.
     · 이 기기: localStorage gns-deleted-ids-v1 ({학생id: 지운 시각})
     · 다른 기기: 학생 저장소 문서의 deleted 칸에 실어 클라우드(gns-main)로 함께 올린다 */
  var STU_DEL = 'gns-deleted-ids-v1';
  function stuDeleted() { var m = parse(lsGet(STU_DEL)); return isObj(m) ? m : {}; }
  /* 클라우드에서 받은 학생 문서(cloudDoc)의 지운 표를 합치고, 이 기기 명부에서 지운 학생을 걷어낸다 → 합쳐진 표 */
  function stuReap(cloudDoc) {
    var gone = stuDeleted(), n0 = Object.keys(gone).length;
    var raw = parse(lsGet(STU)), has = isObj(raw) && Array.isArray(raw.students);
    [has ? raw.deleted : null, isObj(cloudDoc) ? cloudDoc.deleted : null].forEach(function (m) {
      if (isObj(m)) Object.keys(m).forEach(function (id) { if (!gone[id]) gone[id] = +m[id] || Date.now(); });
    });
    var ids = Object.keys(gone);
    if (ids.length > 400) {
      ids.sort(function (a, b) { return gone[a] - gone[b]; }).slice(0, ids.length - 400).forEach(function (id) { delete gone[id]; });
    }
    if (Object.keys(gone).length !== n0) lsSet(STU_DEL, JSON.stringify(gone));
    if (has) {
      var keep = raw.students.filter(function (s) { return !(s && gone[String(s.id)]); });
      var same = isObj(raw.deleted) && Object.keys(raw.deleted).length === Object.keys(gone).length;
      if (keep.length !== raw.students.length || (!same && Object.keys(gone).length)) {
        raw.students = keep; raw.deleted = gone;
        if (raw.selected != null && gone[String(raw.selected)]) raw.selected = keep.length ? keep[0].id : null;
        lsSet(STU, JSON.stringify(raw));
      }
    }
    return gone;
  }
  function stuRemove(id) {
    var sid = String(id == null ? '' : id), d = stuRawDoc();
    if (!sid) return false;
    d.students = d.students.filter(function (s) { return s && String(s.id) !== sid; });
    var gone = stuDeleted(); gone[sid] = Date.now();
    lsSet(STU_DEL, JSON.stringify(gone));
    d.deleted = gone;
    if (String(d.selected || '') === sid) d.selected = d.students.length ? d.students[0].id : null;
    stuSaveRaw(d);
    var b = loadBox();
    if (b.byStudent[sid]) { delete b.byStudent[sid]; saveBox(b); }   /* 그 학생 지갑(코인)도 함께 */
    if (String(lsGet(ACTIVE) || '') === sid) {
      if (d.selected) lsSet(ACTIVE, String(d.selected)); else { try { localStorage.removeItem(ACTIVE); } catch (e) { } }
    }
    emit();
    return true;
  }
  function mountStudentManager(box, opts) {
    if (!box) return null;
    opts = opts || {};
    adminCss(); avCss();
    var label = {};
    STU_GRADES.forEach(function (g) { label[g[0]] = g[1]; });
    var openAv = {};         /* 이번 화면에서 캐릭터 고르개를 펼쳐 둔 학생 id */
    /* 단원 목록 — 넘겨주면 등록 칸이 ‘학년’ 대신 ‘지금 하는 단원’이 된다 ({id, n|name, t|tier}) */
    var units = (Array.isArray(opts.units) ? opts.units : []).map(function (u) {
      return u && u.id ? { id: String(u.id), n: String(u.n || u.name || u.id), t: String(u.t || u.tier || '') } : null;
    }).filter(function (u) { return u && u.t; });
    var newAvOpen = false;
    var newAv = normAvatar(null);
    function list() { return stuRawDoc().students.filter(function (s) { return s && s.id; }); }
    function esc(t) { return String(t == null ? '' : t).replace(/[<>&"]/g, ''); }
    /* 24×32 미리보기 — 명부에서도 누구 캐릭터인지 바로 보이게 */
    function thumb(cv, av) {
      if (!cv) return;
      var dpr = Math.min(2, window.devicePixelRatio || 1);
      cv.width = Math.round(24 * dpr); cv.height = Math.round(32 * dpr);
      var ctx = cv.getContext('2d');
      ctx.save(); ctx.scale(cv.width / 24, cv.height / 32);
      drawAvatar(ctx, 24, 32, av);
      ctx.restore();
    }
    function paint() {
      var l = list();
      var rows = l.map(function (s) {
        var av = normAvatar(s.avatar);
        return '<div class="gsm-row" data-id="' + String(s.id).replace(/"/g, '&quot;') + '">' +
          '<canvas class="gsm-av" data-av="' + String(s.id).replace(/"/g, '&quot;') + '" aria-hidden="true"></canvas>' +
          '<span class="gsm-nm">' + esc(s.name || '이름 없음') + '</span>' +
          '<span class="gsm-gr">' + esc(label[s.grade] || s.grade || '') + '</span>' +
          '<button type="button" class="gsm-art' + (openAv[s.id] ? ' on' : '') + '" data-art="' + String(s.id).replace(/"/g, '&quot;') + '" title="캐릭터 꾸미기 — 3D 하늘 도시를 같이 걷는 모습">🎨</button>' +
          '<button type="button" class="gsm-del" data-del="1">삭제</button></div>' +
          '<div class="gsm-avp" data-avp="' + String(s.id).replace(/"/g, '&quot;') + '"' + (openAv[s.id] ? '' : ' hidden') + '></div>' +
          '<span class="gsm-avt" data-avt="' + String(s.id).replace(/"/g, '&quot;') + '">' + esc(avLabel(av)) + '</span>';
      }).join('') || '<p class="gsm-none">아직 등록된 학생이 없습니다 — 이름과 ' + (units.length ? '지금 하는 단원' : '학년') + '을 넣고 등록해 주세요.</p>';
      box.innerHTML = '<div class="gsm-list">' + rows + '</div>' +
        '<div class="gsm-add">' +
        '<input type="text" class="gsm-name" maxlength="12" placeholder="학생 이름" aria-label="새 학생 이름">' +
        (units.length
          /* 📚 학년 대신 ‘지금 하는 단원’으로 등록 — 학년은 그 단원에서 정해진다 */
          ? '<select class="gsm-grade gsm-unit" aria-label="새 학생이 지금 하는 단원"><option value="">지금 하는 단원 고르기</option>' +
            STU_GRADES.map(function (g) {
              var us = units.filter(function (u) { return u.t === g[0]; });
              return us.length ? '<optgroup label="' + g[1] + '">' + us.map(function (u) { return '<option value="' + esc(u.id) + '">' + esc(g[1] + ' · ' + u.n) + '</option>'; }).join('') + '</optgroup>' : '';
            }).join('') + '</select>'
          : '<select class="gsm-grade" aria-label="새 학생 학년">' +
            STU_GRADES.map(function (g) { return '<option value="' + g[0] + '"' + (g[0] === 'm1' ? ' selected' : '') + '>' + g[1] + '</option>'; }).join('') +
            '</select>') +
        '<button type="button" class="gsm-addbtn">＋ 등록</button></div>' +
        '<button type="button" class="gsm-artbtn" id="gsmNewArt">' + (newAvOpen ? '🎨 새 학생 캐릭터 접기' : '🎨 새 학생 캐릭터 고르기') + '</button>' +
        '<div class="gsm-avp" id="gsmNewAvp"' + (newAvOpen ? '' : ' hidden') + '></div>';

      /* 명부 썸네일 + 저장된 캐릭터 설명 */
      Array.prototype.forEach.call(box.querySelectorAll('canvas[data-av]'), function (cv) {
        var st = findStudent(cv.getAttribute('data-av'));
        if (st) thumb(cv, normAvatar(st.avatar));
      });

      /* 🎨 — 그 학생 캐릭터 고르개를 줄 아래에 펼친다 (바꾸면 바로 저장) */
      Array.prototype.forEach.call(box.querySelectorAll('[data-art]'), function (b) {
        b.addEventListener('click', function () {
          var sid = b.getAttribute('data-art');
          openAv[sid] = !openAv[sid];
          b.classList.toggle('on', openAv[sid]);
          var p = box.querySelector('[data-avp="' + sid + '"]');
          if (p) p.hidden = !openAv[sid];
          if (openAv[sid] && p && !p.__picker) {
            var st = findStudent(sid);
            p.__picker = avPicker(p, st ? st.avatar : null, function (av) {
              stuSetAvatar(sid, av);
              thumb(box.querySelector('canvas[data-av="' + sid + '"]'), av);
              var t = box.querySelector('[data-avt="' + sid + '"]');
              if (t) t.textContent = avLabel(av);
              /* 화면 전체를 다시 그리는 onChange 는 부르지 않는다 — 고르개가 닫히지 않게 */
              if (opts.onAvatar) opts.onAvatar(sid, av);
            });
          }
        });
      });

      /* 새 학생 — 등록 전에 미리 골라 둘 수 있다 */
      var newBtn = box.querySelector('#gsmNewArt'), newP = box.querySelector('#gsmNewAvp');
      if (newBtn && newP) {
        if (newAvOpen && !newP.__picker) {
          newP.__picker = avPicker(newP, newAv, function (av) { newAv = av; });
        }
        newBtn.addEventListener('click', function () {
          newAvOpen = !newAvOpen;
          newBtn.textContent = newAvOpen ? '🎨 새 학생 캐릭터 접기' : '🎨 새 학생 캐릭터 고르기';
          newP.hidden = !newAvOpen;
          if (newAvOpen && !newP.__picker) newP.__picker = avPicker(newP, newAv, function (av) { newAv = av; });
        });
      }

      var nm = box.querySelector('.gsm-name'), gr = box.querySelector('.gsm-grade');
      box.querySelector('.gsm-addbtn').addEventListener('click', function () {
        var v = String(nm.value || '').trim();
        if (!v) { if (opts.toast) opts.toast('학생 이름을 넣어 주세요'); try { nm.focus(); } catch (e) { } return; }
        var st;
        if (units.length) {
          var uu = units.filter(function (u) { return u.id === gr.value; })[0];
          if (!uu) { if (opts.toast) opts.toast('지금 하는 단원을 골라 주세요'); try { gr.focus(); } catch (e) { } return; }
          st = stuAdd(v, uu.t, newAv, uu.id);
        } else st = stuAdd(v, gr.value, newAv);
        newAv = normAvatar(null); newAvOpen = false;
        openAv[st.id] = true;            /* 등록하자마자 그 학생 캐릭터를 다듬게 */
        paint();
        var np = box.querySelector('[data-avp="' + st.id + '"]');
        var nb = box.querySelector('[data-art="' + st.id + '"]');
        if (nb) nb.click();
        if (opts.onChange) opts.onChange(st.id, 'add');
        var un = st.startUnit ? (units.filter(function (u) { return u.id === st.startUnit; })[0] || {}).n : '';
        if (opts.toast) opts.toast(v + ' 학생을 등록했습니다 · ' + (label[st.grade] || st.grade) + (un ? ' · ' + un + '부터' : '') + ' · 🎨 캐릭터를 골라 주세요');
      });
      nm.addEventListener('keydown', function (ev) { if (ev.key === 'Enter') { ev.preventDefault(); box.querySelector('.gsm-addbtn').click(); } });
      Array.prototype.forEach.call(box.querySelectorAll('[data-del]'), function (b) {
        b.addEventListener('click', function () {
          var row = b.closest('.gsm-row');
          var sid = row ? row.getAttribute('data-id') : '';
          var s = findStudent(sid);
          if (!s) return;
          var nm2 = s.name || '학생';
          if (typeof confirm === 'function' && !confirm('“' + nm2 + '” 학생을 명부에서 지울까요?\n진도·시험 기록·지갑 코인도 함께 지워지고 되돌릴 수 없습니다.')) return;
          stuRemove(sid);
          delete openAv[sid];
          paint();
          if (opts.onChange) opts.onChange(sid, 'remove');
          if (opts.toast) opts.toast(nm2 + ' 학생을 명부에서 지웠습니다');
        });
      });
    }
    paint();
    return {
      paint: paint, list: list,
      /* 밖에서 특정 학생의 캐릭터 고르개를 열기 (world · exam-zone 검증용) */
      openAvatar: function (id) {
        var b = box.querySelector('[data-art="' + String(id) + '"]');
        if (b && !b.classList.contains('on')) b.click();
        return !!b;
      }
    };
  }

  var ADMIN = {
    isAdmin: isAdmin,
    ask: askPin,
    require: requireAdmin,
    lock: lockAdmin,
    cfg: adminCfg,
    save: adminSave,
    setPin: setPin,
    checkPin: checkPin,
    pinHash: pinHash,
    DEFAULT_PIN: DEFAULT_PIN,
    IDLE_MS: IDLE_MS,
    touch: idleReset,
    isDesk: function () { return !!adminCfg().desk; },
    setDesk: function (on) { adminSave({ desk: !!on }); if (isAdmin()) { lsSet(ADMIN_KEEP, on ? String(Date.now() + ADMIN_KEEP_MS) : (adminCfg().keep ? lsGet(ADMIN_KEEP) || '0' : '0')); idleReset(); } },
    GRADES: STU_GRADES.slice(),
    students: studentList,
    addStudent: stuAdd,
    removeStudent: stuRemove,
    reap: stuReap,
    deleted: stuDeleted,
    avatar: stuAvatar,
    setAvatar: stuSetAvatar,
    manager: mountStudentManager,
    studentPin: studentPinOf,
    verifyStudentPin: verifyStudentPin,
    askStudentPin: askStudentPin,
    gateStudent: gateStudent
  };
  window.GNS_LOCK = ADMIN;

  /* =====================================================================
     🎨 GNS_AVATAR — 학생 SD 캐릭터 (2.5등신) · 머리 · 옷 색 · 소품
       · 학생 명부(gns-students-v1)의 각 학생에 avatar:{hair,color,acc} 로 저장된다.
         모르는 항목은 건드리지 않으므로 진도·시험 기록 그대로, Supabase 동기화에도 함께 실린다.
       · math-3d.html 의 3D 산책 캐릭터와 등록 화면 미리보기가 **같은 그림**을 쓴다.
       · 아무것도 안 고른 학생(예전 학생·빈 값)은 기본값(짧은 머리 · 네이비 · 없음)으로 그려진다.
     ===================================================================== */
  /* ===== 🎨 캐릭터 데이터 =============================================
     · 학생 명부(gns-students-v1)의 각 학생에 avatar:{hair,color,acc,face,cos}
       로 저장된다. 모르는 항목은 건드리지 않으므로 진도·시험 기록 그대로,
       Supabase 동기화에도 함께 실린다.
     · 예전 학생 데이터(hair/color/acc 만 있는 값)는 그대로 그려진다.
     · math-3d.html 의 3D 산책 캐릭터와 등록 화면 미리보기, 코인 상점
       피팅룸이 **같은 그림**을 쓴다. */
  var AV_HAIRS = [
    { id: 'short',    name: '짧은 머리' },
    { id: 'bob',      name: '단발' },
    { id: 'pony',     name: '포니테일' },
    { id: 'twin',     name: '양갈래' },
    { id: 'spiky',    name: '삐죽 머리' },
    { id: 'curl',     name: '곱슬 머리' },
    { id: 'long',     name: '긴 머리' },
    { id: 'bun',      name: '묶은 머리' },
    { id: 'wave',     name: '물결 웨이브' },
    { id: 'twoblock', name: '투블럭' },
    { id: 'wolf',     name: '울프컷' },
    { id: 'halfbun',  name: '반묶음' },
    { id: 'medium',    name: '미디엄컷' },
    { id: 'hime',      name: '히메컷' },
    { id: 'pixie',     name: '픽시컷' },
    { id: 'regent',    name: '리젠트' },
    { id: 'braid',     name: '땋은머리' },
    { id: 'rollbun',   name: '롤빵머리' },
    { id: 'sidetail',  name: '사이드테일' },
    { id: 'wavebob',   name: '물결 단발' },
    { id: 'curlylong', name: '컬리롱' },
    { id: 'halfup',    name: '하프업' },
    { id: 'twintail',  name: '양갈래롱' },
    { id: 'longspiky', name: '삐죽롱' }
  ];
  var AV_FACES = [
    { id: 'sparkle', name: '반짝' },
    { id: 'wink',    name: '윙크' },
    { id: 'happy',   name: '방긋' },
    { id: 'cool',    name: '쿨' },
    { id: 'cat',     name: '고양이' },
    { id: 'blush',   name: '수줍' },
    { id: 'star',    name: '별눈' },
    { id: 'focus',   name: '집중' },
    { id: 'surprise', name: '놀람' },
    { id: 'sulk',     name: '시무룩' },
    { id: 'heart',    name: '하트눈' },
    { id: 'sleepy',   name: '졸림' },
    { id: 'smirk',    name: '냉소' },
    { id: 'teary',    name: '울먹' },
    { id: 'wink2',    name: '윙크2' },
    { id: 'grin',     name: '활짝' }
  ];
  var AV_COLORS = [
    { id: 'navy',   name: '네이비', v: '#34518F' },
    { id: 'sky',    name: '하늘',   v: '#3C9BD8' },
    { id: 'mint',   name: '민트',   v: '#2FA98C' },
    { id: 'leaf',   name: '연두',   v: '#6FAE3A' },
    { id: 'sun',    name: '노랑',   v: '#E3A93A' },
    { id: 'coral',  name: '주황',   v: '#E0793C' },
    { id: 'ruby',   name: '빨강',   v: '#CE4A40' },
    { id: 'pink',   name: '분홍',   v: '#DE6C9B' },
    { id: 'violet', name: '보라',   v: '#8260C6' },
    { id: 'slate',  name: '회색',   v: '#6C7887' },
    { id: 'crimson', name: '진홍',  v: '#B23A48' },
    { id: 'pastel', name: '파스텔', v: '#A9C4E8' },
    { id: 'peach',  name: '살구',   v: '#EE9E7C' },
    { id: 'olive',  name: '올리브', v: '#8A8F3C' },
    { id: 'teal',   name: '청록',   v: '#1F9C9C' },
    { id: 'indigo', name: '남색',   v: '#3A3E96' },
    { id: 'plum',   name: '자두',   v: '#8E3A6E' },
    { id: 'gold',   name: '금색',   v: '#C7A22A' },
    { id: 'cream',  name: '크림',   v: '#DFD3AE' },
    { id: 'aqua',   name: '아쿠아', v: '#52CFD6' }
  ];
  var AV_ACCS = [
    { id: 'none',    name: '없음' },
    { id: 'cap',     name: '모자' },
    { id: 'glasses', name: '안경' },
    { id: 'bow',     name: '리본' },
    { id: 'crown',   name: '왕관' },
    { id: 'phones',  name: '헤드폰' },
    { id: 'scarf',   name: '목도리' },
    { id: 'wizard',  name: '마법 모자' }
  ];
  /* 희귀도 — 코인 상점 카드 테두리·배지 색 */
  var AV_RARITY = {
    common:    { name: '일반', c: '#9FB4C7', c2: '#DFE9F2' },
    rare:      { name: '레어', c: '#5AE6F5', c2: '#B9FBFF' },
    epic:      { name: '에픽', c: '#B98CFF', c2: '#E7D7FF' },
    legendary: { name: '전설', c: '#FFC94D', c2: '#FFF0BE' },
    mythic:    { name: '신화', c: '#FF6BD6', c2: '#FFD3F2' }
  };
  var AV_RARITY_ORDER = { common: 0, rare: 1, epic: 2, legendary: 3, mythic: 4 };
  /* 6개 부위 — 같은 부위만 서로 교체되고, 다른 부위는 겹쳐 입는다 */
  var AV_SLOTS = [
    { id: 'head', name: '모자·머리', short: '모자', icon: '🎩' },
    { id: 'eye',  name: '눈·안경',   short: '눈',   icon: '👓' },
    { id: 'body', name: '의상',      short: '의상', icon: '🥼' },
    { id: 'back', name: '날개·망토', short: '날개·망토', icon: '🪽' },
    { id: 'hand', name: '무기·소품', short: '무기·소품', icon: '🗡️' },
    { id: 'aura', name: '오라',      short: '오라', icon: '✨' }
  ];
  /* 🧥 코인 상점에서 사는 **디지털 의상·소품** — 산 캐릭터가 그대로 입는다
     · 지갑(gns_shared_by_student_v1)의 cosmetics.owned 에 영구 보관
     · 착용 상태는 학생 명부의 avatar.cos 에 남겨 3D 산책·미리보기가 같이 읽는다
     · 기존 8종(visor·hood·jumper·cloak·goggles·crown·wings·aura)은 ID 그대로 */
  var AV_COS = [
    /* ── 머리 (8) ─────────────────────────────────────────────── */
    { id: 'visor',       name: '별빛 왕관핀',   icon: '✨', price: 80,   slot: 'head', rarity: 'common',    ds: '머리에 반짝이는 별 핀' },
    { id: 'cat_ears',    name: '고양이 귀',     icon: '🐱', price: 120,  slot: 'head', rarity: 'common',    ds: '쫑긋 세운 고양이 귀 · 머리색과 같은 털' },
    { id: 'hood',        name: '네온 후드',     icon: '🧥', price: 140,  slot: 'head', rarity: 'rare',      ds: '시안 빛이 흐르는 네온 후드' },
    { id: 'bunny_ears',  name: '토끼 귀',       icon: '🐰', price: 160,  slot: 'head', rarity: 'rare',      ds: '분홍 속털이 보이는 긴 토끼 귀' },
    { id: 'wizard_hat',  name: '마법사 모자',   icon: '🎩', price: 280,  slot: 'head', rarity: 'epic',      ds: '별과 달이 수놓인 뾰족 고깔모자' },
    { id: 'crown',       name: '황금 왕관',     icon: '👑', price: 380,  slot: 'head', rarity: 'epic',      ds: '보석이 박힌 반짝이는 황금 왕관' },
    { id: 'dragon_horns',name: '드래곤 뿔',     icon: '🐉', price: 720,  slot: 'head', rarity: 'legendary', ds: '잿불이 타오르는 용의 뿔' },
    { id: 'halo',        name: '천공의 헤일로', icon: '😇', price: 1200, slot: 'head', rarity: 'mythic',    ds: '머리 위에서 빛나는 천공의 고리' },
    /* ── 눈 (6) ──────────────────────────────────────────────── */
    { id: 'round_glasses', name: '동글 뿔테',   icon: '👓', price: 60,   slot: 'eye',  rarity: 'common',    ds: '동그란 금테 안경 · 공부 천재 느낌' },
    { id: 'star_shades',   name: '별 선글라스', icon: '🕶️', price: 140,  slot: 'eye',  rarity: 'rare',      ds: '별 모양 렌즈에 금테를 두른 선글라스' },
    { id: 'goggles',       name: '사이버 고글', icon: '🥽', price: 260,  slot: 'eye',  rarity: 'epic',      ds: '스캔 라인이 흐르는 사이버 고글' },
    { id: 'thief_mask',    name: '괴도 가면',   icon: '🎭', price: 380,  slot: 'eye',  rarity: 'epic',      ds: '눈가를 감싸는 상아빛 괴도 가면' },
    { id: 'red_awaken',    name: '붉은 각성 안광', icon: '🔴', price: 850, slot: 'eye', rarity: 'legendary', ds: '눈에서 붉은 빛이 터지는 각성' },
    { id: 'galaxy_band',   name: '은하 안대',   icon: '🌌', price: 1100, slot: 'eye',  rarity: 'mythic',    ds: '별이 흐르는 은하수 안대' },
    /* ── 의상 (6) ────────────────────────────────────────────── */
    { id: 'jumper',        name: 'GNS 학원 점퍼', icon: '🎽', price: 150,  slot: 'body', rarity: 'common',    ds: 'GNS 로고가 박힌 학원 점퍼' },
    { id: 'hoodie',        name: '오버핏 후드집업', icon: '🧥', price: 200, slot: 'body', rarity: 'rare',     ds: '어깨가 푹 떨어지는 오버핏 후드집업' },
    { id: 'detective_coat',name: '탐정 코트',   icon: '🕵️', price: 320,  slot: 'body', rarity: 'epic',      ds: '바람에 휘날리는 카멜색 트렌치코트' },
    { id: 'archmage_robe', name: '대마법사 로브', icon: '🧙', price: 480, slot: 'body', rarity: 'epic',       ds: '금실 자수가 흐르는 심연빛 로브' },
    { id: 'paladin_armor', name: '성기사 갑옷', icon: '🛡️', price: 720,  slot: 'body', rarity: 'legendary', ds: '은빛 판금과 금장 견갑의 성기사 갑옷' },
    { id: 'astronaut_suit',name: '우주비행사 슈트', icon: '🚀', price: 1200, slot: 'body', rarity: 'mythic',  ds: '계기판이 빛나는 흰 우주복' },
    /* ── 날개·망토 (6) ───────────────────────────────────────── */
    { id: 'cloak',          name: '마법사 망토', icon: '🧙', price: 220,  slot: 'back', rarity: 'rare',      ds: '보랏빛 망토가 바람에 휘날린다' },
    { id: 'butterfly_wings',name: '요정 나비날개', icon: '🦋', price: 380, slot: 'back', rarity: 'epic',     ds: '분홍빛으로 빛나는 요정의 나비날개' },
    { id: 'wings',          name: '천사 날개',   icon: '🪽', price: 520,  slot: 'back', rarity: 'epic',      ds: '등 뒤로 펼쳐지는 빛의 날개' },
    { id: 'demon_wings',    name: '박쥐 악마날개', icon: '🦇', price: 620, slot: 'back', rarity: 'legendary', ds: '핏줄이 비치는 검붉은 악마날개' },
    { id: 'jetpack',        name: '메카 제트팩', icon: '🚀', price: 880,  slot: 'back', rarity: 'legendary', ds: '불꽃을 뿜는 기계 제트팩' },
    { id: 'fox_tail',       name: '구미호 불꽃 꼬리', icon: '🦊', price: 1500, slot: 'back', rarity: 'mythic', ds: '아홉 갈래로 타오르는 불꽃 꼬리' },
    /* ── 무기·소품 (6) ───────────────────────────────────────── */
    { id: 'pencil_sword',   name: '빛나는 연필검', icon: '✏️', price: 90,  slot: 'hand', rarity: 'common',    ds: '휘두르면 빛나는 연필 모양 검' },
    { id: 'math_wand',      name: '수학 마법봉', icon: '🪄', price: 220,   slot: 'hand', rarity: 'rare',      ds: 'π 별이 달린 수학 마법봉' },
    { id: 'golden_calc',    name: '황금 계산기', icon: '🧮', price: 300,   slot: 'hand', rarity: 'rare',      ds: '누르면 빛나는 황금 계산기' },
    { id: 'grimoire',       name: '전설의 마도서', icon: '📖', price: 480, slot: 'hand', rarity: 'epic',      ds: '저절로 떠오르며 룬이 흐르는 마도서' },
    { id: 'thunder_trident',name: '번개 트라이던트', icon: '🔱', price: 780, slot: 'hand', rarity: 'legendary', ds: '번개가 감긴 삼지창' },
    { id: 'galaxy_staff',   name: '은하수 별봉', icon: '🪐', price: 1300,  slot: 'hand', rarity: 'mythic',    ds: '은하가 소용돌이치는 별의 지팡이' },
    /* ── 오라 (6) ────────────────────────────────────────────── */
    { id: 'clover',         name: '네잎클로버', icon: '🍀', price: 80,   slot: 'aura', rarity: 'common',      ds: '발밑에 피어난 네잎클로버' },
    { id: 'star_ring',      name: '별빛 링',   icon: '💫', price: 220,   slot: 'aura', rarity: 'rare',        ds: '발밑에서 도는 별빛 고리' },
    { id: 'ice_crystal',    name: '얼음 결정', icon: '❄️', price: 450,   slot: 'aura', rarity: 'epic',        ds: '발밑에서 솟는 서리 결정' },
    { id: 'aura',           name: '불꽃 오라', icon: '🔥', price: 600,   slot: 'aura', rarity: 'legendary',   ds: '발밑에서 타오르는 불꽃 오라' },
    { id: 'rainbow_aurora', name: '무지개 오로라', icon: '🌈', price: 1100, slot: 'aura', rarity: 'legendary', ds: '무지갯빛 띠가 감싸 도는 오로라' },
    { id: 'blackhole',      name: '블랙홀 은하 오라', icon: '🕳️', price: 2000, slot: 'aura', rarity: 'mythic',  ds: '발밑에서 은하가 삼켜지는 블랙홀' },
    /* ── 머리 (+4) — 2026-12-09 확장 ──────────────────────────── */
    { id: 'hairpin_blossom', name: '벚꽃 머리핀', icon: '🌸', price: 100,  slot: 'head', rarity: 'common',    ds: '머리에 내려앉은 벚꽃 한 송이' },
    { id: 'santa_hat',       name: '산타 모자',   icon: '🎅', price: 260,  slot: 'head', rarity: 'rare',      ds: '폭신한 흰 털이 달린 빨간 산타 모자' },
    { id: 'tiara',           name: '수정 티아라', icon: '💎', price: 460,  slot: 'head', rarity: 'epic',      ds: '수정 뾰족이가 반짝이는 가느다란 티아라' },
    { id: 'unicorn_horn',    name: '유니콘 뿔',   icon: '🦄', price: 780,  slot: 'head', rarity: 'legendary', ds: '무지갯빛이 도는 나선 뿔' },
    /* ── 눈 (+4) ──────────────────────────────────────────────── */
    { id: 'heart_glasses',   name: '하트 안경',   icon: '😍', price: 120,  slot: 'eye',  rarity: 'common',    ds: '하트 렌즈로 세상을 보는 안경' },
    { id: 'monocle',         name: '탐정 모노클', icon: '🧐', price: 260,  slot: 'eye',  rarity: 'rare',      ds: '한쪽 눈에 끼우는 금테 모노클 · 촌철살인' },
    { id: 'frost_lens',      name: '서리 눈꽃 렌즈', icon: '❄️', price: 460, slot: 'eye', rarity: 'epic',     ds: '눈꽃이 자라난 얼음빛 렌즈' },
    { id: 'void_eyes',       name: '심연의 눈',   icon: '🌌', price: 820,  slot: 'eye',  rarity: 'legendary', ds: '보랏빛으로 빛나는 심연의 눈동자' },
    /* ── 의상 (+4) ────────────────────────────────────────────── */
    { id: 'sailor',          name: '세일러 교복', icon: '⛵', price: 120,  slot: 'body', rarity: 'common',    ds: '흰 깃과 빨간 스카프의 세일러 교복' },
    { id: 'padding_parka',   name: '겨울 패딩',   icon: '🧣', price: 280,  slot: 'body', rarity: 'rare',      ds: '폭신한 털후드가 달린 크림 패딩' },
    { id: 'hanbok',          name: '새해 한복',   icon: '🎊', price: 480,  slot: 'body', rarity: 'epic',      ds: '옥빛 저고리에 분홍 고름을 두른 한복' },
    { id: 'idol_stage',      name: '아이돌 무대 의상', icon: '✨', price: 760, slot: 'body', rarity: 'legendary', ds: '금장 견장과 스팽글이 빛나는 무대 의상' },
    /* ── 날개·망토 (+4) ───────────────────────────────────────── */
    { id: 'rainbow_wings',   name: '무지개 날개', icon: '🌈', price: 110,  slot: 'back', rarity: 'common',    ds: '파스텔 무지갯빛 깃털 날개' },
    { id: 'snow_wings',      name: '눈꽃 날개',   icon: '❄️', price: 380,  slot: 'back', rarity: 'epic',      ds: '얼음 결정으로 피어난 투명한 날개' },
    { id: 'hero_cape',       name: '히어로 망토', icon: '🦸', price: 420,  slot: 'back', rarity: 'epic',      ds: '바람에 휘날리는 진홍 히어로 망토' },
    { id: 'phoenix_wings',   name: '불사조 날개', icon: '🔥', price: 1400, slot: 'back', rarity: 'mythic',    ds: '불꽃 깃털이 타오르는 불사조의 날개' },
    /* ── 무기·소품 (+4) ───────────────────────────────────────── */
    { id: 'book',            name: '문제집',      icon: '📚', price: 100,  slot: 'hand', rarity: 'common',    ds: '들고 다니면 든든한 두꺼운 문제집' },
    { id: 'bubble_tea',      name: '버블티',      icon: '🧋', price: 180,  slot: 'hand', rarity: 'rare',      ds: '손에 들고 다니는 달콤한 버블티' },
    { id: 'ruler_blade',     name: '30cm 자검',   icon: '📏', price: 300,  slot: 'hand', rarity: 'rare',      ds: '휘두르면 간담이 서늘한 30cm 자 대검' },
    { id: 'star_scepter',    name: '별의 홀',     icon: '🌟', price: 520,  slot: 'hand', rarity: 'epic',      ds: '커다란 별이 빛나는 은빛 홀' },
    /* ── 오라 (+4) ────────────────────────────────────────────── */
    { id: 'petals',          name: '벚꽃 회오리', icon: '🌸', price: 120,  slot: 'aura', rarity: 'common',    ds: '발밑으로 벚꽃잎이 흩날린다' },
    { id: 'snow_aura',       name: '눈 내리는 오라', icon: '🌨️', price: 260, slot: 'aura', rarity: 'rare',    ds: '발밑에 눈송이가 소복이 쌓인다' },
    { id: 'notes',           name: '음표 링',     icon: '🎵', price: 430,  slot: 'aura', rarity: 'epic',      ds: '발밑에서 음표가 떠오르는 노래 고리' },
    { id: 'lightning',       name: '번개 오라',   icon: '⚡', price: 700,  slot: 'aura', rarity: 'legendary', ds: '발밑에서 번개가 치솟는다' }
  ];
  var AV_COS_IDS = AV_COS.map(function (c) { return c.id; });
  function cosItem(id) {
    for (var i = 0; i < AV_COS.length; i++) if (AV_COS[i].id === id) return AV_COS[i];
    return null;
  }
  function cosSlot(id) {
    var it = cosItem(id);
    return it ? it.slot : '';
  }
  /* 추천 코디 세트 — 한 번에 미리 입어 보는 묶음 (무료 머리·표정·옷색도 포함) */
  var AV_SETS = [
    {
      id: 'paladin', name: '천공의 성기사 세트', icon: '🛡️',
      ds: '황금 왕관 · 성기사 갑옷 · 천사 날개 · 번개 삼지창',
      items: ['crown', 'paladin_armor', 'wings', 'thunder_trident', 'star_ring'],
      face: 'cool', color: '#E3A93A'
    },
    {
      id: 'archmage', name: '은하 대마법사 세트', icon: '🌌',
      ds: '마법사 모자 · 은하 안대 · 대마법사 로브 · 은하수 별봉',
      items: ['wizard_hat', 'galaxy_band', 'archmage_robe', 'cloak', 'galaxy_staff', 'blackhole'],
      face: 'star', hair: 'long', color: '#8260C6'
    },
    {
      id: 'cyber', name: '사이버 천재 세트', icon: '🤖',
      ds: '네온 후드 · 사이버 고글 · 후드집업 · 메카 제트팩',
      items: ['hood', 'goggles', 'hoodie', 'jetpack', 'golden_calc', 'star_ring'],
      face: 'focus', hair: 'twoblock', color: '#3C9BD8'
    },
    {
      id: 'fox', name: '구미호 불꽃 세트', icon: '🦊',
      ds: '고양이 귀 · 붉은 각성 안광 · 구미호 불꽃 꼬리 · 불꽃 오라',
      items: ['cat_ears', 'red_awaken', 'fox_tail', 'aura', 'grimoire'],
      face: 'cat', hair: 'long', color: '#CE4A40'
    },
    {
      id: 'spring', name: '벚꽃 봄날 세트', icon: '🌸',
      ds: '벚꽃 머리핀 · 벚꽃 회오리 · 무지개 날개',
      items: ['hairpin_blossom', 'petals', 'rainbow_wings'],
      face: 'blush', hair: 'hime', color: '#DE6C9B'
    },
    {
      id: 'winter', name: '겨울 산타 세트', icon: '🎅',
      ds: '산타 모자 · 크림 패딩 · 눈꽃 날개 · 눈 내리는 오라',
      items: ['santa_hat', 'padding_parka', 'snow_wings', 'snow_aura'],
      face: 'grin', hair: 'rollbun', color: '#DFD3AE'
    },
    {
      id: 'newyear', name: '새해 한복 세트', icon: '🎊',
      ds: '옥빛 한복 · 수정 티아라 · 음표 링',
      items: ['hanbok', 'tiara', 'notes'],
      face: 'happy', hair: 'halfup', color: '#C7A22A'
    },
    {
      id: 'honor', name: '우등생 세트', icon: '📚',
      ds: '문제집 · 하트 안경 · GNS 학원 점퍼',
      items: ['book', 'heart_glasses', 'jumper'],
      face: 'focus', hair: 'pixie', color: '#3A3E96'
    },
    {
      id: 'hero', name: '정의의 히어로 세트', icon: '🦸',
      ds: '히어로 망토 · 성기사 갑옷 · 번개 트라이던트 · 번개 오라',
      items: ['hero_cape', 'paladin_armor', 'thunder_trident', 'lightning'],
      face: 'cool', hair: 'longspiky', color: '#B23A48'
    },
    {
      id: 'unicorn', name: '무지개 유니콘 세트', icon: '🦄',
      ds: '유니콘 뿔 · 눈꽃 날개 · 별의 홀 · 벚꽃 회오리',
      items: ['unicorn_horn', 'snow_wings', 'star_scepter', 'petals'],
      face: 'star', hair: 'curlylong', color: '#A9C4E8'
    }
  ];
  /* 같은 부위는 하나만 — 나중에 입은 것이 앞선 것을 밀어낸다 */
  function normCosList(v) {
    var out = [], seen = {};
    (Array.isArray(v) ? v : []).forEach(function (id) {
      id = String(id == null ? '' : id);
      var it = cosItem(id);
      if (!it || seen[id] || seen['@' + it.slot]) return;
      seen[id] = 1; seen['@' + it.slot] = 1; out.push(id);
    });
    return out;
  }
  function cosWornOf(list, slot) {
    list = list || [];
    for (var i = 0; i < list.length; i++) {
      var it = cosItem(list[i]);
      if (it && it.slot === slot) return it.id;
    }
    return null;
  }
  var AV_DEF = { hair: 'short', color: '#34518F', acc: 'none', face: 'sparkle' };
  /* 🧑‍🎓 학생 주인공 4명 — 3D 모델(student-boy1·boy2·girl1·girl2.glb)과 1:1.
     학생명부에 등록할 때 한 번 고른다 (상점에서는 바꾸지 못한다). 새 3D 모델이 오면 파일만 바꿔 끼운다. */
  var AV_MODELS = [
    { id: 'boy1',  name: '주인공 1', sub: '남학생 · 안경', hair: 'short' },
    { id: 'boy2',  name: '주인공 2', sub: '남학생', hair: 'spiky' },
    { id: 'girl1', name: '주인공 3', sub: '여학생', hair: 'long' },
    { id: 'girl2', name: '주인공 4', sub: '여학생', hair: 'pony' }
  ];
  function avModelOk(m) { for (var i = 0; i < AV_MODELS.length; i++) if (AV_MODELS[i].id === m) return true; return false; }
  var AV_OL = '#2A2233';

  function avHex(v) {
    var s = String(v == null ? '' : v).trim().toLowerCase();
    for (var i = 0; i < AV_COLORS.length; i++) if (AV_COLORS[i].id === s || AV_COLORS[i].v.toLowerCase() === s) return AV_COLORS[i].v;
    return /^#[0-9a-f]{6}$/.test(s) ? s : AV_DEF.color;
  }
  function normAvatar(v) {
    var o = isObj(v) ? v : {};
    var hair = String(o.hair == null ? '' : o.hair), acc = String(o.acc == null ? '' : o.acc);
    var face = String(o.face == null ? '' : o.face);
    var okHair = hair, okAcc = acc, okFace = face;
    for (var i = 0; i < AV_HAIRS.length; i++) if (AV_HAIRS[i].id === hair) { okHair = hair; break; }
    if (i >= AV_HAIRS.length) okHair = AV_DEF.hair;
    for (var j = 0; j < AV_ACCS.length; j++) if (AV_ACCS[j].id === acc) { okAcc = acc; break; }
    if (j >= AV_ACCS.length) okAcc = AV_DEF.acc;
    for (var k = 0; k < AV_FACES.length; k++) if (AV_FACES[k].id === face) { okFace = face; break; }
    if (k >= AV_FACES.length) okFace = AV_DEF.face;
    var out = { hair: okHair, color: avHex(o.color), acc: okAcc, face: okFace, cos: normCosList(o.cos) };
    var mdl = String(o.model == null ? '' : o.model);
    if (avModelOk(mdl)) out.model = mdl;          /* 고른 주인공 — 없으면 예전처럼 머리 모양으로 정한다 */
    return out;
  }
  function avShade(hex, k) {
    var h = String(hex || '').replace('#', '');
    if (h.length === 3) h = h[0] + h[0] + h[1] + h[1] + h[2] + h[2];
    var n = parseInt(h, 16); if (!isFinite(n)) n = 0x34518F;
    var f = function (x) { return Math.max(0, Math.min(255, Math.round(x))); };
    return 'rgb(' + f(((n >> 16) & 255) * k) + ',' + f(((n >> 8) & 255) * k) + ',' + f((n & 255) * k) + ')';
  }
  function avRgba(hex, a) {
    var h = String(hex || '').replace('#', '');
    if (h.length === 3) h = h[0] + h[0] + h[1] + h[1] + h[2] + h[2];
    var n = parseInt(h, 16); if (!isFinite(n)) n = 0x34518F;
    return 'rgba(' + ((n >> 16) & 255) + ',' + ((n >> 8) & 255) + ',' + (n & 255) + ',' + a + ')';
  }
  function avRR(ctx, x, y, w, h, r) {
    r = Math.min(r, Math.abs(w) / 2, Math.abs(h) / 2);
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.lineTo(x + w - r, y); ctx.quadraticCurveTo(x + w, y, x + w, y + r);
    ctx.lineTo(x + w, y + h - r); ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
    ctx.lineTo(x + r, y + h); ctx.quadraticCurveTo(x, y + h, x, y + h - r);
    ctx.lineTo(x, y + r); ctx.quadraticCurveTo(x, y, x + r, y);
    ctx.closePath();
  }
  function avEll(ctx, x, y, rx, ry, rot) {
    ctx.beginPath(); ctx.ellipse(x, y, Math.abs(rx), Math.abs(ry), rot || 0, 0, Math.PI * 2);
  }
  function avLG(ctx, x0, y0, x1, y1, c0, c1, c2) {
    var g = ctx.createLinearGradient(x0, y0, x1, y1);
    g.addColorStop(0, c0);
    if (c2 != null) { g.addColorStop(0.55, c1); g.addColorStop(1, c2); }
    else g.addColorStop(1, c1);
    return g;
  }
  function avRG(ctx, x, y, r, stops) {
    var g = ctx.createRadialGradient(x, y, 0, x, y, r);
    for (var i = 0; i < stops.length; i++) g.addColorStop(stops[i][0], stops[i][1]);
    return g;
  }
  function avStarPath(ctx, cx, cy, R, pts, inner, rot) {
    ctx.beginPath();
    for (var i = 0; i < pts * 2; i++) {
      var a = (rot == null ? -Math.PI / 2 : rot) + i * Math.PI / pts;
      var rr = (i % 2) ? R * inner : R;
      var x = cx + Math.cos(a) * rr, y = cy + Math.sin(a) * rr;
      if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    }
    ctx.closePath();
  }
  function avSparkle(ctx, x, y, r, color, alpha) {
    ctx.save();
    if (alpha != null) ctx.globalAlpha = alpha;
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.moveTo(x, y - r);
    ctx.quadraticCurveTo(x + r * 0.18, y - r * 0.18, x + r, y);
    ctx.quadraticCurveTo(x + r * 0.18, y + r * 0.18, x, y + r);
    ctx.quadraticCurveTo(x - r * 0.18, y + r * 0.18, x - r, y);
    ctx.quadraticCurveTo(x - r * 0.18, y - r * 0.18, x, y - r);
    ctx.closePath(); ctx.fill();
    ctx.restore();
  }
  function avDot(ctx, x, y, r, color) { ctx.fillStyle = color; ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill(); }

  /* ===== 머리카락 ==================================================== */
  /* 얼굴 뒤로 지나가는 부분 (긴 머리·묶은 머리 꼬리) */
  function avHairBack(ctx, style, hair, hairD, hairL) {
    ctx.fillStyle = hair; ctx.strokeStyle = AV_OL; ctx.lineWidth = 1.5; ctx.lineJoin = 'round';
    if (style === 'long') {
      var gl = avLG(ctx, -22, 16, 22, 58, hair, hairD);
      ctx.fillStyle = gl;
      ctx.beginPath();
      ctx.moveTo(-20.5, 20); ctx.quadraticCurveTo(-25, 40, -21, 55);
      ctx.quadraticCurveTo(0, 60, 21, 55); ctx.quadraticCurveTo(25, 40, 20.5, 20);
      ctx.closePath(); ctx.fill(); ctx.stroke();
      ctx.strokeStyle = avRgba(hairL, .75); ctx.lineWidth = 1.6;
      ctx.beginPath(); ctx.moveTo(-14, 26); ctx.quadraticCurveTo(-17, 42, -14.6, 53); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(13, 27); ctx.quadraticCurveTo(16, 42, 13.6, 53); ctx.stroke();
    } else if (style === 'pony') {
      ctx.save(); ctx.translate(19, 32); ctx.rotate(0.36);
      ctx.fillStyle = avLG(ctx, -7, -14, 7, 16, hairL, hair, hairD);
      ctx.beginPath(); ctx.ellipse(0, 0, 7.2, 14.5, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = avRgba(hairL, .55); avEll(ctx, -2, -2, 2.4, 6, -0.2); ctx.fill();
      ctx.restore();
    } else if (style === 'twin') {
      [-1, 1].forEach(function (s) {
        ctx.save(); ctx.translate(s * 21.5, 34); ctx.rotate(s * 0.22);
        ctx.fillStyle = avLG(ctx, -7, -12, 7, 14, hairL, hair, hairD);
        ctx.beginPath(); ctx.ellipse(0, 0, 6.6, 12.5, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
        ctx.fillStyle = avRgba(hairL, .5); avEll(ctx, s * -1.4, -1, 2.2, 5.4, 0); ctx.fill();
        ctx.restore();
      });
    } else if (style === 'bun') {
      ctx.fillStyle = avLG(ctx, -9, -3, 9, 12, hairL, hair, hairD);
      ctx.beginPath(); ctx.ellipse(0, 3.6, 8.6, 7.6, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = avRgba(hairL, .55); avEll(ctx, -1.6, 2.4, 4.4, 3.2, -0.4); ctx.fill();
      ctx.strokeStyle = '#C8623E'; ctx.lineWidth = 1.6;
      ctx.beginPath(); ctx.arc(0, 8.4, 4.6, 0.12 * Math.PI, 0.88 * Math.PI); ctx.stroke();
    } else if (style === 'wave') {
      ctx.fillStyle = avLG(ctx, -28, 16, 28, 60, hair, hairD);
      ctx.beginPath();
      ctx.moveTo(-20, 17);
      ctx.bezierCurveTo(-29, 27, -24.5, 36, -29, 46);
      ctx.bezierCurveTo(-25, 55, -16, 52, -10, 58);
      ctx.bezierCurveTo(-2, 62, 2, 58, 10, 60);
      ctx.bezierCurveTo(17, 62, 24, 55, 28, 50);
      ctx.bezierCurveTo(24.5, 40, 28, 28, 20, 17);
      ctx.closePath(); ctx.fill(); ctx.stroke();
      ctx.strokeStyle = avRgba(hairL, .6); ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.moveTo(-22, 30); ctx.quadraticCurveTo(-17, 40, -21, 50); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(21, 31); ctx.quadraticCurveTo(17, 41, 21, 51); ctx.stroke();
    } else if (style === 'twoblock') {
      ctx.fillStyle = avLG(ctx, -24, 16, 24, 40, hair, hairD);
      ctx.beginPath();
      ctx.moveTo(-21, 18);
      ctx.quadraticCurveTo(-24, 30, -22.4, 37);
      ctx.quadraticCurveTo(-10, 40, 0, 39.4);
      ctx.quadraticCurveTo(10, 40, 22.4, 37);
      ctx.quadraticCurveTo(24, 30, 21, 18);
      ctx.closePath(); ctx.fill(); ctx.stroke();
      ctx.strokeStyle = avRgba(hairL, .5); ctx.lineWidth = 1.3;
      ctx.beginPath(); ctx.moveTo(-19, 26); ctx.quadraticCurveTo(-16, 33, -17, 37); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(19, 26); ctx.quadraticCurveTo(16, 33, 17, 37); ctx.stroke();
    } else if (style === 'wolf') {
      ctx.fillStyle = avLG(ctx, -26, 16, 26, 52, hair, hairD);
      ctx.beginPath();
      ctx.moveTo(-21, 17);
      ctx.bezierCurveTo(-27, 28, -24, 40, -27, 49);
      ctx.lineTo(-18, 45); ctx.lineTo(-13, 52); ctx.lineTo(-6, 46); ctx.lineTo(0, 53);
      ctx.lineTo(6, 46); ctx.lineTo(13, 52); ctx.lineTo(18, 45); ctx.lineTo(27, 49);
      ctx.bezierCurveTo(24, 40, 27, 28, 21, 17);
      ctx.closePath(); ctx.fill(); ctx.stroke();
      ctx.strokeStyle = avRgba(hairL, .55); ctx.lineWidth = 1.4;
      ctx.beginPath(); ctx.moveTo(-19, 28); ctx.quadraticCurveTo(-15, 40, -17, 46); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(19, 28); ctx.quadraticCurveTo(15, 40, 17, 46); ctx.stroke();
    } else if (style === 'halfbun') {
      ctx.fillStyle = avLG(ctx, -21, 16, 21, 62, hair, hairD);
      ctx.beginPath();
      ctx.moveTo(-20, 18);
      ctx.quadraticCurveTo(-23.5, 40, -20.4, 60);
      ctx.quadraticCurveTo(0, 65, 20.4, 60);
      ctx.quadraticCurveTo(23.5, 40, 20, 18);
      ctx.closePath(); ctx.fill(); ctx.stroke();
      ctx.strokeStyle = avRgba(hairL, .55); ctx.lineWidth = 1.4;
      ctx.beginPath(); ctx.moveTo(-13, 28); ctx.quadraticCurveTo(-16, 45, -13.4, 57); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(13, 28); ctx.quadraticCurveTo(16, 45, 13.4, 57); ctx.stroke();
    }
  }
  /* 앞머리 — 얼굴 위를 덮는 부분 */
  function avHairTop(ctx, style, hair, hairD, hairL) {
    ctx.lineJoin = 'round'; ctx.lineCap = 'round';
    /* 1) 두상 덮개 — 이마 한가운데(y≈16)까지 내려오는 머리선 */
    ctx.fillStyle = avLG(ctx, 0, -2, 0, 27, hair, hair, hairD);
    ctx.strokeStyle = AV_OL; ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.moveTo(-20.4, 27.6);
    ctx.bezierCurveTo(-21.6, 4.6, -12, -1.8, 0, -1.8);
    ctx.bezierCurveTo(12, -1.8, 21.6, 4.6, 20.4, 27.6);
    ctx.bezierCurveTo(17.6, 21.6, 11.6, 17.2, 4.4, 16.2);
    ctx.bezierCurveTo(-3.2, 15.2, -13.6, 18.6, -20.4, 27.6);
    ctx.closePath(); ctx.fill(); ctx.stroke();
    /* 윤기 */
    ctx.strokeStyle = avRgba(hairL, .6); ctx.lineWidth = 1.1;
    ctx.beginPath(); ctx.moveTo(-11.4, 7.6); ctx.quadraticCurveTo(-2.2, 2.8, 7.6, 5.6); ctx.stroke();

    /* 귀 앞으로 흘러내린 머리 갈래 */
    var lock = function (s, len) {
      len = len || 38;
      ctx.fillStyle = hair; ctx.strokeStyle = AV_OL; ctx.lineWidth = 1.3;
      ctx.beginPath();
      ctx.moveTo(s * 19, 21.6);
      ctx.quadraticCurveTo(s * 23, 28, s * 21.6, len);
      ctx.quadraticCurveTo(s * 19.4, len + 3.2, s * 16.8, len - 1.6);
      ctx.quadraticCurveTo(s * 18.6, 30, s * 16, 23.4);
      ctx.closePath(); ctx.fill(); ctx.stroke();
      ctx.strokeStyle = avRgba(hairL, .45); ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(s * 19.4, 25); ctx.quadraticCurveTo(s * 20.4, 30, s * 19.6, len - 4); ctx.stroke();
    };
    /* 옆으로 쓸어 넘긴 앞머리 */
    var sweep = function () {
      ctx.fillStyle = avLG(ctx, -18, 4, 18, 22, hairL, hair, hairD);
      ctx.strokeStyle = AV_OL; ctx.lineWidth = 1.4;
      ctx.beginPath();
      ctx.moveTo(-20.2, 26.4);
      ctx.bezierCurveTo(-19, 8.4, 6, 2.4, 17.4, 6.6);
      ctx.bezierCurveTo(11, 16.6, -2.6, 18.6, -12.4, 22.6);
      ctx.quadraticCurveTo(-16.6, 25, -20.2, 26.4);
      ctx.closePath(); ctx.fill(); ctx.stroke();
      ctx.strokeStyle = avRgba(hairL, .7); ctx.lineWidth = 1.2;
      ctx.beginPath(); ctx.moveTo(-14.4, 17.4); ctx.quadraticCurveTo(-2, 11.4, 11.4, 10.4); ctx.stroke();
      ctx.strokeStyle = avRgba(hairD, .45); ctx.lineWidth = 1.1;
      ctx.beginPath(); ctx.moveTo(-9.6, 20.4); ctx.quadraticCurveTo(1, 15.4, 9.6, 13.4); ctx.stroke();
    };

    if (style === 'bob') {
      ctx.fillStyle = avLG(ctx, 0, 6, 0, 40, hair, hairD);
      ctx.strokeStyle = AV_OL; ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(-21, 39); ctx.quadraticCurveTo(-23, 22, -17.5, 12);
      ctx.quadraticCurveTo(0, 4.4, 17.5, 12); ctx.quadraticCurveTo(23, 22, 21, 39);
      ctx.quadraticCurveTo(14.4, 41, 14.8, 30); ctx.quadraticCurveTo(15.6, 18.4, 0, 17);
      ctx.quadraticCurveTo(-15.6, 18.4, -14.8, 30); ctx.quadraticCurveTo(-14.4, 41, -21, 39);
      ctx.closePath(); ctx.fill(); ctx.stroke();
      ctx.strokeStyle = avRgba(hairL, .5); ctx.lineWidth = 1.1;
      ctx.beginPath(); ctx.moveTo(-14.6, 22); ctx.quadraticCurveTo(-8, 17.4, -2, 19); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(14.6, 24); ctx.quadraticCurveTo(9, 18.6, 3, 20); ctx.stroke();
    } else if (style === 'twoblock') {
      ctx.fillStyle = avLG(ctx, 0, 6, 0, 24, hair, hair, hairD);
      ctx.strokeStyle = AV_OL; ctx.lineWidth = 1.4;
      ctx.beginPath();
      ctx.moveTo(-18.8, 22.4);
      ctx.bezierCurveTo(-19, 8, 19, 8, 18.8, 22.4);
      ctx.quadraticCurveTo(0, 24.6, -18.8, 22.4);
      ctx.closePath(); ctx.fill(); ctx.stroke();
      ctx.strokeStyle = avRgba(hairD, .5); ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(-5.2, 11.4); ctx.lineTo(-6, 22); ctx.stroke();
      ctx.strokeStyle = avRgba(hairL, .5); ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(2.4, 11); ctx.quadraticCurveTo(9, 13.4, 14.6, 19); ctx.stroke();
      lock(-1, 28); lock(1, 28);
    } else if (style === 'spiky') {
      ctx.fillStyle = hair; ctx.strokeStyle = AV_OL; ctx.lineWidth = 1.4;
      ctx.beginPath();
      ctx.moveTo(-19.2, 19.4);
      ctx.lineTo(-15.6, 3.4); ctx.lineTo(-11, 14.4); ctx.lineTo(-6.4, -1.2); ctx.lineTo(-1.2, 13.4);
      ctx.lineTo(4.6, 0.4); ctx.lineTo(9.6, 14.2); ctx.lineTo(15, 5.6); ctx.lineTo(19.4, 20);
      ctx.quadraticCurveTo(0, 12.6, -19.2, 19.4);
      ctx.closePath(); ctx.fill(); ctx.stroke();
      ctx.strokeStyle = avRgba(hairL, .6); ctx.lineWidth = 1.1;
      ctx.beginPath(); ctx.moveTo(-5.4, 6.6); ctx.lineTo(-3.2, 13.4); ctx.stroke();
      lock(-1, 30); lock(1, 30);
    } else if (style === 'curl') {
      ctx.fillStyle = hair; ctx.strokeStyle = AV_OL; ctx.lineWidth = 1.3;
      [[-16.4, 12.6, 5.6], [-9.4, 6.4, 6.2], [-1, 3.8, 6.6], [7.4, 6.4, 6.2], [15.2, 12.6, 5.6],
       [-18.6, 21.4, 4.6], [18.4, 21.4, 4.6], [-6, 13.6, 5], [6, 13.6, 5]].forEach(function (c, ci) {
        ctx.fillStyle = ci % 2 ? hairD : hair;
        ctx.beginPath(); ctx.arc(c[0], c[1], c[2], 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      });
      ctx.strokeStyle = avRgba(hairL, .7); ctx.lineWidth = 1.2;
      ctx.beginPath(); ctx.arc(-2.4, 7.4, 4, 1.1 * Math.PI, 1.9 * Math.PI); ctx.stroke();
      lock(-1, 34); lock(1, 34);
    } else if (style === 'wave') {
      sweep();
      lock(-1, 46); lock(1, 46);
      /* 물결 잔머리 */
      ctx.strokeStyle = avRgba(hairL, .5); ctx.lineWidth = 1.2;
      ctx.beginPath(); ctx.moveTo(15.4, 26); ctx.quadraticCurveTo(18.4, 33, 15.6, 41); ctx.stroke();
    } else if (style === 'wolf') {
      [-1, 1].forEach(function (s) {
        ctx.fillStyle = avLG(ctx, s * 2, 8, s * 16, 24, hairL, hair, hairD);
        ctx.strokeStyle = AV_OL; ctx.lineWidth = 1.3;
        ctx.beginPath();
        ctx.moveTo(s * 2.4, 9.6);
        ctx.bezierCurveTo(s * 8.6, 7.4, s * 16.2, 11.4, s * 18.6, 22.4);
        ctx.quadraticCurveTo(s * 12.4, 19.6, s * 8.2, 15.4);
        ctx.quadraticCurveTo(s * 5.2, 11.6, s * 2.4, 9.6);
        ctx.closePath(); ctx.fill(); ctx.stroke();
      });
      lock(-1, 45); lock(1, 45);
      ctx.strokeStyle = avRgba(hairD, .5); ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(0, 10); ctx.lineTo(0.4, 17.4); ctx.stroke();
    } else if (style === 'halfbun') {
      [-1, 1].forEach(function (s) {
        ctx.fillStyle = hair; ctx.strokeStyle = AV_OL; ctx.lineWidth = 1.3;
        ctx.beginPath();
        ctx.moveTo(s * 0.8, 5);
        ctx.bezierCurveTo(s * 8, 8, s * 15.6, 13.4, s * 18.4, 23.4);
        ctx.quadraticCurveTo(s * 10.6, 20.4, s * 5.4, 15);
        ctx.quadraticCurveTo(s * 2.4, 10.4, s * 0.8, 5);
        ctx.closePath(); ctx.fill(); ctx.stroke();
      });
      lock(-1, 44); lock(1, 44);
      /* 반묶음 동그라미 */
      ctx.fillStyle = avLG(ctx, -7, -4, 7, 10, hairL, hair, hairD);
      ctx.beginPath(); ctx.ellipse(0, 1.8, 6.8, 6.2, 0, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = AV_OL; ctx.lineWidth = 1.3; ctx.stroke();
      ctx.strokeStyle = '#C8623E'; ctx.lineWidth = 1.6;
      ctx.beginPath(); ctx.arc(0, 7.4, 3.6, 0.08 * Math.PI, 0.92 * Math.PI); ctx.stroke();
    } else if (style === 'pony') {
      ctx.fillStyle = '#7A5BC4'; ctx.strokeStyle = '#3A2A63'; ctx.lineWidth = 1;
      avEll(ctx, 18.4, 12.4, 3.2, 2.4, 0); ctx.fill(); ctx.stroke();
      lock(-1, 34); lock(1, 30);
    } else if (style === 'twin') {
      ctx.fillStyle = '#EF7FA8'; ctx.strokeStyle = '#A8486B'; ctx.lineWidth = 1;
      avEll(ctx, -18.8, 26, 3.2, 2.4, 0); ctx.fill(); ctx.stroke();
      avEll(ctx, 18.8, 26, 3.2, 2.4, 0); ctx.fill(); ctx.stroke();
      lock(-1, 32); lock(1, 32);
    } else if (style === 'bun') {
      ctx.strokeStyle = '#C8623E'; ctx.lineWidth = 1.6;
      ctx.beginPath(); ctx.arc(0, 9.4, 4.6, 0.12 * Math.PI, 0.88 * Math.PI); ctx.stroke();
      lock(-1, 33); lock(1, 33);
    } else if (style === 'long') {
      lock(-1, 44); lock(1, 44);
      ctx.strokeStyle = avRgba(hairL, .55); ctx.lineWidth = 1.1;
      ctx.beginPath(); ctx.moveTo(-2.6, 14.4); ctx.quadraticCurveTo(-7.6, 20, -9.4, 28); ctx.stroke();
      ctx.strokeStyle = avRgba(hairD, .4); ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(2.2, 15); ctx.quadraticCurveTo(7, 20.6, 8.6, 27.4); ctx.stroke();
    } else {
      /* short — 짧은 옆머리 + 잔머리 */
      [-1, 1].forEach(function (s) {
        ctx.fillStyle = hair; ctx.strokeStyle = AV_OL; ctx.lineWidth = 1.2;
        ctx.beginPath();
        ctx.moveTo(s * 18.6, 20.6);
        ctx.quadraticCurveTo(s * 21.6, 26, s * 20.2, 30.6);
        ctx.quadraticCurveTo(s * 18.2, 32, s * 16.8, 29.2);
        ctx.quadraticCurveTo(s * 18, 24.6, s * 16, 22);
        ctx.closePath(); ctx.fill(); ctx.stroke();
      });
      /* 이마로 내려온 잔머리 두 갈래 */
      [-1, 1].forEach(function (sd) {
        ctx.fillStyle = avLG(ctx, sd * 16, 10, sd * 2, 20, hairL, hair, hairD);
        ctx.strokeStyle = AV_OL; ctx.lineWidth = 1.2;
        ctx.beginPath();
        ctx.moveTo(sd * 19.8, 23.6);
        ctx.quadraticCurveTo(sd * 13.6, 11.6, sd * 2.6, 10.4);
        ctx.quadraticCurveTo(sd * 8.4, 14.4, sd * 10.6, 17.4);
        ctx.quadraticCurveTo(sd * 14.6, 21.6, sd * 19.8, 23.6);
        ctx.closePath(); ctx.fill(); ctx.stroke();
      });
      ctx.strokeStyle = avRgba(hairD, .55); ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(-6.4, 11.4); ctx.quadraticCurveTo(-6.2, 14.6, -7.4, 17.2); ctx.stroke();
    }
  }

  /* ===== 표정 ======================================================== */
  function avFace(ctx, skin, skinD, style) {
    style = style || 'sparkle';
    var cheek = 0.30;
    if (style === 'happy') cheek = 0.46;
    if (style === 'blush') cheek = 0.62;
    if (style === 'cat') cheek = 0.34;
    ctx.fillStyle = avRgba('#EE7A7A', cheek);
    avEll(ctx, -12.6, 32.6, style === 'blush' ? 5.6 : 4.4, style === 'blush' ? 3.4 : 2.7, 0.1); ctx.fill();
    avEll(ctx, 12.6, 32.6, style === 'blush' ? 5.6 : 4.4, style === 'blush' ? 3.4 : 2.7, -0.1); ctx.fill();
    if (style === 'blush') {
      ctx.fillStyle = avRgba('#F2688C', .22);
      avEll(ctx, -12.9, 32.4, 4, 1.1, 0.1); ctx.fill();
      avEll(ctx, 12.9, 32.4, 4, 1.1, -0.1); ctx.fill();
    }

    function openEye(x, y, rx, ry, iris) {
      ctx.fillStyle = '#2C2431';
      avEll(ctx, x, y, rx, ry, 0); ctx.fill();
      ctx.fillStyle = iris || '#6A5588';
      avEll(ctx, x, y + ry * 0.22, rx * 0.72, ry * 0.72, 0); ctx.fill();
      ctx.fillStyle = avRgba('#231C2B', .85);
      avEll(ctx, x, y + ry * 0.16, rx * 0.34, ry * 0.40, 0); ctx.fill();
      ctx.fillStyle = 'rgba(255,255,255,.94)';
      ctx.beginPath(); ctx.arc(x - rx * 0.34, y - ry * 0.36, Math.min(1.5, rx * 0.42), 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = 'rgba(255,255,255,.55)';
      ctx.beginPath(); ctx.arc(x + rx * 0.30, y + ry * 0.42, Math.min(.95, rx * 0.26), 0, Math.PI * 2); ctx.fill();
    }
    function brow(x1, y1, cx, cy, x2, y2, w) {
      ctx.strokeStyle = '#4A3229'; ctx.lineWidth = w || 1.5; ctx.lineCap = 'round';
      ctx.beginPath(); ctx.moveTo(x1, y1); ctx.quadraticCurveTo(cx, cy, x2, y2); ctx.stroke();
    }
    function mouthSmile(y, w) {
      ctx.strokeStyle = '#A4544C'; ctx.lineWidth = 1.6; ctx.lineCap = 'round';
      ctx.beginPath(); ctx.arc(0, y, w || 3.6, 0.20 * Math.PI, 0.80 * Math.PI); ctx.stroke();
    }
    function mouthOpen(y, w, h) {
      ctx.fillStyle = '#8E3D46'; ctx.strokeStyle = '#6E2B34'; ctx.lineWidth = 1.1;
      ctx.beginPath(); ctx.moveTo(-w, y); ctx.quadraticCurveTo(0, y + h, w, y); ctx.quadraticCurveTo(0, y + h * 0.42, -w, y); ctx.fill(); ctx.stroke();
      ctx.fillStyle = '#E8737F';
      avEll(ctx, 0, y + h * 0.62, w * 0.55, h * 0.30, 0); ctx.fill();
    }

    if (style === 'wink') {
      /* 왼쪽 눈 감음 */
      ctx.strokeStyle = '#2C2431'; ctx.lineWidth = 1.9; ctx.lineCap = 'round';
      ctx.beginPath(); ctx.arc(-7.6, 27.6, 4.4, 1.14 * Math.PI, 1.86 * Math.PI); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(-12, 26.4); ctx.lineTo(-13.6, 24.6); ctx.stroke();
      openEye(7.6, 27.2, 3.9, 4.8, '#7B6AA8');
      brow(-11.2, 21.2, -7.6, 19.4, -4.4, 21);
      brow(4.4, 20.2, 7.6, 18.6, 11.2, 20.4);
      mouthOpen(32.6, 3.2, 3.4);
    } else if (style === 'happy') {
      [-7.6, 7.6].forEach(function (x) {
        ctx.strokeStyle = '#2C2431'; ctx.lineWidth = 2; ctx.lineCap = 'round';
        ctx.beginPath(); ctx.arc(x, 29.4, 4.3, 1.12 * Math.PI, 1.88 * Math.PI); ctx.stroke();
      });
      ctx.strokeStyle = '#4A3229'; ctx.lineWidth = 1.4;
      ctx.beginPath(); ctx.moveTo(-11.4, 20.4); ctx.quadraticCurveTo(-7.6, 18.4, -4.4, 19.8); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(4.4, 19.8); ctx.quadraticCurveTo(7.6, 18.4, 11.4, 20.4); ctx.stroke();
      mouthOpen(32.2, 4.2, 4.4);
    } else if (style === 'cool') {
      [-7.6, 7.6].forEach(function (x) {
        ctx.fillStyle = '#EAE4F2';
        avEll(ctx, x, 27.8, 4.6, 3.2, 0); ctx.fill();
        ctx.fillStyle = '#2C2431';
        avEll(ctx, x, 28.0, 4.2, 2.6, 0); ctx.fill();
        ctx.fillStyle = avRgba('#6A5588', .9);
        avEll(ctx, x, 28.4, 2.6, 2.0, 0); ctx.fill();
        ctx.fillStyle = 'rgba(255,255,255,.9)';
        ctx.beginPath(); ctx.arc(x - 1.4, 27.2, 0.9, 0, Math.PI * 2); ctx.fill();
        ctx.strokeStyle = '#231C2B'; ctx.lineWidth = 1.5; ctx.lineCap = 'round';
        ctx.beginPath(); ctx.moveTo(x - 4.8, 25.4); ctx.lineTo(x + 4.8, 25.2); ctx.stroke();
      });
      brow(-11.6, 21.6, -7.6, 20.2, -3.6, 21.4, 1.7);
      brow(3.6, 21.4, 7.6, 20.2, 11.6, 21.6, 1.7);
      ctx.strokeStyle = '#A4544C'; ctx.lineWidth = 1.6; ctx.lineCap = 'round';
      ctx.beginPath(); ctx.moveTo(0.8, 33.6); ctx.quadraticCurveTo(4.4, 34.8, 6.2, 32.4); ctx.stroke();
    } else if (style === 'cat') {
      [-7.6, 7.6].forEach(function (x) {
        ctx.fillStyle = '#2C2431';
        avEll(ctx, x, 27.4, 3.9, 4.9, 0); ctx.fill();
        ctx.fillStyle = '#E8A23C';
        avEll(ctx, x, 27.8, 2.7, 3.7, 0); ctx.fill();
        ctx.fillStyle = '#1E1824';
        avEll(ctx, x, 27.6, 0.95, 3.4, 0); ctx.fill();
        ctx.fillStyle = 'rgba(255,255,255,.95)';
        ctx.beginPath(); ctx.arc(x - 1.5, 25.8, 1.1, 0, Math.PI * 2); ctx.fill();
      });
      /* 코 · 입 */
      ctx.fillStyle = '#E07C8C';
      ctx.beginPath(); ctx.moveTo(0, 30.2); ctx.lineTo(1.5, 31.4); ctx.lineTo(-1.5, 31.4); ctx.closePath(); ctx.fill();
      ctx.strokeStyle = '#8E4A56'; ctx.lineWidth = 1.3; ctx.lineCap = 'round';
      ctx.beginPath(); ctx.moveTo(0, 31.4); ctx.lineTo(0, 32.4); ctx.stroke();
      ctx.beginPath(); ctx.arc(-1.8, 32.4, 1.9, 0, 0.9 * Math.PI); ctx.stroke();
      ctx.beginPath(); ctx.arc(1.8, 32.4, 1.9, 0.1 * Math.PI, Math.PI); ctx.stroke();
      /* 수염 점 */
      ctx.fillStyle = 'rgba(90,60,50,.35)';
      [[-11.6, 32.6], [-12.6, 34.4], [-13.4, 36.2], [11.6, 32.6], [12.6, 34.4], [13.4, 36.2]].forEach(function (p) { avDot(ctx, p[0], p[1], 0.65, 'rgba(90,60,50,.35)'); });
      brow(-11, 21.4, -7.6, 20.2, -4.6, 21.6, 1.3);
      brow(4.6, 21.6, 7.6, 20.2, 11, 21.4, 1.3);
    } else if (style === 'blush') {
      [-7.6, 7.6].forEach(function (x) {
        ctx.fillStyle = '#2C2431';
        avEll(ctx, x, 28.4, 3.6, 3.8, 0); ctx.fill();
        ctx.fillStyle = '#8B6FB0';
        avEll(ctx, x, 28.8, 2.5, 2.8, 0); ctx.fill();
        ctx.fillStyle = 'rgba(255,255,255,.92)';
        ctx.beginPath(); ctx.arc(x - 1.1, 27.2, 1.25, 0, Math.PI * 2); ctx.fill();
        ctx.strokeStyle = '#231C2B'; ctx.lineWidth = 1.4; ctx.lineCap = 'round';
        ctx.beginPath(); ctx.moveTo(x - 4.6, 24.8); ctx.quadraticCurveTo(x, 22.8, x + 4.6, 24.8); ctx.stroke();
      });
      ctx.strokeStyle = '#4A3229'; ctx.lineWidth = 1.3;
      ctx.beginPath(); ctx.moveTo(-11, 21.6); ctx.quadraticCurveTo(-7.6, 20.4, -4.6, 21.6); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(4.6, 21.6); ctx.quadraticCurveTo(7.6, 20.4, 11, 21.6); ctx.stroke();
      ctx.fillStyle = '#B05F6B';
      avEll(ctx, 0, 33.4, 1.9, 2.2, 0); ctx.fill();
    } else if (style === 'star') {
      [-7.6, 7.6].forEach(function (x) {
        ctx.fillStyle = '#2C2431';
        avEll(ctx, x, 27.4, 3.9, 4.7, 0); ctx.fill();
        ctx.fillStyle = avRgba('#8E6BE0', .9);
        avEll(ctx, x, 27.6, 2.7, 3.5, 0); ctx.fill();
        avSparkle(ctx, x - 1.1, 26.4, 2.3, '#FFFFFF', .98);
        avSparkle(ctx, x + 1.2, 28.9, 1.15, '#E7D7FF', .9);
        avSparkle(ctx, x + (x > 0 ? 4.6 : -4.6), 22.4, 1.5, '#FFF3B8', .85);
      });
      brow(-11.2, 21.2, -7.6, 19.2, -4.4, 21);
      brow(4.4, 21, 7.6, 19.2, 11.2, 21.2);
      mouthSmile(32.8, 3.8);
    } else if (style === 'focus') {
      [-7.6, 7.6].forEach(function (x) {
        ctx.fillStyle = '#EAE4F2';
        avEll(ctx, x, 27.6, 4.2, 4.3, 0); ctx.fill();
        ctx.fillStyle = '#2C2431';
        avEll(ctx, x, 27.8, 3.5, 3.9, 0); ctx.fill();
        ctx.fillStyle = '#4E3F6E';
        avEll(ctx, x - (x > 0 ? 0.6 : -0.6), 27.9, 2.2, 2.7, 0); ctx.fill();
        ctx.fillStyle = 'rgba(255,255,255,.92)';
        ctx.beginPath(); ctx.arc(x - 1.2, 26.4, 1.1, 0, Math.PI * 2); ctx.fill();
      });
      /* 각진 눈썹 — 집중 */
      ctx.strokeStyle = '#4A3229'; ctx.lineWidth = 1.8; ctx.lineCap = 'round';
      ctx.beginPath(); ctx.moveTo(-11.6, 21.4); ctx.lineTo(-4.4, 19.6); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(4.4, 19.6); ctx.lineTo(11.6, 21.4); ctx.stroke();
      ctx.strokeStyle = '#A4544C'; ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.moveTo(-2.4, 33.4); ctx.lineTo(2.4, 33.4); ctx.stroke();
    } else {
      /* sparkle 기본 */
      [-7.6, 7.6].forEach(function (x) {
        ctx.fillStyle = '#2C2431';
        avEll(ctx, x, 27.4, 3.5, 4.5, 0); ctx.fill();
        ctx.fillStyle = avRgba('#6A5588', .92);
        avEll(ctx, x, 27.8, 2.4, 3.1, 0); ctx.fill();
        ctx.fillStyle = 'rgba(255,255,255,.95)';
        ctx.beginPath(); ctx.arc(x - 1.15, 25.9, 1.35, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = 'rgba(255,255,255,.60)';
        ctx.beginPath(); ctx.arc(x + 1.1, 29.2, 0.85, 0, Math.PI * 2); ctx.fill();
      });
      brow(-11.2, 21.2, -7.6, 19.4, -4.4, 21);
      brow(4.4, 21, 7.6, 19.4, 11.2, 21.2);
      mouthSmile(32.6, 3.7);
    }
  }

  /* ===== 기본 소품 (무료) ============================================ */
  function avAcc(ctx, kind, av) {
    if (!kind || kind === 'none') return;
    if (kind === 'cap') {
      ctx.fillStyle = avLG(ctx, 0, 2, 0, 22, '#3C5C92', '#22395F');
      ctx.strokeStyle = AV_OL; ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(-19.6, 18.6); ctx.bezierCurveTo(-19, 2.6, 19, 2.6, 19.6, 18.6);
      ctx.quadraticCurveTo(0, 23, -19.6, 18.6); ctx.closePath(); ctx.fill(); ctx.stroke();
      ctx.fillStyle = '#1B2C4A';
      avEll(ctx, 0, 19.4, 22.4, 4.6, 0); ctx.fill(); ctx.strokeStyle = AV_OL; ctx.lineWidth = 1.3; ctx.stroke();
      ctx.fillStyle = '#F2C868'; ctx.beginPath(); ctx.arc(0, 9.6, 2.4, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = 'rgba(255,255,255,.22)'; ctx.lineWidth = 1.2;
      ctx.beginPath(); ctx.moveTo(-13, 8.4); ctx.quadraticCurveTo(0, 3.6, 13, 8.4); ctx.stroke();
    } else if (kind === 'glasses') {
      ctx.strokeStyle = '#2B2B33'; ctx.lineWidth = 1.8;
      avRR(ctx, -13.6, 22.6, 12.2, 9.6, 3.2); ctx.stroke();
      avRR(ctx, 1.4, 22.6, 12.2, 9.6, 3.2); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(-1.4, 27); ctx.lineTo(1.4, 27); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(-13.6, 26.4); ctx.lineTo(-18.4, 25); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(13.6, 26.4); ctx.lineTo(18.4, 25); ctx.stroke();
      ctx.fillStyle = 'rgba(150,215,255,.20)';
      avRR(ctx, -13.6, 22.6, 12.2, 9.6, 3.2); ctx.fill();
      avRR(ctx, 1.4, 22.6, 12.2, 9.6, 3.2); ctx.fill();
      ctx.fillStyle = 'rgba(255,255,255,.44)';
      ctx.beginPath(); ctx.moveTo(-11.6, 24.2); ctx.lineTo(-8.6, 24.2); ctx.lineTo(-11, 26.6); ctx.closePath(); ctx.fill();
      ctx.beginPath(); ctx.moveTo(3.4, 24.2); ctx.lineTo(6.4, 24.2); ctx.lineTo(4, 26.6); ctx.closePath(); ctx.fill();
    } else if (kind === 'bow') {
      ctx.save(); ctx.translate(-17.6, 13.4); ctx.rotate(-0.35);
      ctx.fillStyle = avLG(ctx, -8, -4, 4, 8, '#FF9CC0', '#E2588C');
      ctx.strokeStyle = AV_OL; ctx.lineWidth = 1.4;
      ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(-8.2, -4.4); ctx.lineTo(-8.2, 4.4); ctx.closePath(); ctx.fill(); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(-1.8, 8.6); ctx.lineTo(3.6, 7.2); ctx.closePath(); ctx.fill(); ctx.stroke();
      ctx.beginPath(); ctx.arc(0, 0, 2.4, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = 'rgba(255,255,255,.4)';
      avEll(ctx, -4.6, -1.8, 1.6, 0.9, -0.5); ctx.fill();
      ctx.restore();
    } else if (kind === 'crown') {
      ctx.fillStyle = avLG(ctx, 0, -2, 0, 12, '#FFF0B0', '#F2C868', '#C98F1E');
      ctx.strokeStyle = '#8A6520'; ctx.lineWidth = 1.3;
      ctx.beginPath();
      ctx.moveTo(-11, 9.5); ctx.lineTo(-11, 1.5); ctx.lineTo(-5.5, 6); ctx.lineTo(0, -0.6);
      ctx.lineTo(5.5, 6); ctx.lineTo(11, 1.5); ctx.lineTo(11, 9.5); ctx.closePath();
      ctx.fill(); ctx.stroke();
      ctx.fillStyle = '#E24C6A'; ctx.beginPath(); ctx.arc(0, 6.4, 1.7, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = '#5AE6F5'; ctx.beginPath(); ctx.arc(-7.6, 6.2, 1.1, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.arc(7.6, 6.2, 1.1, 0, Math.PI * 2); ctx.fill();
    } else if (kind === 'phones') {
      ctx.strokeStyle = avLG(ctx, 0, 4, 0, 40, '#4A5B70', '#232F3D'); ctx.lineWidth = 3.8; ctx.lineCap = 'round';
      ctx.beginPath(); ctx.arc(0, 26, 21.4, 1.06 * Math.PI, 1.94 * Math.PI); ctx.stroke();
      ctx.fillStyle = '#2E3A48';
      avRR(ctx, -25.6, 21.4, 8, 13.4, 3.6); ctx.fill();
      avRR(ctx, 17.6, 21.4, 8, 13.4, 3.6); ctx.fill();
      ctx.fillStyle = avLG(ctx, 0, 23, 0, 33, '#A9F6FF', '#5AE6F5');
      avRR(ctx, -24.2, 24.4, 5.2, 7.4, 2.2); ctx.fill();
      avRR(ctx, 19, 24.4, 5.2, 7.4, 2.2); ctx.fill();
    } else if (kind === 'scarf') {
      ctx.fillStyle = avLG(ctx, -13, 45, 13, 53, '#E86A50', '#C04430');
      ctx.strokeStyle = AV_OL; ctx.lineWidth = 1.4;
      avRR(ctx, -13.4, 45.4, 26.8, 7.6, 3.8); ctx.fill(); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(5.6, 50.4); ctx.quadraticCurveTo(11.4, 56, 8.6, 63);
      ctx.quadraticCurveTo(5.4, 65.6, 3.4, 61.6); ctx.quadraticCurveTo(5.2, 55, 1.8, 50.8);
      ctx.closePath(); ctx.fill(); ctx.stroke();
      ctx.fillStyle = 'rgba(255,255,255,.24)';
      avRR(ctx, -11, 47, 22, 1.9, 0.95); ctx.fill();
      ctx.fillStyle = 'rgba(255,255,255,.16)';
      avRR(ctx, -11, 50, 22, 1.4, 0.7); ctx.fill();
    } else if (kind === 'wizard') {
      ctx.fillStyle = avLG(ctx, 0, -2, 0, 17, '#8B6BD8', '#5A3F96');
      ctx.strokeStyle = '#3A2A63'; ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.moveTo(-20, 15.6); ctx.quadraticCurveTo(-6, 4, 0, -0.8);
      ctx.quadraticCurveTo(7, 4.4, 20, 15.6); ctx.closePath(); ctx.fill(); ctx.stroke();
      ctx.fillStyle = '#4B3382';
      avEll(ctx, 0, 16.2, 22.4, 4.6, 0); ctx.fill(); ctx.strokeStyle = '#3A2A63'; ctx.lineWidth = 1.3; ctx.stroke();
      ctx.fillStyle = '#FFE9A8';
      [[-7, 10.4], [2.6, 7.4], [8.6, 12.4]].forEach(function (p) {
        avSparkle(ctx, p[0], p[1], 1.5, '#FFE9A8', .95);
      });
    }
  }

  /* ===== 코스메틱 그리기 ============================================== */
  function avGlowSpot(ctx, x, y, r, c, a) {
    ctx.fillStyle = avRG(ctx, x, y, r, [[0, avRgba(c, a == null ? .55 : a)], [0.45, avRgba(c, (a == null ? .55 : a) * .42)], [1, avRgba(c, 0)]]);
    ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill();
  }

  /* ── 오라 (발밑) ─────────────────────────────────────────────── */
  function avAuraDraw(ctx, id) {
    if (!id) return;
    if (id === 'clover') {
      avGlowSpot(ctx, 0, 96, 26, '#7BD86A', .30);
      var leaf = function (x, y, rot) {
        ctx.save(); ctx.translate(x, y); ctx.rotate(rot);
        ctx.fillStyle = avLG(ctx, -4, -5, 4, 5, '#B4F28C', '#3E9E46');
        ctx.strokeStyle = '#2C6B32'; ctx.lineWidth = 0.8;
        ctx.beginPath();
        ctx.moveTo(0, 0);
        ctx.bezierCurveTo(-5.8, -2.2, -6.2, -8.4, 0, -10);
        ctx.bezierCurveTo(6.2, -8.4, 5.8, -2.2, 0, 0);
        ctx.closePath(); ctx.fill(); ctx.stroke();
        ctx.strokeStyle = 'rgba(255,255,255,.5)'; ctx.lineWidth = 0.8;
        ctx.beginPath(); ctx.moveTo(0, -1); ctx.quadraticCurveTo(0.7, -5, 0, -8.4); ctx.stroke();
        ctx.restore();
      };
      leaf(-13.4, 95.4, -0.6); leaf(13.4, 95.4, 0.6); leaf(-5.4, 99, -2.4); leaf(5.4, 99, 2.4);
      ctx.strokeStyle = '#3E9E46'; ctx.lineWidth = 1.4;
      ctx.beginPath(); ctx.moveTo(0, 97.4); ctx.quadraticCurveTo(1.2, 100, 0, 102); ctx.stroke();
      avSparkle(ctx, -19, 86, 2, '#D8FFC0', .9);
      avSparkle(ctx, 18, 89, 1.6, '#D8FFC0', .8);
    } else if (id === 'star_ring') {
      avGlowSpot(ctx, 0, 92, 34, '#8FE6FF', .34);
      ctx.save();
      ctx.strokeStyle = avLG(ctx, -30, 88, 30, 96, '#B9FBFF', '#5AE6F5', '#B98CFF');
      ctx.lineWidth = 2.6; ctx.shadowColor = 'rgba(120,230,255,.85)'; ctx.shadowBlur = 8;
      ctx.beginPath(); ctx.ellipse(0, 92.4, 29, 8.4, 0, 0, Math.PI * 2); ctx.stroke();
      ctx.shadowBlur = 0;
      ctx.strokeStyle = 'rgba(200,250,255,.42)'; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.ellipse(0, 92.4, 24, 6.6, 0, 0, Math.PI * 2); ctx.stroke();
      ctx.restore();
      [[-27, 91, 2.4], [-14, 96, 1.8], [2, 99.4, 2.2], [17, 96.4, 1.7], [28, 91.4, 2.2]].forEach(function (p) {
        avSparkle(ctx, p[0], p[1], p[2], '#FFFFFF', .95);
      });
    } else if (id === 'ice_crystal') {
      avGlowSpot(ctx, 0, 92, 32, '#9FDFFF', .32);
      var shard = function (x, y, w, h, tilt) {
        ctx.save(); ctx.translate(x, y); ctx.rotate(tilt || 0);
        ctx.fillStyle = avLG(ctx, 0, -h, 0, 0, 'rgba(240,252,255,.96)', 'rgba(140,214,255,.88)', 'rgba(88,158,220,.78)');
        ctx.strokeStyle = 'rgba(235,250,255,.95)'; ctx.lineWidth = 0.9;
        ctx.beginPath();
        ctx.moveTo(0, -h); ctx.lineTo(w, -h * 0.34); ctx.lineTo(w * 0.44, 0);
        ctx.lineTo(-w * 0.44, 0); ctx.lineTo(-w, -h * 0.34);
        ctx.closePath(); ctx.fill(); ctx.stroke();
        ctx.strokeStyle = 'rgba(255,255,255,.75)'; ctx.lineWidth = 0.8;
        ctx.beginPath(); ctx.moveTo(0, -h); ctx.lineTo(0, -2); ctx.stroke();
        ctx.restore();
      };
      shard(-16.6, 93, 5.2, 19, -0.16); shard(-6, 94, 6.2, 27, -0.04);
      shard(5, 94, 4.8, 22, 0.08); shard(15.4, 93, 5.6, 17, 0.22); shard(0, 95, 3.8, 14, 0);
      ctx.fillStyle = avLG(ctx, -26, 88, 26, 98, 'rgba(226,247,255,.42)', 'rgba(180,225,255,.05)');
      avEll(ctx, 0, 93, 27, 7.4, 0); ctx.fill();
      avSparkle(ctx, -20, 84, 2.2, '#FFFFFF', .9);
      avSparkle(ctx, 19, 86, 1.8, '#E8FAFF', .85);
    } else if (id === 'aura') {
      var g = avRG(ctx, 0, 88, 38, [[0, 'rgba(255,236,160,.72)'], [0.32, 'rgba(255,150,60,.44)'], [0.66, 'rgba(240,70,30,.18)'], [1, 'rgba(220,50,20,0)']]);
      ctx.fillStyle = g; avEll(ctx, 0, 89, 36, 20, 0); ctx.fill();
      for (var i = 0; i < 11; i++) {
        var a = Math.PI + (i / 10) * Math.PI, rr = 10 + (i % 4) * 3.4;
        var fx = Math.cos(a) * rr, fy = 89 + Math.sin(a) * 3.4;
        var hgt = 12 + (i % 3) * 7;
        ctx.fillStyle = avLG(ctx, fx - 4, fy - hgt, fx + 4, fy, 'rgba(255,246,190,.95)', 'rgba(255,150,50,.88)', 'rgba(226,64,24,.20)');
        ctx.beginPath();
        ctx.moveTo(fx - 4.2, fy + 2);
        ctx.quadraticCurveTo(fx - 2.6, fy - hgt * 0.55, fx, fy - hgt);
        ctx.quadraticCurveTo(fx + 2.8, fy - hgt * 0.5, fx + 4.2, fy + 2);
        ctx.closePath(); ctx.fill();
      }
      ctx.fillStyle = 'rgba(255,255,220,.76)';
      avEll(ctx, 0, 96, 15, 3.6, 0); ctx.fill();
    } else if (id === 'rainbow_aurora') {
      var ribbon = function (dy, w, alpha, cols) {
        ctx.save(); ctx.globalAlpha = alpha;
        ctx.strokeStyle = avLG(ctx, -40, 40, 40, 96, cols[0], cols[1], cols[2]);
        ctx.lineWidth = w; ctx.lineCap = 'round';
        ctx.beginPath();
        ctx.moveTo(-34, 96 + dy);
        ctx.bezierCurveTo(-30, 62 + dy, -10, 44 + dy, 0, 62 + dy);
        ctx.bezierCurveTo(10, 80 + dy, 28, 56 + dy, 34, 92 + dy);
        ctx.stroke();
        ctx.restore();
      };
      avGlowSpot(ctx, 0, 90, 36, '#B98CFF', .24);
      ribbon(0, 5.6, .82, ['rgba(255,110,145,.95)', 'rgba(255,222,110,.92)', 'rgba(110,220,255,.95)']);
      ribbon(-7, 4.6, .7, ['rgba(255,185,80,.92)', 'rgba(130,255,175,.88)', 'rgba(170,150,255,.92)']);
      ribbon(6, 4, .64, ['rgba(140,195,255,.9)', 'rgba(255,155,220,.9)', 'rgba(255,232,150,.92)']);
      avSparkle(ctx, -27, 72, 2.4, '#FFFFFF', .9);
      avSparkle(ctx, 25, 66, 2, '#FFFFFF', .8);
      avSparkle(ctx, 4, 48, 1.8, '#FFF6C8', .8);
    } else if (id === 'blackhole') {
      avGlowSpot(ctx, 0, 92, 40, '#7A5BE0', .34);
      /* 강착원반 */
      ctx.save();
      ctx.translate(0, 92);
      ctx.rotate(-0.05);
      for (var k = 0; k < 3; k++) {
        ctx.strokeStyle = avLG(ctx, -34, -4, 34, 4, 'rgba(140,240,255,.85)', 'rgba(185,140,255,.75)', 'rgba(255,120,220,.7)');
        ctx.lineWidth = 2.6 - k * 0.5;
        ctx.beginPath(); ctx.ellipse(0, 0, 31 - k * 3.4, 8.6 - k * 1.2, 0, 0, Math.PI * 2); ctx.stroke();
      }
      ctx.restore();
      /* 사건의 지평선 */
      ctx.fillStyle = avRG(ctx, 0, 92, 13, [[0, '#05040A'], [0.6, '#0B0714'], [1, 'rgba(20,10,34,.92)']]);
      avEll(ctx, 0, 92, 13.6, 4.6, 0); ctx.fill();
      ctx.strokeStyle = 'rgba(255,235,190,.85)'; ctx.lineWidth = 1.1;
      avEll(ctx, 0, 92, 13.6, 4.6, 0); ctx.stroke();
      [[-30, 88, 2.6], [-19, 96.6, 1.9], [24, 96, 2.2], [33, 89, 1.8], [8, 86.4, 1.5]].forEach(function (p) {
        avSparkle(ctx, p[0], p[1], p[2], '#EAF8FF', .95);
      });
    }
  }
  /* 오라 앞겹 — 은은한 입자 */
  function avAuraFront(ctx, id) {
    if (!id) return;
    if (id === 'aura') {
      for (var i = 0; i < 5; i++) {
        var x = [-18, -7, 4, 14, -25][i], y = [78, 66, 74, 82, 84][i];
        avDot(ctx, x, y, 1.1 + (i % 2) * 0.6, 'rgba(255,220,140,.75)');
      }
    } else if (id === 'rainbow_aurora') {
      avSparkle(ctx, -14, 56, 1.8, '#FFFFFF', .75);
      avSparkle(ctx, 18, 76, 1.5, '#FFFFFF', .65);
    } else if (id === 'blackhole') {
      avSparkle(ctx, -34, 82, 2, '#DCEFFF', .8);
      avSparkle(ctx, 30, 78, 1.6, '#F0E0FF', .8);
    } else if (id === 'ice_crystal') {
      avSparkle(ctx, -24, 90, 1.6, '#FFFFFF', .7);
    }
  }

  /* ── 등 뒤(날개·망토) ───────────────────────────────────────── */
  function avBackDraw(ctx, id) {
    if (!id) return;
    if (id === 'cloak') {
      ctx.fillStyle = avLG(ctx, 0, 48, 0, 94, '#7350C4', '#452F80', '#2A1C52');
      ctx.strokeStyle = '#2E1F5C'; ctx.lineWidth = 1.6;
      ctx.beginPath();
      ctx.moveTo(-14, 50); ctx.lineTo(14, 50);
      ctx.quadraticCurveTo(26, 74, 26, 90);
      ctx.quadraticCurveTo(0, 96, -26, 90);
      ctx.quadraticCurveTo(-26, 74, -14, 50);
      ctx.closePath(); ctx.fill(); ctx.stroke();
      ctx.fillStyle = 'rgba(255,255,255,.14)';
      ctx.beginPath();
      ctx.moveTo(-14, 50); ctx.lineTo(-3, 50); ctx.lineTo(-7, 92); ctx.lineTo(-24, 88);
      ctx.closePath(); ctx.fill();
      ctx.strokeStyle = 'rgba(255,255,255,.12)'; ctx.lineWidth = 1.2;
      ctx.beginPath(); ctx.moveTo(5, 54); ctx.quadraticCurveTo(14, 72, 18, 89); ctx.stroke();
      ctx.fillStyle = '#FFE9A8';
      [[-14, 66], [12, 72], [0, 82], [-20, 80]].forEach(function (p) { avSparkle(ctx, p[0], p[1], 1.6, '#FFE9A8', .9); });
      ctx.fillStyle = '#F2C868'; ctx.strokeStyle = '#8A6520'; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.arc(0, 50, 2.6, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    } else if (id === 'butterfly_wings') {
      avGlowSpot(ctx, 0, 56, 34, '#E59BFF', .26);
      [-1, 1].forEach(function (s) {
        ctx.save();
        ctx.fillStyle = avLG(ctx, 8 * s, 30, 38 * s, 66, 'rgba(255,214,244,.95)', 'rgba(198,160,255,.9)', 'rgba(150,190,255,.82)');
        ctx.strokeStyle = 'rgba(255,255,255,.85)'; ctx.lineWidth = 1.1;
        /* 위 날개 */
        ctx.beginPath();
        ctx.moveTo(s * 7.5, 54);
        ctx.bezierCurveTo(s * 18, 30, s * 40, 24, s * 40.5, 40);
        ctx.bezierCurveTo(s * 40.8, 52, s * 24, 58, s * 9, 60);
        ctx.closePath(); ctx.fill(); ctx.stroke();
        /* 아래 날개 */
        ctx.beginPath();
        ctx.moveTo(s * 8.5, 60);
        ctx.bezierCurveTo(s * 22, 64, s * 33, 72, s * 26, 80);
        ctx.bezierCurveTo(s * 19, 86, s * 10, 74, s * 8.5, 64);
        ctx.closePath(); ctx.fill(); ctx.stroke();
        /* 시맥 */
        ctx.strokeStyle = 'rgba(150,90,190,.55)'; ctx.lineWidth = 0.9;
        ctx.beginPath(); ctx.moveTo(s * 8.6, 55); ctx.quadraticCurveTo(s * 24, 38, s * 38, 38); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(s * 9, 57); ctx.quadraticCurveTo(s * 22, 52, s * 32, 52); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(s * 9, 62); ctx.quadraticCurveTo(s * 18, 68, s * 25, 78); ctx.stroke();
        ctx.fillStyle = 'rgba(255,255,255,.8)';
        avDot(ctx, s * 27, 43, 1.5, 'rgba(255,255,255,.8)');
        avDot(ctx, s * 33, 47, 1.1, 'rgba(255,255,255,.7)');
        avDot(ctx, s * 20, 71, 1.2, 'rgba(255,255,255,.65)');
        ctx.restore();
      });
    } else if (id === 'wings') {
      avGlowSpot(ctx, 0, 54, 40, '#BFEFFF', .34);
      [-1, 1].forEach(function (s) {
        ctx.save();
        ctx.fillStyle = avLG(ctx, s * 8, 30, s * 42, 72, 'rgba(255,255,255,.98)', 'rgba(228,247,255,.95)', 'rgba(160,215,255,.9)');
        ctx.strokeStyle = 'rgba(110,190,240,.95)'; ctx.lineWidth = 1.3;
        ctx.beginPath();
        ctx.moveTo(s * 9, 56);
        ctx.quadraticCurveTo(s * 34, 34, s * 41, 58);
        ctx.quadraticCurveTo(s * 31, 62, s * 31, 70);
        ctx.quadraticCurveTo(s * 23, 66, s * 19, 74);
        ctx.quadraticCurveTo(s * 13, 66, s * 9, 70);
        ctx.closePath(); ctx.fill(); ctx.stroke();
        /* 깃 세 겹 */
        ctx.strokeStyle = 'rgba(150,205,240,.75)'; ctx.lineWidth = 0.9;
        ctx.beginPath(); ctx.moveTo(s * 12, 58); ctx.quadraticCurveTo(s * 26, 48, s * 36, 60); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(s * 11.6, 63); ctx.quadraticCurveTo(s * 22, 56, s * 31, 64); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(s * 11, 67.4); ctx.quadraticCurveTo(s * 17, 62, s * 24, 69); ctx.stroke();
        ctx.fillStyle = 'rgba(255,255,255,.9)';
        avSparkle(ctx, s * 33, 50, 2.2, 'rgba(255,255,255,.9)', .9);
        ctx.restore();
      });
    } else if (id === 'demon_wings') {
      avGlowSpot(ctx, 0, 56, 38, '#FF4D6A', .22);
      [-1, 1].forEach(function (s) {
        ctx.save();
        ctx.fillStyle = avLG(ctx, s * 8, 32, s * 40, 74, 'rgba(96,26,44,.96)', 'rgba(160,40,60,.92)', 'rgba(70,16,30,.95)');
        ctx.strokeStyle = 'rgba(255,110,120,.85)'; ctx.lineWidth = 1.2;
        ctx.beginPath();
        ctx.moveTo(s * 8, 52);
        ctx.quadraticCurveTo(s * 20, 28, s * 38, 32);
        ctx.quadraticCurveTo(s * 28, 44, s * 26, 50);
        ctx.quadraticCurveTo(s * 36, 50, s * 38, 60);
        ctx.quadraticCurveTo(s * 26, 58, s * 22, 62);
        ctx.quadraticCurveTo(s * 30, 68, s * 26, 76);
        ctx.quadraticCurveTo(s * 16, 66, s * 9, 68);
        ctx.closePath(); ctx.fill(); ctx.stroke();
        /* 뼈대 */
        ctx.strokeStyle = 'rgba(255,160,160,.55)'; ctx.lineWidth = 1.3;
        ctx.beginPath(); ctx.moveTo(s * 8, 53); ctx.quadraticCurveTo(s * 24, 36, s * 37, 33); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(s * 8.6, 56); ctx.quadraticCurveTo(s * 24, 50, s * 37, 59); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(s * 9, 60); ctx.quadraticCurveTo(s * 20, 66, s * 25, 75); ctx.stroke();
        ctx.fillStyle = 'rgba(255,200,200,.8)';
        avDot(ctx, s * 37.6, 32.4, 1.4, 'rgba(255,200,200,.85)');
        ctx.restore();
      });
    } else if (id === 'jetpack') {
      avGlowSpot(ctx, 0, 66, 30, '#7FE6FF', .22);
      [-1, 1].forEach(function (s) {
        ctx.save();
        ctx.translate(s * 16.6, 0); ctx.scale(s, 1);
        /* 몸통 */
        ctx.fillStyle = avLG(ctx, -4.7, 46, 5.7, 74, '#C9D7E6', '#6C7F96', '#3B4A5E');
        ctx.strokeStyle = '#243040'; ctx.lineWidth = 1.3;
        avRR(ctx, -4.7, 46, 9.4, 26, 3.6); ctx.fill(); ctx.stroke();
        /* 등쪽 지느러미 */
        ctx.fillStyle = avLG(ctx, 1.7, 52, 10.1, 62, '#8FA6BD', '#3B4A5E');
        ctx.beginPath(); ctx.moveTo(2.7, 52); ctx.lineTo(10.1, 58); ctx.lineTo(2.7, 64); ctx.closePath(); ctx.fill(); ctx.stroke();
        /* 상태등 */
        ctx.fillStyle = '#5AE6F5';
        avRR(ctx, -2.9, 50, 5.6, 2.2, 1); ctx.fill();
        /* 노즐 */
        ctx.fillStyle = '#2A3644';
        avRR(ctx, -3.9, 71, 8, 5, 1.6); ctx.fill(); ctx.stroke();
        /* 불꽃 */
        var fl = avLG(ctx, 0, 76, 0, 96, 'rgba(220,252,255,.98)', 'rgba(110,215,255,.9)', 'rgba(60,120,255,0)');
        ctx.fillStyle = fl;
        ctx.beginPath();
        ctx.moveTo(-3.3, 76); ctx.quadraticCurveTo(0.1, 84, 0.1, 95);
        ctx.quadraticCurveTo(-3.9, 86, -5.7, 77); ctx.closePath(); ctx.fill();
        ctx.fillStyle = 'rgba(255,255,255,.8)';
        ctx.beginPath(); ctx.moveTo(-1.9, 77); ctx.quadraticCurveTo(-0.3, 83, -0.3, 89);
        ctx.quadraticCurveTo(-2.7, 84, -3.3, 78); ctx.closePath(); ctx.fill();
        ctx.restore();
      });
    } else if (id === 'fox_tail') {
      avGlowSpot(ctx, 0, 74, 40, '#FFA24D', .26);
      var tails = [-1.22, -0.78, -0.36, 0.36, 0.78, 1.22];
      tails.slice().reverse().forEach(function (rot, ti) {
        ctx.save();
        ctx.translate(0, 72); ctx.rotate(rot);
        ctx.fillStyle = avLG(ctx, -8, 0, 8, -36, 'rgba(255,140,60,.96)', 'rgba(255,196,110,.94)', 'rgba(150,235,255,.85)');
        ctx.strokeStyle = 'rgba(255,220,170,.85)'; ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.moveTo(-5.8, 0);
        ctx.bezierCurveTo(-11.6, -13, -9.4, -30, 0, -38);
        ctx.bezierCurveTo(9.4, -30, 11.6, -13, 5.8, 0);
        ctx.closePath(); ctx.fill(); ctx.stroke();
        ctx.fillStyle = 'rgba(255,255,255,.34)';
        ctx.beginPath(); ctx.moveTo(-2, -2); ctx.quadraticCurveTo(-4, -20, 0, -34);
        ctx.quadraticCurveTo(-0.4, -18, 2, -2); ctx.closePath(); ctx.fill();
        ctx.fillStyle = 'rgba(160,240,255,.62)';
        avEll(ctx, 0, -34, 2.8, 3.8, 0); ctx.fill();
        ctx.restore();
      });
      /* 꼬리 뿌리 */
      ctx.fillStyle = 'rgba(255,180,110,.9)';
      avEll(ctx, 0, 73, 8, 4.4, 0); ctx.fill();
    }
  }

  /* 망토 앞겹 — 어깨를 덮는 망토깃 · 여밈 단추 */
  function avBackFront(ctx, id) {
    if (id === 'jetpack') {
      /* 어깨끈 · 가슴 버클 — 등 뒤 팩이 몸 앞에서도 보이게 */
      ctx.fillStyle = '#39465C'; ctx.strokeStyle = '#1C2530'; ctx.lineWidth = 1;
      [-1, 1].forEach(function (s) {
        ctx.beginPath();
        ctx.moveTo(s * 6.4, 48.4);
        ctx.lineTo(s * 10.6, 48.4);
        ctx.lineTo(s * 8.2, 66.4);
        ctx.lineTo(s * 4, 66.4);
        ctx.closePath(); ctx.fill(); ctx.stroke();
        ctx.fillStyle = '#5AE6F5';
        avRR(ctx, s * 5.4 - (s > 0 ? 0 : 3.2), 52.4, 3.2, 1.8, 0.8); ctx.fill();
        ctx.fillStyle = '#39465C';
      });
      ctx.fillStyle = avLG(ctx, 0, 58, 0, 64, '#9FB0C4', '#5A6B80');
      avRR(ctx, -4.4, 58, 8.8, 4.4, 1.6); ctx.fill();
      ctx.strokeStyle = '#1C2530'; ctx.lineWidth = 0.9; ctx.stroke();
      avStarPath(ctx, 0, 60.2, 2.1, 5, 0.45); ctx.fillStyle = '#5AE6F5'; ctx.fill();
      return;
    }
    if (id !== 'cloak') return;
    ctx.fillStyle = avLG(ctx, 0, 46, 0, 64, '#7A56C9', '#3E2A73');
    ctx.strokeStyle = '#2E1F5C'; ctx.lineWidth = 1.3;
    ctx.beginPath();
    ctx.moveTo(-17.4, 52.4);
    ctx.quadraticCurveTo(-9.4, 46, 0, 48.2);
    ctx.quadraticCurveTo(9.4, 46, 17.4, 52.4);
    ctx.quadraticCurveTo(8.6, 58.4, 0, 56.6);
    ctx.quadraticCurveTo(-8.6, 58.4, -17.4, 52.4);
    ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.strokeStyle = 'rgba(255,255,255,.16)'; ctx.lineWidth = 1.1;
    ctx.beginPath(); ctx.moveTo(-13, 51.6); ctx.quadraticCurveTo(-5, 50.4, 0, 52.2); ctx.stroke();
    ctx.fillStyle = '#F2C868'; ctx.strokeStyle = '#8A6520'; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.arc(0, 57, 2.7, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    ctx.fillStyle = 'rgba(255,255,255,.7)';
    ctx.beginPath(); ctx.arc(-0.8, 56.2, 0.9, 0, Math.PI * 2); ctx.fill();
  }


  /* ── 의상 ───────────────────────────────────────────────────── */
  function avBodyDraw(ctx, id) {
    if (!id) return;
    if (id === 'jumper') {
      ctx.beginPath();
      ctx.moveTo(-13.6, 50.4);
      ctx.quadraticCurveTo(0, 46.4, 13.6, 50.4);
      ctx.lineTo(16.4, 70.4);
      ctx.quadraticCurveTo(0, 75.6, -16.4, 70.4);
      ctx.closePath();
      ctx.fillStyle = avLG(ctx, -16, 48, 16, 74, '#1C3155', '#0E1B30');
      ctx.fill(); ctx.strokeStyle = '#5AE6F5'; ctx.lineWidth = 1.4; ctx.stroke();
      ctx.fillStyle = '#5AE6F5';
      ctx.font = '900 7.4px system-ui,-apple-system,sans-serif';
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText('GNS', 0, 60.5);
      ctx.strokeStyle = 'rgba(90,230,245,.65)'; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(-10.6, 66.4); ctx.lineTo(10.6, 66.4); ctx.stroke();
      ctx.strokeStyle = 'rgba(200,244,255,.55)';
      ctx.beginPath(); ctx.moveTo(0, 51.5); ctx.lineTo(0, 70); ctx.stroke();
      /* 목깃 */
      ctx.fillStyle = '#14243C'; ctx.strokeStyle = 'rgba(90,230,245,.5)'; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(-7.6, 48.6); ctx.lineTo(0, 53.4); ctx.lineTo(7.6, 48.6);
      ctx.quadraticCurveTo(0, 51.4, -7.6, 48.6); ctx.fill(); ctx.stroke();
    } else if (id === 'hoodie') {
      /* 뒤로 넘긴 후드 */
      ctx.fillStyle = avLG(ctx, 0, 44, 0, 56, '#5C6B84', '#39465C');
      ctx.strokeStyle = '#232D3D'; ctx.lineWidth = 1.3;
      ctx.beginPath(); ctx.moveTo(-14, 50); ctx.quadraticCurveTo(-4, 44, 0, 50);
      ctx.quadraticCurveTo(4, 44, 14, 50); ctx.quadraticCurveTo(0, 56, -14, 50); ctx.closePath();
      ctx.fill(); ctx.stroke();
      /* 몸통 */
      ctx.fillStyle = avLG(ctx, -20, 48, 20, 80, '#7A8CA6', '#556581', '#39465C');
      ctx.strokeStyle = '#232D3D'; ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(-14, 49.4);
      ctx.bezierCurveTo(-20, 52, -20.4, 64, -19.4, 78.4);
      ctx.quadraticCurveTo(0, 82, 19.4, 78.4);
      ctx.bezierCurveTo(20.4, 64, 20, 52, 14, 49.4);
      ctx.quadraticCurveTo(0, 47, -14, 49.4);
      ctx.closePath(); ctx.fill(); ctx.stroke();
      /* 주머니 */
      ctx.fillStyle = 'rgba(0,0,0,.14)';
      avRR(ctx, -11.6, 63.4, 23.2, 10.4, 3); ctx.fill();
      /* 지퍼 */
      ctx.strokeStyle = 'rgba(226,238,255,.65)'; ctx.lineWidth = 1.2;
      ctx.beginPath(); ctx.moveTo(0, 50.6); ctx.lineTo(0, 80); ctx.stroke();
      /* 끈 */
      ctx.strokeStyle = '#E8EEF8'; ctx.lineWidth = 1.2; ctx.lineCap = 'round';
      ctx.beginPath(); ctx.moveTo(-3.2, 51.4); ctx.quadraticCurveTo(-4.4, 58, -3.6, 62); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(3.2, 51.4); ctx.quadraticCurveTo(4.4, 58, 3.6, 62); ctx.stroke();
      ctx.fillStyle = '#C9D7E6';
      avDot(ctx, -3.6, 62.6, 1.1, '#C9D7E6'); avDot(ctx, 3.6, 62.6, 1.1, '#C9D7E6');
      /* 소매 시보리 */
      ctx.fillStyle = '#39465C';
      avRR(ctx, -20.6, 66.6, 5.4, 4.4, 1.4); ctx.fill();
      avRR(ctx, 15.2, 66.6, 5.4, 4.4, 1.4); ctx.fill();
    } else if (id === 'detective_coat') {
      ctx.fillStyle = avLG(ctx, -18, 48, 18, 86, '#C9A272', '#A9834F', '#7E5F36');
      ctx.strokeStyle = '#4E3A1E'; ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(-14.4, 49);
      ctx.bezierCurveTo(-19, 54, -19.6, 68, -20.4, 84);
      ctx.quadraticCurveTo(-8, 88, -3.4, 84);
      ctx.lineTo(-3.4, 72); ctx.lineTo(3.4, 72); ctx.lineTo(3.4, 84);
      ctx.quadraticCurveTo(8, 88, 20.4, 84);
      ctx.bezierCurveTo(19.6, 68, 19, 54, 14.4, 49);
      ctx.quadraticCurveTo(0, 46.4, -14.4, 49);
      ctx.closePath(); ctx.fill(); ctx.stroke();
      /* 깃 */
      ctx.fillStyle = '#D8B587'; ctx.strokeStyle = '#4E3A1E'; ctx.lineWidth = 1.1;
      ctx.beginPath(); ctx.moveTo(-8.4, 48.6); ctx.lineTo(-1.6, 58.4); ctx.lineTo(-9.6, 54.4); ctx.closePath(); ctx.fill(); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(8.4, 48.6); ctx.lineTo(1.6, 58.4); ctx.lineTo(9.6, 54.4); ctx.closePath(); ctx.fill(); ctx.stroke();
      /* 벨트 */
      ctx.fillStyle = '#5E4526';
      avRR(ctx, -17.4, 66.4, 34.8, 5.2, 2); ctx.fill();
      ctx.fillStyle = '#E8C87A'; ctx.strokeStyle = '#8A6520'; ctx.lineWidth = 0.9;
      avRR(ctx, -3.6, 65.8, 7.2, 6.4, 1.6); ctx.fill(); ctx.stroke();
      /* 단추 두 줄 */
      ctx.fillStyle = '#3E2C16';
      [-1, 1].forEach(function (s) {
        [56.4, 62.4].forEach(function (y) { avDot(ctx, s * 5.2, y, 1.05, '#3E2C16'); });
      });
      /* 어깨 견장 */
      ctx.strokeStyle = 'rgba(255,255,255,.22)'; ctx.lineWidth = 1.2;
      ctx.beginPath(); ctx.moveTo(-13.4, 51.4); ctx.lineTo(-9, 54); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(13.4, 51.4); ctx.lineTo(9, 54); ctx.stroke();
    } else if (id === 'archmage_robe') {
      /* 높은 깃 */
      ctx.fillStyle = avLG(ctx, 0, 36, 0, 52, '#3B2A78', '#1E1548');
      ctx.strokeStyle = '#0E0A24'; ctx.lineWidth = 1.3;
      ctx.beginPath();
      ctx.moveTo(-13, 50);
      ctx.quadraticCurveTo(-14.4, 38, -6.6, 40.4);
      ctx.quadraticCurveTo(0, 44, 6.6, 40.4);
      ctx.quadraticCurveTo(14.4, 38, 13, 50);
      ctx.closePath(); ctx.fill(); ctx.stroke();
      /* 로브 */
      ctx.fillStyle = avLG(ctx, -22, 48, 22, 92, '#4B39A0', '#2A1F66', '#14103A');
      ctx.strokeStyle = '#100C2E'; ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(-13.4, 48.6);
      ctx.bezierCurveTo(-20, 54, -22.6, 74, -22.6, 88);
      ctx.quadraticCurveTo(-16, 92, -10.4, 88);
      ctx.quadraticCurveTo(-4, 92, 0, 88);
      ctx.quadraticCurveTo(4, 92, 10.4, 88);
      ctx.quadraticCurveTo(16, 92, 22.6, 88);
      ctx.bezierCurveTo(22.6, 74, 20, 54, 13.4, 48.6);
      ctx.quadraticCurveTo(0, 45.6, -13.4, 48.6);
      ctx.closePath(); ctx.fill(); ctx.stroke();
      /* 금장 단추선 · 허리끈 */
      ctx.strokeStyle = 'rgba(242,200,104,.85)'; ctx.lineWidth = 1.4;
      ctx.beginPath(); ctx.moveTo(0, 50.4); ctx.lineTo(0, 88); ctx.stroke();
      ctx.fillStyle = '#C9A24A';
      avRR(ctx, -16.4, 66, 32.8, 4.4, 1.8); ctx.fill();
      /* 룬 */
      ctx.fillStyle = 'rgba(150,240,255,.8)';
      [[-7, 58], [7, 62], [-5, 73], [6, 78]].forEach(function (p) {
        avSparkle(ctx, p[0], p[1], 1.5, 'rgba(150,240,255,.85)', .9);
      });
      ctx.strokeStyle = 'rgba(255,255,255,.12)'; ctx.lineWidth = 1.1;
      ctx.beginPath(); ctx.moveTo(-9, 52); ctx.quadraticCurveTo(-14, 70, -16, 86); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(9, 52); ctx.quadraticCurveTo(14, 70, 16, 86); ctx.stroke();
    } else if (id === 'paladin_armor') {
      /* 견갑 */
      [-1, 1].forEach(function (s) {
        ctx.fillStyle = avLG(ctx, s * 10, 44, s * 22, 60, '#F2F7FF', '#A9BCD4', '#6C7F96');
        ctx.strokeStyle = '#3E4C60'; ctx.lineWidth = 1.3;
        ctx.beginPath();
        ctx.moveTo(s * 11, 48);
        ctx.quadraticCurveTo(s * 21, 46.4, s * 21.6, 54.4);
        ctx.quadraticCurveTo(s * 20, 60.4, s * 12.4, 60);
        ctx.closePath(); ctx.fill(); ctx.stroke();
        ctx.strokeStyle = 'rgba(242,200,104,.9)'; ctx.lineWidth = 1.2;
        ctx.beginPath(); ctx.moveTo(s * 12.4, 50.4); ctx.quadraticCurveTo(s * 19, 50, s * 20.6, 55.4); ctx.stroke();
      });
      /* 흉갑 */
      ctx.fillStyle = avLG(ctx, -14, 48, 14, 76, '#F5F9FF', '#B9C9DD', '#7387A0');
      ctx.strokeStyle = '#3E4C60'; ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(-13.4, 48.8);
      ctx.quadraticCurveTo(0, 46.4, 13.4, 48.8);
      ctx.lineTo(15.4, 62);
      ctx.quadraticCurveTo(8, 70.4, 0, 73.4);
      ctx.quadraticCurveTo(-8, 70.4, -15.4, 62);
      ctx.closePath(); ctx.fill(); ctx.stroke();
      /* 금장 테두리 */
      ctx.strokeStyle = '#E2B75A'; ctx.lineWidth = 1.6;
      ctx.beginPath(); ctx.moveTo(-12, 52); ctx.quadraticCurveTo(0, 56.2, 12, 52); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(0, 47.4); ctx.lineTo(0, 72); ctx.stroke();
      /* 문장 */
      ctx.fillStyle = '#F2C868'; ctx.strokeStyle = '#8A6520'; ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(0, 53.4); ctx.quadraticCurveTo(5.4, 54.4, 5.6, 58.4);
      ctx.quadraticCurveTo(4.4, 63.4, 0, 65.6);
      ctx.quadraticCurveTo(-4.4, 63.4, -5.6, 58.4);
      ctx.quadraticCurveTo(-5.4, 54.4, 0, 53.4);
      ctx.closePath(); ctx.fill(); ctx.stroke();
      avStarPath(ctx, 0, 58.6, 3.2, 5, 0.44); ctx.fillStyle = '#FFF3C4'; ctx.fill();
      /* 벨트 판 */
      ctx.fillStyle = avLG(ctx, 0, 67, 0, 73, '#E8D08A', '#B08C34');
      avRR(ctx, -7.6, 67.6, 15.2, 5.4, 1.8); ctx.fill();
      ctx.strokeStyle = '#6E5320'; ctx.lineWidth = 0.9; ctx.stroke();
      ctx.fillStyle = 'rgba(255,255,255,.55)';
      avRR(ctx, -10.4, 50.4, 3.2, 12, 1.4); ctx.fill();
    } else if (id === 'astronaut_suit') {
      ctx.fillStyle = avLG(ctx, -18, 48, 18, 80, '#FFFFFF', '#E4ECF6', '#B9C7D8');
      ctx.strokeStyle = '#5A6B80'; ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(-13.6, 49);
      ctx.bezierCurveTo(-18.4, 54, -18.4, 68, -17.4, 78.6);
      ctx.quadraticCurveTo(0, 82, 17.4, 78.6);
      ctx.bezierCurveTo(18.4, 68, 18.4, 54, 13.6, 49);
      ctx.quadraticCurveTo(0, 46.6, -13.6, 49);
      ctx.closePath(); ctx.fill(); ctx.stroke();
      /* 목 링 */
      ctx.fillStyle = avLG(ctx, 0, 46, 0, 52, '#DCE6F2', '#93A4B8');
      avEll(ctx, 0, 49.6, 8.4, 3.4, 0); ctx.fill();
      ctx.strokeStyle = '#5A6B80'; ctx.lineWidth = 1; ctx.stroke();
      /* 가슴 계기판 */
      ctx.fillStyle = '#2B3A4C';
      avRR(ctx, -7.4, 55, 14.8, 10.6, 2.2); ctx.fill();
      ctx.fillStyle = '#3E5063';
      avRR(ctx, -6, 56.4, 12, 3.4, 1.2); ctx.fill();
      [['#5AE6F5', -4.6], ['#FFC94D', -1.2], ['#FF6B8A', 2.2], ['#9BFFD9', 5.2]].forEach(function (b) {
        ctx.fillStyle = b[0]; avDot(ctx, b[1] + 0.6, 62.6, 1.15, b[0]);
      });
      /* 어깨 패치 · 관 */
      ctx.fillStyle = '#C94A4A';
      avRR(ctx, -14.4, 52.4, 5.4, 3.6, 0.9); ctx.fill();
      ctx.strokeStyle = '#93A4B8'; ctx.lineWidth = 1.6;
      ctx.beginPath(); ctx.moveTo(8.4, 54); ctx.quadraticCurveTo(13, 56, 14, 62); ctx.stroke();
      /* 허리 띠 */
      ctx.fillStyle = '#9FB0C4';
      avRR(ctx, -17, 70.4, 34, 4.2, 1.6); ctx.fill();
      ctx.strokeStyle = 'rgba(255,255,255,.5)'; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(-10, 51); ctx.quadraticCurveTo(-13, 62, -12.6, 74); ctx.stroke();
    }
  }

  /* ── 눈·안경 ────────────────────────────────────────────────── */
  function avEyeDraw(ctx, id) {
    if (!id) return;
    if (id === 'round_glasses') {
      ctx.strokeStyle = '#C9A25A'; ctx.lineWidth = 1.7;
      avEll(ctx, -7.6, 27.4, 6.6, 6.6, 0); ctx.stroke();
      avEll(ctx, 7.6, 27.4, 6.6, 6.6, 0); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(-1, 27.2); ctx.quadraticCurveTo(0, 26.2, 1, 27.2); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(-14.2, 26.6); ctx.lineTo(-19, 25); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(14.2, 26.6); ctx.lineTo(19, 25); ctx.stroke();
      ctx.fillStyle = 'rgba(180,225,255,.18)';
      avEll(ctx, -7.6, 27.4, 6.6, 6.6, 0); ctx.fill();
      avEll(ctx, 7.6, 27.4, 6.6, 6.6, 0); ctx.fill();
      ctx.strokeStyle = 'rgba(255,255,255,.65)'; ctx.lineWidth = 1.1;
      ctx.beginPath(); ctx.arc(-9.4, 25.2, 2.4, 1.1 * Math.PI, 1.7 * Math.PI); ctx.stroke();
      ctx.beginPath(); ctx.arc(5.8, 25.2, 2.4, 1.1 * Math.PI, 1.7 * Math.PI); ctx.stroke();
    } else if (id === 'star_shades') {
      [-1, 1].forEach(function (s) {
        ctx.fillStyle = avLG(ctx, s * 2, 20, s * 14, 36, 'rgba(58,74,110,.96)', 'rgba(20,26,40,.97)');
        ctx.strokeStyle = '#E2B75A'; ctx.lineWidth = 1.5;
        avStarPath(ctx, s * 8, 27.4, 8.6, 5, 0.5, -Math.PI / 2); ctx.fill(); ctx.stroke();
        ctx.fillStyle = 'rgba(255,255,255,.62)';
        avStarPath(ctx, s * 6, 24.6, 2.4, 4, 0.34); ctx.fill();
      });
      ctx.strokeStyle = '#E2B75A'; ctx.lineWidth = 1.6;
      ctx.beginPath(); ctx.moveTo(-2.4, 26); ctx.quadraticCurveTo(0, 24.6, 2.4, 26); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(-16, 24.6); ctx.lineTo(-19.6, 23.4); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(16, 24.6); ctx.lineTo(19.6, 23.4); ctx.stroke();
    } else if (id === 'goggles') {
      ctx.strokeStyle = '#0E2230'; ctx.lineWidth = 3.6; ctx.lineCap = 'round';
      ctx.beginPath(); ctx.moveTo(-20, 26.5); ctx.lineTo(20, 26.5); ctx.stroke();
      ctx.fillStyle = avLG(ctx, -18, 20, 18, 32, 'rgba(90,230,245,.55)', 'rgba(40,120,190,.55)');
      ctx.strokeStyle = '#5AE6F5'; ctx.lineWidth = 1.4;
      avRR(ctx, -17.5, 21, 14.4, 9.4, 3.6); ctx.fill(); ctx.stroke();
      avRR(ctx, 3.1, 21, 14.4, 9.4, 3.6); ctx.fill(); ctx.stroke();
      ctx.strokeStyle = 'rgba(255,255,255,.35)'; ctx.lineWidth = 0.8;
      for (var i = 0; i < 3; i++) {
        ctx.beginPath(); ctx.moveTo(-16.4, 23.4 + i * 2.4); ctx.lineTo(-4.4, 23.4 + i * 2.4); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(4.2, 23.4 + i * 2.4); ctx.lineTo(16.2, 23.4 + i * 2.4); ctx.stroke();
      }
      ctx.fillStyle = 'rgba(255,255,255,.6)';
      avRR(ctx, -15.6, 22.4, 4.6, 1.9, 0.9); ctx.fill();
      avRR(ctx, 5, 22.4, 4.6, 1.9, 0.9); ctx.fill();
    } else if (id === 'thief_mask') {
      ctx.fillStyle = avLG(ctx, 0, 18, 0, 34, 'rgba(252,249,240,.97)', 'rgba(226,216,198,.97)');
      ctx.strokeStyle = '#8E8272'; ctx.lineWidth = 1.2;
      ctx.beginPath();
      ctx.moveTo(-24, 21.2);
      ctx.quadraticCurveTo(-6, 17.8, 0, 22.4);
      ctx.quadraticCurveTo(6, 17.8, 24, 21.2);
      ctx.quadraticCurveTo(20, 30.6, 11.6, 31.6);
      ctx.quadraticCurveTo(4.4, 32.4, 0, 28.4);
      ctx.quadraticCurveTo(-4.4, 32.4, -11.6, 31.6);
      ctx.quadraticCurveTo(-20, 30.6, -24, 21.2);
      ctx.closePath(); ctx.fill(); ctx.stroke();
      /* 눈구멍 */
      [-7.6, 7.6].forEach(function (x) {
        ctx.fillStyle = '#2C2431';
        avEll(ctx, x, 27.2, 3.4, 4.1, 0); ctx.fill();
        ctx.fillStyle = 'rgba(255,255,255,.9)';
        ctx.beginPath(); ctx.arc(x - 1.1, 25.8, 1.15, 0, Math.PI * 2); ctx.fill();
      });
      /* 가장자리 장식 */
      ctx.strokeStyle = 'rgba(180,160,130,.75)'; ctx.lineWidth = 0.9;
      ctx.beginPath(); ctx.moveTo(-21.4, 22.6); ctx.quadraticCurveTo(-8, 20.4, 0, 24); ctx.stroke();
      avSparkle(ctx, 20.6, 23, 1.5, '#FFF3C4', .9);
    } else if (id === 'red_awaken') {
      avGlowSpot(ctx, -7.6, 27.4, 7.6, '#FF3B4A', .34);
      avGlowSpot(ctx, 7.6, 27.4, 7.6, '#FF3B4A', .34);
      [-1, 1].forEach(function (s) {
        ctx.strokeStyle = 'rgba(255,90,90,.38)'; ctx.lineWidth = 0.9;
        for (var i = 0; i < 3; i++) {
          var ang = -0.5 + i * 0.5;
          ctx.beginPath();
          ctx.moveTo(s * (10.4 + i * 1.2), 27.4 + Math.sin(ang) * 2.6);
          ctx.lineTo(s * (14.6 + i * 1.6), 27.4 + Math.sin(ang) * 6.4);
          ctx.stroke();
        }
      });
      [-7.6, 7.6].forEach(function (x) {
        ctx.fillStyle = '#1A0A0E';
        avEll(ctx, x, 27.4, 3.9, 4.6, 0); ctx.fill();
        ctx.fillStyle = avRG(ctx, x, 27.4, 4, [[0, '#FFD9A0'], [0.4, '#FF4A4A'], [1, '#8E0E1E']]);
        avEll(ctx, x, 27.6, 3.0, 3.6, 0); ctx.fill();
        ctx.fillStyle = '#12040A';
        avEll(ctx, x, 27.6, 0.9, 3.2, 0); ctx.fill();
        ctx.fillStyle = 'rgba(255,230,210,.9)';
        ctx.beginPath(); ctx.arc(x - 1.1, 26.2, 0.9, 0, Math.PI * 2); ctx.fill();
      });
      avSparkle(ctx, -16, 20, 2, 'rgba(255,120,120,.9)', .8);
      avSparkle(ctx, 16.4, 21, 1.6, 'rgba(255,120,120,.85)', .75);
    } else if (id === 'galaxy_band') {
      ctx.save();
      ctx.beginPath();
      ctx.moveTo(-20.4, 22);
      ctx.quadraticCurveTo(0, 19.6, 20.4, 22);
      ctx.quadraticCurveTo(20, 32.4, 12, 33.4);
      ctx.quadraticCurveTo(4, 34, 0, 31.4);
      ctx.quadraticCurveTo(-4, 34, -12, 33.4);
      ctx.quadraticCurveTo(-20, 32.4, -20.4, 22);
      ctx.closePath();
      ctx.fillStyle = avLG(ctx, -20, 20, 20, 34, 'rgba(58,36,110,.78)', 'rgba(28,58,120,.72)', 'rgba(88,32,110,.78)');
      ctx.fill();
      ctx.clip();
      avGlowSpot(ctx, -6, 26, 16, '#B98CFF', .34);
      avGlowSpot(ctx, 8, 28, 14, '#5AE6F5', .26);
      [[-14, 24.6], [-4, 28.4], [3, 23.6], [12, 26.4], [16, 30], [-9, 31]].forEach(function (p) {
        avDot(ctx, p[0], p[1], 0.8, 'rgba(255,255,255,.9)');
      });
      avSparkle(ctx, 6, 25, 2.2, '#FFFFFF', .9);
      avSparkle(ctx, -11, 30, 1.5, '#E7D7FF', .85);
      ctx.restore();
      ctx.strokeStyle = 'rgba(185,140,255,.85)'; ctx.lineWidth = 1.1;
      ctx.beginPath();
      ctx.moveTo(-20.4, 22); ctx.quadraticCurveTo(0, 19.6, 20.4, 22); ctx.stroke();
      ctx.beginPath();
      ctx.moveTo(-20, 32); ctx.quadraticCurveTo(0, 34.6, 20, 32); ctx.stroke();
    }
  }

  /* ── 모자·머리 장식 ─────────────────────────────────────────── */
  function avHeadDraw(ctx, id, o) {
    if (!id) return;
    if (id === 'visor') {
      avGlowSpot(ctx, 14.5, 8.5, 10, '#FFE9A8', .5);
      ctx.fillStyle = avLG(ctx, 8, 0, 21, 18, '#FFF6CC', '#FFD45E', '#D79A22');
      ctx.strokeStyle = '#8A6520'; ctx.lineWidth = 1.1;
      avStarPath(ctx, 14.5, 8.2, 6.6, 5, 0.44); ctx.fill(); ctx.stroke();
      ctx.fillStyle = 'rgba(255,255,255,.92)';
      ctx.beginPath(); ctx.arc(12.4, 6.2, 1.2, 0, Math.PI * 2); ctx.fill();
      avSparkle(ctx, 21.8, 2.4, 2.3, '#FFF6C8', .95);
      avSparkle(ctx, 7, 13.4, 1.5, '#FFE9A8', .85);
    } else if (id === 'cat_ears') {
      [-1, 1].forEach(function (s) {
        ctx.save();
        ctx.beginPath();
        ctx.moveTo(s * 5.4, 10);
        ctx.quadraticCurveTo(s * 9.6, -1.4, s * 15.8, -8.4);
        ctx.quadraticCurveTo(s * 19.6, 2.6, s * 18.6, 13);
        ctx.closePath();
        ctx.fillStyle = avLG(ctx, s * 16, -8, s * 8, 13, o.hairL, o.hair, o.hairD);
        ctx.fill();
        ctx.strokeStyle = AV_OL; ctx.lineWidth = 1.4; ctx.stroke();
        ctx.beginPath();
        ctx.moveTo(s * 8.4, 9.6);
        ctx.quadraticCurveTo(s * 11.6, 1.6, s * 15.2, -4.4);
        ctx.quadraticCurveTo(s * 17.4, 3.2, s * 16.8, 10.8);
        ctx.closePath();
        ctx.fillStyle = avLG(ctx, s * 15, -4, s * 11, 10, '#FFD0E0', '#F087AE');
        ctx.fill();
        ctx.restore();
      });
    } else if (id === 'hood') {
      ctx.fillStyle = avLG(ctx, 0, -6, 0, 32, '#16233A', '#0B1320');
      ctx.strokeStyle = '#5AE6F5'; ctx.lineWidth = 1.9;
      ctx.beginPath();
      ctx.moveTo(-22.5, 30.5);
      ctx.quadraticCurveTo(-25, -2, 0, -4.5);
      ctx.quadraticCurveTo(25, -2, 22.5, 30.5);
      ctx.quadraticCurveTo(12, 16.5, 0, 16.5);
      ctx.quadraticCurveTo(-12, 16.5, -22.5, 30.5);
      ctx.closePath(); ctx.fill(); ctx.stroke();
      ctx.strokeStyle = 'rgba(90,230,245,.55)'; ctx.lineWidth = 1.1;
      ctx.beginPath(); ctx.moveTo(-15, 22.5); ctx.quadraticCurveTo(0, 12.5, 15, 22.5); ctx.stroke();
      ctx.strokeStyle = 'rgba(90,230,245,.28)'; ctx.lineWidth = 2.4;
      ctx.beginPath(); ctx.moveTo(-19.4, 26); ctx.quadraticCurveTo(-22, 0, 0, -2.4); ctx.stroke();
      avSparkle(ctx, -18.4, 6.4, 1.4, '#A9F6FF', .85);
    } else if (id === 'bunny_ears') {
      [-1, 1].forEach(function (s) {
        ctx.save();
        ctx.translate(s * 8.2, 8.4); ctx.rotate(s * 0.18);
        ctx.beginPath();
        ctx.moveTo(-4.4, 0);
        ctx.bezierCurveTo(-6.6, -8, -4.6, -17.6, 0, -18.6);
        ctx.bezierCurveTo(4.6, -17.6, 6.6, -8, 4.4, 0);
        ctx.closePath();
        ctx.fillStyle = avLG(ctx, -5, -18, 5, 2, o.hairL, o.hair, o.hairD);
        ctx.fill();
        ctx.strokeStyle = AV_OL; ctx.lineWidth = 1.3; ctx.stroke();
        ctx.beginPath();
        ctx.moveTo(-2.1, -1);
        ctx.bezierCurveTo(-3.6, -7.4, -2.4, -14.6, 0, -16);
        ctx.bezierCurveTo(2.4, -14.6, 3.6, -7.4, 2.1, -1);
        ctx.closePath();
        ctx.fillStyle = avLG(ctx, 0, -16, 0, 0, '#FFD9E4', '#F092AF');
        ctx.fill();
        ctx.restore();
      });
    } else if (id === 'wizard_hat') {
      avGlowSpot(ctx, 0, 4, 22, '#B98CFF', .22);
      ctx.beginPath();
      ctx.moveTo(-17.6, 10.4);
      ctx.quadraticCurveTo(-14, -1.4, -9.8, -9.8);
      ctx.quadraticCurveTo(-6.6, -13.6, -2.8, -9.4);
      ctx.quadraticCurveTo(5.6, 1.6, 17.6, 10.4);
      ctx.quadraticCurveTo(0, 15.6, -17.6, 10.4);
      ctx.closePath();
      ctx.fillStyle = avLG(ctx, -14, -10, 14, 14, '#7B62D8', '#4B3494', '#2C1D60');
      ctx.fill();
      ctx.strokeStyle = '#241750'; ctx.lineWidth = 1.4; ctx.stroke();
      ctx.fillStyle = avLG(ctx, 0, 8, 0, 15, '#5C45A8', '#2C1D60');
      ctx.beginPath(); ctx.ellipse(0, 11.4, 22.4, 4.6, 0, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = '#241750'; ctx.lineWidth = 1.2; ctx.stroke();
      /* 띠 · 별 · 달 */
      ctx.strokeStyle = '#E2B75A'; ctx.lineWidth = 1.6;
      ctx.beginPath(); ctx.moveTo(-12.4, 6.4); ctx.quadraticCurveTo(0, 10.4, 12.4, 6.4); ctx.stroke();
      avStarPath(ctx, 2.2, -3.2, 2.4, 5, 0.44); ctx.fillStyle = '#FFE9A8'; ctx.fill();
      ctx.fillStyle = '#FFE9A8';
      ctx.beginPath(); ctx.arc(-5.6, 2.2, 2.2, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = '#4B3494';
      ctx.beginPath(); ctx.arc(-4.4, 1.2, 1.9, 0, Math.PI * 2); ctx.fill();
      avSparkle(ctx, 9.4, 2.4, 1.4, '#FFF6C8', .9);
    } else if (id === 'crown') {
      avGlowSpot(ctx, 0, 4, 18, '#FFD45E', .32);
      ctx.fillStyle = avLG(ctx, 0, -4, 0, 12, '#FFF4C0', '#F2C868', '#C98F1E');
      ctx.strokeStyle = '#8A5E14'; ctx.lineWidth = 1.2;
      ctx.beginPath();
      ctx.moveTo(-13, 8.5);
      ctx.lineTo(-13, -0.6);
      ctx.lineTo(-7, 4.4);
      ctx.lineTo(-3.4, -3.4);
      ctx.lineTo(0, 4.2);
      ctx.lineTo(3.4, -3.4);
      ctx.lineTo(7, 4.4);
      ctx.lineTo(13, -0.6);
      ctx.lineTo(13, 8.5);
      ctx.quadraticCurveTo(0, 12.6, -13, 8.5);
      ctx.closePath(); ctx.fill(); ctx.stroke();
      ctx.fillStyle = '#FF5C8A';
      ctx.beginPath(); ctx.arc(0, 6.2, 1.9, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = '#5AE6F5';
      avDot(ctx, -9, 5.4, 1.2, '#5AE6F5'); avDot(ctx, 9, 5.4, 1.2, '#5AE6F5');
      ctx.fillStyle = 'rgba(255,255,255,.8)';
      avDot(ctx, -8.4, 1.6, 1.1, 'rgba(255,255,255,.8)'); avDot(ctx, 8.4, 1.6, 1.1, 'rgba(255,255,255,.8)');
      ctx.strokeStyle = 'rgba(255,255,255,.55)'; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(-11, 7.4); ctx.quadraticCurveTo(0, 10.6, 11, 7.4); ctx.stroke();
    } else if (id === 'dragon_horns') {
      avGlowSpot(ctx, 0, 4, 20, '#FF7A3D', .22);
      [-1, 1].forEach(function (s) {
        ctx.save();
        ctx.beginPath();
        ctx.moveTo(s * 6.4, 9.8);
        ctx.bezierCurveTo(s * 11.4, 1.4, s * 16.4, -5.4, s * 22.8, -9.4);
        ctx.bezierCurveTo(s * 21.4, -4.4, s * 19.6, 1.6, s * 16.6, 5.6);
        ctx.bezierCurveTo(s * 15.4, 7.4, s * 14.2, 9, s * 13.6, 10.8);
        ctx.closePath();
        ctx.fillStyle = avLG(ctx, s * 8, 10, s * 22, -9, '#7A3A2C', '#3A1816', '#A8472C');
        ctx.fill();
        ctx.strokeStyle = '#FFB25E'; ctx.lineWidth = 1; ctx.stroke();
        /* 마디 테 */
        ctx.strokeStyle = 'rgba(255,178,94,.5)'; ctx.lineWidth = 0.9;
        for (var i = 0; i < 3; i++) {
          var t = 0.26 + i * 0.22;
          ctx.beginPath();
          ctx.moveTo(s * (7.6 + t * 9.4), 8.6 - t * 12.6);
          ctx.lineTo(s * (12.8 + t * 5.6), 9.6 - t * 12.2);
          ctx.stroke();
        }
        /* 밑동 테 */
        ctx.fillStyle = '#2A1210';
        avRR(ctx, Math.min(s * 6.4, s * 14), 8.4, 7.8, 2.4, 1.1); ctx.fill();
        /* 끝 잿불 */
        avGlowSpot(ctx, s * 22.8, -9.4, 4.6, '#FF7A3D', .6);
        ctx.restore();
      });
    } else if (id === 'halo') {
      ctx.save();
      ctx.translate(0, -3.4);
      avGlowSpot(ctx, 0, 0, 20, '#FFE9A8', .5);
      /* 빛살 */
      ctx.strokeStyle = 'rgba(255,240,180,.5)'; ctx.lineWidth = 1.1;
      for (var i = 0; i < 12; i++) {
        var a = i * Math.PI / 6;
        ctx.beginPath();
        ctx.moveTo(Math.cos(a) * 15.2, Math.sin(a) * 6.4);
        ctx.lineTo(Math.cos(a) * 21, Math.sin(a) * 9.4);
        ctx.stroke();
      }
      ctx.strokeStyle = avLG(ctx, -15, 0, 15, 0, '#FFF6C8', '#F2C868', '#FFF6C8');
      ctx.lineWidth = 3.2;
      ctx.shadowColor = 'rgba(255,230,150,.9)'; ctx.shadowBlur = 10;
      ctx.beginPath(); ctx.ellipse(0, 0, 14.8, 5.2, 0, 0, Math.PI * 2); ctx.stroke();
      ctx.shadowBlur = 0;
      ctx.strokeStyle = 'rgba(255,255,255,.85)'; ctx.lineWidth = 1.1;
      ctx.beginPath(); ctx.ellipse(0, -0.6, 13.6, 4.4, 0, 0, Math.PI * 2); ctx.stroke();
      ctx.restore();
      avSparkle(ctx, -18, -2, 2.2, '#FFFCE0', .95);
      avSparkle(ctx, 18.4, 1.4, 1.8, '#FFFCE0', .9);
      avSparkle(ctx, 4, -12, 1.6, '#FFFFFF', .85);
    }
  }

  /* ── 손 소품 ───────────────────────────────────────────────── */
  function avHandDraw(ctx, id) {
    if (!id) return;
    if (id === 'pencil_sword') {
      ctx.save();
      avGlowSpot(ctx, 22, 58, 22, '#FFF3B8', .22);
      ctx.translate(19.4, 75); ctx.rotate(-0.12);
      /* 몸통 */
      ctx.fillStyle = avLG(ctx, -3.4, 0, 3.4, 0, '#FFE9A8', '#F2C14E', '#D99A22');
      ctx.strokeStyle = '#8A5E14'; ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(-3.4, -34); ctx.lineTo(3.4, -34); ctx.lineTo(3.4, -4); ctx.lineTo(-3.4, -4); ctx.closePath();
      ctx.fill(); ctx.stroke();
      /* 깎인 나무 · 심 */
      ctx.fillStyle = '#F0D8B0';
      ctx.beginPath(); ctx.moveTo(-3.4, -34); ctx.lineTo(0, -44); ctx.lineTo(3.4, -34); ctx.closePath(); ctx.fill();
      ctx.strokeStyle = '#C9A277'; ctx.lineWidth = 0.8; ctx.stroke();
      ctx.fillStyle = '#2B2B33';
      ctx.beginPath(); ctx.moveTo(-1.5, -41.4); ctx.lineTo(0, -45.6); ctx.lineTo(1.5, -41.4); ctx.closePath(); ctx.fill();
      /* 홈 · 금장 테 */
      ctx.strokeStyle = 'rgba(255,255,255,.7)'; ctx.lineWidth = 0.9;
      ctx.beginPath(); ctx.moveTo(-1.1, -33); ctx.lineTo(-1.1, -6); ctx.stroke();
      ctx.fillStyle = '#C9A24A';
      avRR(ctx, -3.8, -8.4, 7.6, 3, 1); ctx.fill();
      /* 빛나는 궤적 */
      ctx.strokeStyle = 'rgba(255,255,220,.75)'; ctx.lineWidth = 1.2;
      ctx.beginPath(); ctx.moveTo(4.4, -32); ctx.quadraticCurveTo(8.4, -20, 5.4, -6); ctx.stroke();
      ctx.restore();
      avSparkle(ctx, 27, 38, 2.2, '#FFFCE0', .9);
    } else if (id === 'math_wand') {
      avGlowSpot(ctx, 25.4, 44, 14, '#B9FBFF', .4);
      ctx.strokeStyle = avLG(ctx, 0, 74, 0, 48, '#6E5C8E', '#3A2E58'); ctx.lineWidth = 2.2; ctx.lineCap = 'round';
      ctx.beginPath(); ctx.moveTo(19, 77); ctx.lineTo(24.4, 49); ctx.stroke();
      ctx.strokeStyle = '#E8C87A'; ctx.lineWidth = 1.1;
      ctx.beginPath(); ctx.moveTo(20, 70); ctx.lineTo(22.6, 57); ctx.stroke();
      /* 별 머리 */
      avStarPath(ctx, 25.2, 44, 6.4, 5, 0.44);
      ctx.fillStyle = avLG(ctx, 19, 38, 31, 50, '#FFFCE0', '#FFE07A', '#E0A32C'); ctx.fill();
      ctx.strokeStyle = '#8A6520'; ctx.lineWidth = 1; ctx.stroke();
      ctx.fillStyle = '#4B3A6B'; ctx.font = '900 5.4px system-ui,-apple-system,sans-serif';
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText('π', 25.2, 44.6);
      avSparkle(ctx, 32, 37, 1.8, '#FFFFFF', .9);
      avSparkle(ctx, 18, 46, 1.4, '#B9FBFF', .85);
    } else if (id === 'golden_calc') {
      avGlowSpot(ctx, 30, 70, 16, '#FFD45E', .3);
      ctx.save(); ctx.translate(29.6, 70); ctx.rotate(-0.14);
      ctx.fillStyle = avLG(ctx, -7, -10, 7, 10, '#FFF3C0', '#E8C06A', '#B0801E');
      ctx.strokeStyle = '#7E5A14'; ctx.lineWidth = 1.2;
      avRR(ctx, -7.2, -9.4, 14.4, 18.8, 2.6); ctx.fill(); ctx.stroke();
      ctx.fillStyle = '#1F2A38';
      avRR(ctx, -5.6, -7.8, 11.2, 4.2, 1.2); ctx.fill();
      ctx.fillStyle = '#5AE6F5';
      ctx.font = '900 3.4px system-ui,-apple-system,sans-serif';
      ctx.textAlign = 'right'; ctx.textBaseline = 'middle';
      ctx.fillText('3.14', 5.0, -5.6);
      for (var r = 0; r < 3; r++) for (var c = 0; c < 3; c++) {
        ctx.fillStyle = (r === 0 && c === 2) ? '#FF8A6A' : '#2E3E50';
        avRR(ctx, -5.6 + c * 3.9, -1.8 + r * 3.5, 3.2, 2.8, 0.8); ctx.fill();
      }
      ctx.restore();
    } else if (id === 'grimoire') {
      avGlowSpot(ctx, 27, 60, 20, '#9B7BFF', .32);
      ctx.save(); ctx.translate(27.4, 60); ctx.rotate(-0.12);
      /* 뜬 책 */
      ctx.fillStyle = '#2A1F52'; ctx.strokeStyle = '#0F0B24'; ctx.lineWidth = 1.1;
      ctx.beginPath(); ctx.moveTo(-9.4, -3.4); ctx.quadraticCurveTo(-2, -6.4, 0, -3.2); ctx.quadraticCurveTo(2, -6.4, 9.4, -3.4);
      ctx.quadraticCurveTo(9.4, 6.4, 0, 8.4); ctx.quadraticCurveTo(-9.4, 6.4, -9.4, -3.4); ctx.closePath(); ctx.fill(); ctx.stroke();
      ctx.fillStyle = avLG(ctx, -8, -4, 8, 8, '#FBF4E2', '#E4D8BE');
      ctx.beginPath(); ctx.moveTo(-8.4, -3.2); ctx.quadraticCurveTo(-2, -5.6, -0.4, -2.6); ctx.lineTo(-0.4, 6.4);
      ctx.quadraticCurveTo(-2, 3.4, -8.4, 5.4); ctx.closePath(); ctx.fill();
      ctx.beginPath(); ctx.moveTo(8.4, -3.2); ctx.quadraticCurveTo(2, -5.6, 0.4, -2.6); ctx.lineTo(0.4, 6.4);
      ctx.quadraticCurveTo(2, 3.4, 8.4, 5.4); ctx.closePath(); ctx.fill();
      /* 룬 */
      ctx.strokeStyle = 'rgba(185,140,255,.95)'; ctx.lineWidth = 0.9;
      ctx.beginPath(); ctx.moveTo(-5.4, -1); ctx.lineTo(-3, 1.4); ctx.lineTo(-5, 3.4); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(3.6, -0.6); ctx.lineTo(5.6, 2); ctx.lineTo(3, 3.6); ctx.stroke();
      /* 금장 모서리 */
      ctx.strokeStyle = '#E2B75A'; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(-9.2, -1.4); ctx.quadraticCurveTo(-9.4, 5, -2, 7.4); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(9.2, -1.4); ctx.quadraticCurveTo(9.4, 5, 2, 7.4); ctx.stroke();
      ctx.restore();
      avSparkle(ctx, 36, 50, 2.2, '#E7D7FF', .9);
      avSparkle(ctx, 18, 70, 1.6, '#C8B4FF', .8);
      avSparkle(ctx, 33, 70, 1.4, '#FFFFFF', .8);
    } else if (id === 'thunder_trident') {
      avGlowSpot(ctx, 22, 34, 24, '#FFF08A', .28);
      ctx.strokeStyle = '#2A2233'; ctx.lineWidth = 4.8; ctx.lineCap = 'round';
      ctx.beginPath(); ctx.moveTo(19, 82); ctx.lineTo(21, 30); ctx.stroke();
      ctx.strokeStyle = avLG(ctx, 0, 82, 0, 30, '#FFF3C4', '#C9A24A', '#7E5A14'); ctx.lineWidth = 3.2;
      ctx.beginPath(); ctx.moveTo(19, 82); ctx.lineTo(21, 30); ctx.stroke();
      /* 머리 */
      ctx.strokeStyle = avLG(ctx, 0, 18, 0, 40, '#FFF6C8', '#C9A24A'); ctx.lineWidth = 2.8;
      ctx.beginPath(); ctx.moveTo(21, 34); ctx.lineTo(21, 20); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(21, 32); ctx.quadraticCurveTo(13, 30, 12, 22); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(21, 32); ctx.quadraticCurveTo(29, 30, 30, 22); ctx.stroke();
      ctx.fillStyle = '#FFF6C8';
      ctx.beginPath(); ctx.moveTo(21, 16); ctx.lineTo(23, 21); ctx.lineTo(19, 21); ctx.closePath(); ctx.fill();
      avDot(ctx, 12, 21, 1.5, '#FFF6C8'); avDot(ctx, 30, 21, 1.5, '#FFF6C8');
      /* 번개 */
      ctx.strokeStyle = '#9FE8FF'; ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(14, 26); ctx.lineTo(18, 31); ctx.lineTo(14.6, 33); ctx.lineTo(19, 38);
      ctx.stroke();
      ctx.strokeStyle = 'rgba(255,240,140,.9)'; ctx.lineWidth = 1.1;
      ctx.beginPath(); ctx.moveTo(27, 24); ctx.lineTo(24, 30); ctx.lineTo(27.4, 32); ctx.lineTo(24.4, 37); ctx.stroke();
      avSparkle(ctx, 21, 14, 2.2, '#FFFFFF', .95);
    } else if (id === 'galaxy_staff') {
      avGlowSpot(ctx, 24.6, 25, 26, '#9B7BFF', .34);
      ctx.strokeStyle = '#2A2233'; ctx.lineWidth = 5; ctx.lineCap = 'round';
      ctx.beginPath(); ctx.moveTo(19, 84); ctx.lineTo(23.4, 32); ctx.stroke();
      ctx.strokeStyle = avLG(ctx, 0, 84, 0, 32, '#7A62B8', '#2E2358'); ctx.lineWidth = 3.4;
      ctx.beginPath(); ctx.moveTo(19, 84); ctx.lineTo(23.4, 32); ctx.stroke();
      ctx.strokeStyle = 'rgba(185,140,255,.7)'; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(19.8, 78); ctx.quadraticCurveTo(22.4, 52, 23.2, 36); ctx.stroke();
      /* 은하 구체 */
      ctx.fillStyle = avRG(ctx, 24.4, 24.4, 8, [[0, '#FFE9FF'], [0.28, '#C9A7FF'], [0.62, '#5A6FE0'], [1, 'rgba(20,16,48,.95)']]);
      ctx.beginPath(); ctx.arc(24.4, 24.4, 7.4, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = 'rgba(255,255,255,.75)'; ctx.lineWidth = 0.9;
      ctx.beginPath(); ctx.ellipse(24.4, 24.4, 10.4, 3.4, -0.42, 0, Math.PI * 2); ctx.stroke();
      ctx.strokeStyle = 'rgba(185,240,255,.6)'; ctx.lineWidth = 0.7;
      ctx.beginPath(); ctx.ellipse(24.4, 24.4, 8.6, 2.4, 0.5, 0, Math.PI * 2); ctx.stroke();
      avDot(ctx, 21.4, 21.8, 0.9, '#FFFFFF');
      avDot(ctx, 27.4, 26.8, 0.8, '#FFF3C4');
      avDot(ctx, 24.4, 20, 0.7, '#FFFFFF');
      avSparkle(ctx, 34, 19, 2.4, '#FFFFFF', .95);
      avSparkle(ctx, 16, 30, 1.6, '#E0F6FF', .85);
    }
  }

var AV_SPR = {"v":"v12-sd","scale":0.55,"fixed":{"cx":515,"feet":1414,"hh":1338},"body":{"navy":{"f":"body-navy.png","x":205,"y":69,"w":619,"h":1350},"sky":{"f":"body-sky.png","x":205,"y":69,"w":619,"h":1350},"mint":{"f":"body-mint.png","x":205,"y":69,"w":619,"h":1350},"leaf":{"f":"body-leaf.png","x":205,"y":69,"w":619,"h":1350},"sun":{"f":"body-sun.png","x":205,"y":69,"w":619,"h":1350},"coral":{"f":"body-coral.png","x":205,"y":69,"w":619,"h":1350},"ruby":{"f":"body-ruby.png","x":205,"y":69,"w":619,"h":1350},"pink":{"f":"body-pink.png","x":205,"y":69,"w":619,"h":1350},"violet":{"f":"body-violet.png","x":205,"y":69,"w":619,"h":1350},"slate":{"f":"body-slate.png","x":205,"y":69,"w":619,"h":1350},"crimson":{"f":"body-crimson.png","x":205,"y":69,"w":619,"h":1350},"pastel":{"f":"body-pastel.png","x":205,"y":69,"w":619,"h":1350},"peach":{"f":"body-peach.png","x":205,"y":69,"w":619,"h":1350},"olive":{"f":"body-olive.png","x":205,"y":69,"w":619,"h":1350},"teal":{"f":"body-teal.png","x":205,"y":69,"w":619,"h":1350},"indigo":{"f":"body-indigo.png","x":205,"y":69,"w":619,"h":1350},"plum":{"f":"body-plum.png","x":205,"y":69,"w":619,"h":1350},"gold":{"f":"body-gold.png","x":205,"y":69,"w":619,"h":1350},"cream":{"f":"body-cream.png","x":205,"y":69,"w":619,"h":1350},"aqua":{"f":"body-aqua.png","x":205,"y":69,"w":619,"h":1350}},"hair":{"bob":{"f":"hair-bob.png","x":191,"y":81,"w":633,"h":904},"pony":{"f":"hair-pony.png","x":214,"y":62,"w":624,"h":700},"twin":{"f":"hair-twin.png","x":87,"y":81,"w":844,"h":877},"spiky":{"f":"hair-spiky.png","x":204,"y":57,"w":611,"h":1096},"curl":{"f":"hair-curl.png","x":186,"y":67,"w":646,"h":528},"long":{"f":"hair-long.png","x":222,"y":114,"w":585,"h":1039},"bun":{"f":"hair-bun.png","x":229,"y":52,"w":560,"h":1101},"wave":{"f":"hair-wave.png","x":178,"y":64,"w":693,"h":926},"twoblock":{"f":"hair-twoblock.png","x":231,"y":81,"w":553,"h":514},"wolf":{"f":"hair-wolf.png","x":198,"y":80,"w":621,"h":879},"halfbun":{"f":"hair-halfbun.png","x":218,"y":29,"w":599,"h":994},"medium":{"f":"hair-medium.png","x":153,"y":121,"w":706,"h":933},"hime":{"f":"hair-hime.png","x":220,"y":112,"w":591,"h":1026},"pixie":{"f":"hair-pixie.png","x":230,"y":79,"w":564,"h":447},"regent":{"f":"hair-regent.png","x":227,"y":78,"w":558,"h":445},"braid":{"f":"hair-braid.png","x":98,"y":88,"w":834,"h":1051},"rollbun":{"f":"hair-rollbun.png","x":182,"y":55,"w":652,"h":849},"sidetail":{"f":"hair-sidetail.png","x":205,"y":60,"w":710,"h":849},"wavebob":{"f":"hair-wavebob.png","x":77,"y":78,"w":825,"h":732},"curlylong":{"f":"hair-curlylong.png","x":132,"y":66,"w":783,"h":936},"halfup":{"f":"hair-halfup.png","x":114,"y":0,"w":802,"h":1069},"twintail":{"f":"hair-twintail.png","x":77,"y":78,"w":877,"h":689},"longspiky":{"f":"hair-longspiky.png","x":194,"y":114,"w":638,"h":994}},"face":{"wink":{"f":"face-wink.png","x":312,"y":410,"w":365,"h":164},"happy":{"f":"face-happy.png","x":260,"y":378,"w":538,"h":312},"cool":{"f":"face-cool.png","x":327,"y":380,"w":466,"h":323},"cat":{"f":"face-cat.png","x":315,"y":378,"w":454,"h":245},"blush":{"f":"face-blush.png","x":326,"y":409,"w":467,"h":290},"star":{"f":"face-star.png","x":259,"y":378,"w":533,"h":278},"focus":{"f":"face-focus.png","x":342,"y":409,"w":351,"h":82},"surprise":{"f":"face-surprise.png","x":322,"y":337,"w":370,"h":359},"sulk":{"f":"face-sulk.png","x":322,"y":337,"w":370,"h":359},"heart":{"f":"face-heart.png","x":322,"y":337,"w":370,"h":359},"sleepy":{"f":"face-sleepy.png","x":322,"y":337,"w":370,"h":359},"smirk":{"f":"face-smirk.png","x":322,"y":337,"w":370,"h":359},"teary":{"f":"face-teary.png","x":322,"y":337,"w":370,"h":359},"wink2":{"f":"face-wink2.png","x":322,"y":337,"w":370,"h":359},"grin":{"f":"face-grin.png","x":322,"y":337,"w":370,"h":359}},"acc":{"cap":{"f":"acc-cap.png","x":209,"y":65,"w":592,"h":538},"glasses":{"f":"acc-glasses.png","x":239,"y":379,"w":554,"h":324},"bow":{"f":"acc-bow.png","x":226,"y":79,"w":596,"h":519},"crown":{"f":"acc-crown.png","x":244,"y":61,"w":572,"h":562},"phones":{"f":"acc-phones.png","x":220,"y":147,"w":590,"h":525},"scarf":{"f":"acc-scarf.png","x":348,"y":630,"w":352,"h":213},"wizard":{"f":"acc-wizard.png","x":51,"y":36,"w":922,"h":587}},"cos":{"visor":{"f":"cos-visor.png","x":214,"y":82,"w":603,"h":513},"cat_ears":{"f":"cos-cat_ears.png","x":202,"y":63,"w":615,"h":534},"hood":{"f":"cos-hood.png","x":193,"y":49,"w":634,"h":574},"bunny_ears":{"f":"cos-bunny_ears.png","x":241,"y":14,"w":542,"h":609},"wizard_hat":{"f":"cos-wizard_hat.png","x":136,"y":7,"w":750,"h":616},"crown":{"f":"cos-crown.png","x":228,"y":26,"w":591,"h":570},"dragon_horns":{"f":"cos-dragon_horns.png","x":211,"y":51,"w":606,"h":545},"halo":{"f":"cos-halo.png","x":215,"y":0,"w":598,"h":622},"round_glasses":{"f":"cos-round_glasses.png","x":218,"y":347,"w":599,"h":256},"star_shades":{"f":"cos-star_shades.png","x":219,"y":347,"w":598,"h":250},"goggles":{"f":"cos-goggles.png","x":218,"y":347,"w":600,"h":345},"thief_mask":{"f":"cos-thief_mask.png","x":222,"y":347,"w":595,"h":251},"red_awaken":{"f":"cos-red_awaken.png","x":222,"y":347,"w":595,"h":237},"galaxy_band":{"f":"cos-galaxy_band.png","x":222,"y":347,"w":594,"h":227},"jumper":{"f":"cos-jumper.png","x":247,"y":565,"w":528,"h":848},"hoodie":{"f":"cos-hoodie.png","x":249,"y":565,"w":525,"h":849},"detective_coat":{"f":"cos-detective_coat.png","x":250,"y":565,"w":524,"h":880},"archmage_robe":{"f":"cos-archmage_robe.png","x":206,"y":565,"w":609,"h":858},"paladin_armor":{"f":"cos-paladin_armor.png","x":248,"y":565,"w":527,"h":849},"astronaut_suit":{"f":"cos-astronaut_suit.png","x":246,"y":565,"w":532,"h":853},"cloak":{"f":"cos-cloak.png","x":191,"y":79,"w":634,"h":1307},"butterfly_wings":{"f":"cos-butterfly_wings.png","x":65,"y":79,"w":879,"h":1330},"wings":{"f":"cos-wings.png","x":114,"y":81,"w":799,"h":1306},"demon_wings":{"f":"cos-demon_wings.png","x":47,"y":81,"w":930,"h":1312},"jetpack":{"f":"cos-jetpack.png","x":201,"y":181,"w":623,"h":1210},"fox_tail":{"f":"cos-fox_tail.png","x":14,"y":80,"w":1001,"h":1310},"pencil_sword":{"f":"cos-pencil_sword.png","x":85,"y":133,"w":732,"h":1230},"math_wand":{"f":"cos-math_wand.png","x":217,"y":127,"w":688,"h":1159},"golden_calc":{"f":"cos-golden_calc.png","x":577,"y":259,"w":241,"h":1084},"grimoire":{"f":"cos-grimoire.png","x":345,"y":425,"w":638,"h":540},"thunder_trident":{"f":"cos-thunder_trident.png","x":57,"y":117,"w":760,"h":1246},"galaxy_staff":{"f":"cos-galaxy_staff.png","x":214,"y":133,"w":753,"h":1230},"hairpin_blossom":{"f":"cos-hairpin_blossom.png","x":231,"y":250,"w":248,"h":200},"santa_hat":{"f":"cos-santa_hat.png","x":136,"y":7,"w":750,"h":616},"tiara":{"f":"cos-tiara.png","x":228,"y":26,"w":591,"h":570},"unicorn_horn":{"f":"cos-unicorn_horn.png","x":454,"y":30,"w":123,"h":430},"heart_glasses":{"f":"cos-heart_glasses.png","x":218,"y":347,"w":599,"h":256},"monocle":{"f":"cos-monocle.png","x":218,"y":347,"w":599,"h":256},"frost_lens":{"f":"cos-frost_lens.png","x":218,"y":347,"w":600,"h":345},"void_eyes":{"f":"cos-void_eyes.png","x":222,"y":347,"w":594,"h":227},"sailor":{"f":"cos-sailor.png","x":247,"y":565,"w":528,"h":848},"padding_parka":{"f":"cos-padding_parka.png","x":249,"y":565,"w":525,"h":849},"hanbok":{"f":"cos-hanbok.png","x":250,"y":565,"w":524,"h":880},"idol_stage":{"f":"cos-idol_stage.png","x":248,"y":565,"w":527,"h":849},"snow_wings":{"f":"cos-snow_wings.png","x":65,"y":79,"w":879,"h":1330},"hero_cape":{"f":"cos-hero_cape.png","x":191,"y":79,"w":634,"h":1307},"phoenix_wings":{"f":"cos-phoenix_wings.png","x":114,"y":81,"w":799,"h":1306},"book":{"f":"cos-book.png","x":420,"y":720,"w":560,"h":474},"bubble_tea":{"f":"cos-bubble_tea.png","x":577,"y":259,"w":241,"h":1084},"ruler_blade":{"f":"cos-ruler_blade.png","x":161,"y":600,"w":378,"h":760},"star_scepter":{"f":"cos-star_scepter.png","x":502,"y":466,"w":377,"h":820},"rainbow_wings":{"f":"cos-rainbow_wings.png","x":114,"y":81,"w":799,"h":1306}}};;
  var AV_SPR_BASE = 'assets/avatar/';
  /* 🎩 모자 쓴 머리 — 챙 선보다 위로 튀어나온 머리카락은 가린다 (모자 그림에서 자동으로 잰 선, 틀 좌표)
     brim: x0부터 step 간격의 챙 아랫선 y — 그 아래 머리카락만 보인다 · poly: 후드 바깥 윤곽 안쪽만 보인다 */
  var AV_HATCLIP = {"cos:santa_hat":{"t":"brim","x0":-264,"step":8,"y":[468,468,468,468,468,468,468,468,468,468,468,468,468,468,468,468,468,468,468,468,468,468,468,468,468,468,468,468,468,468,468,468,468,468,468,468,468,468,468,468,468,468,468,468,468,468,468,468,468,468,468,494,495,496,513,524,522,462,451,444,441,438,432,427,422,421,419,417,414,411,410,410,409,406,404,402,402,402,400,398,397,395,396,401,402,402,400,400,399,398,404,410,410,410,413,419,419,419,419,417,419,427,429,429,430,438,444,446,448,452,461,463,463,468,473,482,491,494,499,510,516,518,518,523,577,576,564,558,558,532,498,498,308,307,307,306,306,302,296,290,286,274,272,253,243,243,243,243,243,243,243,243,243,243,243,243,243,243,243,243,243,243,243,243,243,243,243,243,243,243,243,243,243,243,243,243,243,243,243,243,243,243,243,243,243,243,243,243,243,243,243,243,243,243]},"cos:wizard_hat":{"t":"brim","x0":-264,"step":8,"y":[382,382,382,382,382,382,382,382,382,382,382,382,382,382,382,382,382,382,382,382,382,382,382,382,382,382,382,382,382,382,382,382,382,382,382,382,382,382,382,382,382,382,382,382,382,382,382,382,382,382,382,389,401,409,418,424,429,435,440,444,449,453,456,460,476,487,520,541,541,604,612,612,612,612,612,612,612,612,612,612,612,612,612,612,612,612,612,612,612,612,533,532,529,527,542,539,536,534,527,520,515,533,612,612,612,612,612,612,612,612,612,612,612,610,600,601,612,612,612,612,612,612,612,561,545,545,526,524,522,522,521,520,519,517,516,514,512,511,507,505,501,498,493,485,484,484,484,484,484,484,484,484,484,484,484,484,484,484,484,484,484,484,484,484,484,484,484,484,484,484,484,484,484,484,484,484,484,484,484,484,484,484,484,484,484,484,484,484,484,484,484,484,484,484]},"acc:cap":{"t":"brim","x0":-191,"step":8,"y":[399,399,399,399,399,399,399,399,399,399,399,399,399,399,399,399,399,399,399,399,399,399,399,399,399,399,399,399,399,399,399,399,399,399,399,399,399,399,399,399,399,399,399,399,399,399,399,399,399,399,399,401,401,401,372,362,357,351,491,564,575,582,587,590,592,592,592,529,472,465,463,460,460,568,569,569,568,566,548,486,495,436,427,426,327,447,328,329,333,334,336,339,341,344,436,480,480,483,566,568,569,569,568,566,548,463,465,471,475,486,493,418,396,395,386,384,379,373,373,492,388,385,448,418,418,418,418,418,418,418,418,418,418,418,418,418,418,418,418,418,418,418,418,418,418,418,418,418,418,418,418,418,418,418,418,418,418,418,418,418,418,418,418,418,418,418,418,418,418,418,418,418,418,418,418]},"acc:wizard":{"t":"brim","x0":-349,"step":8,"y":[414,414,414,414,414,414,414,414,414,414,414,414,414,414,414,414,414,414,414,414,414,414,414,414,414,414,414,414,414,414,414,414,414,414,414,414,414,414,414,414,414,414,414,414,414,414,414,414,414,414,414,419,426,432,437,441,445,449,452,456,457,460,464,466,468,470,472,475,476,478,480,482,483,485,486,488,488,554,575,588,597,603,609,612,612,612,612,612,612,579,581,586,588,591,592,592,591,589,586,579,563,466,465,462,459,457,475,472,468,467,461,454,447,467,554,577,584,588,591,592,592,592,590,587,584,578,575,612,612,612,612,612,612,609,604,598,588,578,555,513,512,512,510,509,509,507,506,505,504,502,501,500,498,496,493,492,490,487,485,482,479,476,471,465,458,453,453,453,453,453,453,453,453,453,453,453,453,453,453,453,453,453,453,453,453,453,453,453,453,453,453,453,453,453,453,453,453,453,453,453,453,453,453,453,453,453,453,453,453,453,453,453,453,453,453,453]},"cos:hood":{"t":"poly","p":[[298,174],[270,211],[249,253],[229,316],[217,374],[200,483],[200,595],[209,615],[352,615],[339,596],[321,595],[301,586],[273,559],[261,528],[261,511],[271,491],[263,475],[263,460],[282,429],[284,418],[289,415],[293,404],[319,370],[321,358],[334,348],[345,328],[357,322],[357,316],[390,295],[422,268],[433,268],[452,258],[469,257],[491,249],[518,249],[547,255],[582,272],[593,282],[603,286],[622,285],[625,288],[625,302],[603,304],[601,308],[624,311],[629,319],[655,342],[675,370],[685,393],[690,395],[689,423],[652,425],[649,412],[618,410],[599,413],[597,426],[591,428],[593,433],[617,429],[677,429],[681,435],[687,436],[689,427],[698,424],[698,399],[714,398],[722,413],[728,418],[731,428],[740,436],[740,442],[753,467],[753,481],[739,482],[737,485],[749,492],[752,506],[758,509],[761,544],[753,560],[733,581],[707,595],[683,595],[671,615],[812,613],[819,597],[819,490],[804,393],[799,378],[797,351],[782,288],[764,240],[747,207],[717,167],[680,132],[631,96],[572,63],[554,56],[485,56],[442,72],[386,103],[328,145]],"below":613}};
  function avHairClip(ctx, keys) {
    var n = 0;
    keys.forEach(function (k) {
      var c = AV_HATCLIP[k]; if (!c) return;
      ctx.beginPath();
      if (c.t === 'brim') {
        var x = c.x0;
        ctx.moveTo(x, 3000);
        for (var i = 0; i < c.y.length; i++, x += c.step) ctx.lineTo(x, c.y[i]);
        ctx.lineTo(x - c.step, 3000);
      } else {
        ctx.moveTo(c.p[0][0], c.p[0][1]);
        for (var j = 1; j < c.p.length; j++) ctx.lineTo(c.p[j][0], c.p[j][1]);
      }
      ctx.closePath(); ctx.clip(); n++;
    });
    return n;
  }
  var AV_IMG = {}, AV_DRAW_REG = [], AV_REPAINT_Q = false;

  function avColorId(hex) {
    var h = String(hex || '').toLowerCase();
    for (var i = 0; i < AV_COLORS.length; i++)
      if (AV_COLORS[i].v.toLowerCase() === h || AV_COLORS[i].id === h) return AV_COLORS[i].id;
    return 'navy';
  }
  function avPic(group, id) {
    var g = AV_SPR && AV_SPR[group];
    return (g && id && g[id]) ? g[id] : null;
  }
  function avLoad(a) {
    if (!a || !a.f) return null;
    var n = a.f, c = AV_IMG[n];
    if (c) return c.state === 1 ? c.img : null;
    c = AV_IMG[n] = { state: 0, img: null };
    var im = new Image();
    im.onload = function () { c.img = im; c.state = 1; avQueueRepaint(); };
    im.onerror = function () { c.state = 2; avQueueRepaint(); };
    im.src = AV_SPR_BASE + n + '?v=' + (AV_SPR.v || '1');   /* 그림을 고치면 v를 올려 옛 그림 캐시를 피한다 */
    return null;
  }
  function avImgState(a) {
    var c = a && a.f ? AV_IMG[a.f] : null;
    return c ? c.state : -1;
  }
  function avQueueRepaint() {
    var run = function () { avRepaintAll(); };
    if (typeof requestAnimationFrame === 'function') requestAnimationFrame(run);
    else setTimeout(run, 40);
  }
  function avRepaintAll() {
    var list = AV_DRAW_REG; AV_DRAW_REG = [];
    for (var i = 0; i < list.length; i++) {
      var r = list[i];
      if (!r || !r.ctx || !r.ctx.canvas) continue;
      var cv = r.ctx.canvas;
      if (typeof cv.isConnected === 'boolean' && !cv.isConnected) continue;
      try {
        r.ctx.save();
        if (r.tx && r.ctx.setTransform) r.ctx.setTransform(r.tx[0], r.tx[1], r.tx[2], r.tx[3], r.tx[4], r.tx[5]);
        drawAvatar(r.ctx, r.W, r.H, r.av, r.opt);
        r.ctx.restore();
      } catch (e) { }
    }
    try { document.dispatchEvent(new CustomEvent('gns:avatar-repaint')); } catch (e) { }
  }
  /* 스프라이트 한 장 — 아직 안 왔으면 조용히 넘어가고, 오면 다시 그린다 */
  function avLayer(ctx, a, pre) {
    if (!a) return 0;
    var im = pre || avLoad(a);
    if (!im) return 0;
    ctx.drawImage(im, a.x, a.y, a.w, a.h);
    return 1;
  }

  /* 오라 — 발밑 글로우 · 파티클 (캔버스로 그린다) */
  function avAuraSprite(ctx, id, front) {
    if (!id) return;
    var CX = AV_SPR.fixed.cx, FY = 1408;
    function rad(cx, cy, r, stops) {
      var g = ctx.createRadialGradient(cx, cy, 0, cx, cy, r);
      for (var i = 0; i < stops.length; i++) g.addColorStop(stops[i][0], stops[i][1]);
      return g;
    }
    function star(x, y, r, col) {
      ctx.beginPath();
      for (var i = 0; i < 8; i++) {
        var a = i * Math.PI / 4, rr = i % 2 ? r * 0.34 : r;
        var px = x + Math.cos(a) * rr, py = y + Math.sin(a) * rr;
        if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      }
      ctx.closePath(); ctx.fillStyle = col; ctx.fill();
    }
    function ground(rx, ry, stops) {
      ctx.fillStyle = rad(CX, FY, rx, stops);
      ctx.beginPath(); ctx.ellipse(CX, FY, rx, ry, 0, 0, Math.PI * 2); ctx.fill();
    }
    if (!front) {
      if (id === 'clover') {
        ground(320, 96, [[0, 'rgba(110,240,170,.42)'], [0.5, 'rgba(52,190,116,.20)'], [1, 'rgba(52,190,116,0)']]);
        var cl = [[-262, 10, 15], [-206, 40, 18], [-140, 56, 16], [-70, 64, 20], [10, 60, 18], [86, 56, 16], [158, 44, 19], [228, 22, 15], [-176, -24, 13], [-96, 4, 12], [40, 6, 13], [128, -8, 12], [196, -18, 11]];
        for (var i = 0; i < cl.length; i++) {
          var x = CX + cl[i][0], y = FY + cl[i][1], r = cl[i][2];
          ctx.save(); ctx.translate(x, y); ctx.rotate(0.2 + (i % 3) * 0.5);
          for (var k = 0; k < 4; k++) {
            ctx.save(); ctx.rotate(k * Math.PI / 2 + 0.4);
            ctx.beginPath(); ctx.moveTo(0, 0);
            ctx.bezierCurveTo(-r * .95, -r * 1.15, -r * 1.2, -r * 2.3, 0, -r * 2.2);
            ctx.bezierCurveTo(r * 1.2, -r * 2.3, r * .95, -r * 1.15, 0, 0);
            ctx.fillStyle = k % 2 ? 'rgba(96,226,148,.95)' : 'rgba(58,192,112,.97)';
            ctx.fill(); ctx.strokeStyle = 'rgba(20,92,50,.6)'; ctx.lineWidth = 1.6; ctx.stroke();
            ctx.restore();
          }
          ctx.beginPath(); ctx.arc(0, 0, r * .32, 0, Math.PI * 2);
          ctx.fillStyle = 'rgba(200,255,222,.9)'; ctx.fill();
          ctx.restore();
        }
      } else if (id === 'star_ring') {
        ground(300, 92, [[0, 'rgba(255,232,160,.44)'], [0.55, 'rgba(255,198,84,.18)'], [1, 'rgba(255,198,84,0)']]);
        ctx.strokeStyle = 'rgba(255,226,140,.8)'; ctx.lineWidth = 4;
        ctx.beginPath(); ctx.ellipse(CX, FY - 4, 268, 62, 0, 0, Math.PI * 2); ctx.stroke();
        ctx.strokeStyle = 'rgba(255,255,255,.6)'; ctx.lineWidth = 1.6;
        ctx.beginPath(); ctx.ellipse(CX, FY - 4, 268, 62, 0, 0, Math.PI * 2); ctx.stroke();
        ctx.strokeStyle = 'rgba(255,238,180,.45)'; ctx.lineWidth = 2.4;
        ctx.beginPath(); ctx.ellipse(CX, FY - 4, 196, 44, 0, 0, Math.PI * 2); ctx.stroke();
        for (var j = 0; j < 22; j++) {
          var t = j / 22 * Math.PI * 2, sx = CX + Math.cos(t) * 268, sy = FY - 4 + Math.sin(t) * 62;
          star(sx, sy, 9 + (j % 3) * 2.6, j % 2 ? 'rgba(255,248,214,.97)' : 'rgba(255,212,104,.94)');
        }
      } else if (id === 'ice_crystal') {
        ground(320, 96, [[0, 'rgba(160,236,255,.42)'], [0.55, 'rgba(92,184,244,.18)'], [1, 'rgba(92,184,244,0)']]);
        var sh = [[-268, 96, 0], [-212, 158, -0.12], [-146, 196, 0], [-84, 128, 0.1], [0, 96, 0], [86, 132, -0.1], [148, 190, 0], [214, 150, 0.12], [268, 92, 0]];
        for (var m = 0; m < sh.length; m++) {
          var bx = CX + sh[m][0], hh = sh[m][1], wd = hh * 0.36;
          ctx.save(); ctx.translate(bx, FY + 10); ctx.rotate(sh[m][2]);
          var g2 = ctx.createLinearGradient(0, 0, 0, -hh);
          g2.addColorStop(0, 'rgba(58,138,214,.95)'); g2.addColorStop(0.5, 'rgba(168,236,255,.96)'); g2.addColorStop(1, 'rgba(255,255,255,.99)');
          ctx.beginPath();
          ctx.moveTo(0, 0);
          ctx.lineTo(-wd * 0.55, -hh * 0.5);
          ctx.lineTo(-wd * 0.12, -hh);
          ctx.lineTo(wd * 0.5, -hh * 0.55);
          ctx.lineTo(wd * 0.6, -hh * 0.14);
          ctx.closePath();
          ctx.fillStyle = g2; ctx.fill();
          ctx.strokeStyle = 'rgba(220,250,255,.92)'; ctx.lineWidth = 1.8; ctx.stroke();
          ctx.strokeStyle = 'rgba(255,255,255,.55)'; ctx.lineWidth = 1.2;
          ctx.beginPath(); ctx.moveTo(-wd * 0.1, -hh * 0.12); ctx.lineTo(-wd * 0.06, -hh * 0.86); ctx.stroke();
          ctx.restore();
        }
      } else if (id === 'aura') {
        ground(330, 120, [[0, 'rgba(255,200,96,.5)'], [0.45, 'rgba(255,124,42,.26)'], [1, 'rgba(255,90,30,0)']]);
        var fx = [-252, -196, -142, -88, -30, 30, 88, 142, 196, 252];
        for (var f = 0; f < fx.length; f++) {
          var px = CX + fx[f], hgt = 150 + (f % 3) * 52 + Math.abs(fx[f]) * 0.12;
          var g3 = ctx.createLinearGradient(px, FY + 14, px, FY - hgt);
          g3.addColorStop(0, 'rgba(255,92,26,.95)'); g3.addColorStop(0.4, 'rgba(255,158,42,.88)'); g3.addColorStop(1, 'rgba(255,240,166,0)');
          ctx.beginPath();
          ctx.moveTo(px - 30, FY + 14);
          ctx.bezierCurveTo(px - 52, FY - hgt * 0.42, px - 14, FY - hgt * 0.78, px + 4, FY - hgt);
          ctx.bezierCurveTo(px + 30, FY - hgt * 0.66, px + 46, FY - hgt * 0.32, px + 30, FY + 14);
          ctx.closePath(); ctx.fillStyle = g3; ctx.fill();
        }
        ctx.fillStyle = rad(CX, FY + 6, 170, [[0, 'rgba(255,244,196,.62)'], [1, 'rgba(255,180,90,0)']]);
        ctx.beginPath(); ctx.ellipse(CX, FY + 6, 170, 44, 0, 0, Math.PI * 2); ctx.fill();
      } else if (id === 'rainbow_aurora') {
        var bands = ['rgba(255,120,150,.34)', 'rgba(255,196,110,.32)', 'rgba(255,248,160,.30)', 'rgba(140,236,180,.30)', 'rgba(120,190,255,.32)', 'rgba(190,150,255,.32)'];
        for (var b = 0; b < bands.length; b++) {
          ctx.beginPath();
          ctx.ellipse(CX, FY + 20, 470 + b * 22, 470 + b * 20, 0, Math.PI * 1.02, Math.PI * 1.98);
          ctx.strokeStyle = bands[b]; ctx.lineWidth = 26 - b * 1.6; ctx.stroke();
        }
        for (var b2 = 0; b2 < bands.length; b2++) {
          ctx.beginPath();
          ctx.ellipse(CX, FY + 8, 300 + b2 * 12, 74 + b2 * 5, 0, 0, Math.PI * 2);
          ctx.strokeStyle = bands[b2]; ctx.lineWidth = 12 - b2; ctx.stroke();
        }
        ground(320, 96, [[0, 'rgba(210,235,255,.34)'], [1, 'rgba(210,235,255,0)']]);
      } else if (id === 'blackhole') {
        ctx.fillStyle = rad(CX, FY - 10, 340, [[0, 'rgba(22,4,42,.96)'], [0.4, 'rgba(50,14,90,.9)'], [0.66, 'rgba(104,44,160,.5)'], [1, 'rgba(60,20,110,0)']]);
        ctx.beginPath(); ctx.ellipse(CX, FY - 10, 340, 112, 0, 0, Math.PI * 2); ctx.fill();
        ctx.beginPath(); ctx.ellipse(CX, FY - 6, 196, 58, 0, 0, Math.PI * 2);
        ctx.fillStyle = 'rgba(6,2,16,.97)'; ctx.fill();
        ctx.strokeStyle = 'rgba(206,150,255,.9)'; ctx.lineWidth = 3.4;
        ctx.beginPath(); ctx.ellipse(CX, FY - 6, 200, 60, 0, 0, Math.PI * 2); ctx.stroke();
        for (var s = 0; s < 4; s++) {
          ctx.strokeStyle = 'rgba(178,120,255,' + (0.6 - s * 0.12) + ')'; ctx.lineWidth = 2.6;
          ctx.beginPath();
          ctx.ellipse(CX, FY - 6, 236 + s * 26, 74 + s * 10, s * 0.2, 0, Math.PI * 1.7); ctx.stroke();
        }
        var stars = [[-272, -26], [-212, 30], [-146, -40], [130, -34], [190, 24], [270, -14], [56, 44], [-56, -38], [0, -70]];
        for (var q = 0; q < stars.length; q++) star(CX + stars[q][0], FY + stars[q][1], 6 + (q % 3) * 3.4, 'rgba(240,220,255,.92)');
      } else if (id === 'petals') {
        ground(320, 96, [[0, 'rgba(255,182,210,.44)'], [0.5, 'rgba(255,124,172,.18)'], [1, 'rgba(255,124,172,0)']]);
        var pt = [[-286, -26], [-214, 26], [-150, -56], [-84, 34], [-16, -18], [52, 40], [118, -46], [186, 20], [252, -14], [-250, 196], [-170, 240], [-96, 266], [-14, 288], [70, 270], [150, 242], [228, 200]];
        for (var p1 = 0; p1 < pt.length; p1++) {
          var pxx = CX + pt[p1][0], pyy = FY + pt[p1][1], prr = 14 + (p1 % 3) * 6;
          ctx.save(); ctx.translate(pxx, pyy); ctx.rotate(p1 * 0.7);
          for (var k1 = 0; k1 < 5; k1++) {
            ctx.save(); ctx.rotate(k1 * Math.PI * 2 / 5);
            ctx.beginPath(); ctx.moveTo(0, 0);
            ctx.bezierCurveTo(-prr * 0.55, -prr * 0.95, prr * 0.55, -prr * 0.95, 0, 0);
            ctx.fillStyle = k1 % 2 ? 'rgba(255,196,216,.96)' : 'rgba(255,140,182,.96)';
            ctx.fill(); ctx.restore();
          }
          ctx.beginPath(); ctx.arc(0, 0, prr * 0.24, 0, Math.PI * 2);
          ctx.fillStyle = 'rgba(255,248,238,.95)'; ctx.fill();
          ctx.restore();
        }
      } else if (id === 'snow_aura') {
        ground(330, 104, [[0, 'rgba(198,236,255,.48)'], [0.5, 'rgba(120,196,246,.20)'], [1, 'rgba(120,196,246,0)']]);
        var fl = [[-280, -20, 22], [-206, 44, 16], [-138, -58, 26], [-64, 26, 18], [10, -34, 24], [84, 48, 17], [156, -46, 22], [232, 22, 19], [-240, 210, 14], [-160, 258, 18], [-76, 288, 15], [10, 300, 19], [96, 282, 14], [178, 244, 17], [248, 196, 13]];
        for (var f1 = 0; f1 < fl.length; f1++) {
          var sxx = CX + fl[f1][0], syy = FY + fl[f1][1], srr = fl[f1][2];
          ctx.save(); ctx.translate(sxx, syy);
          ctx.strokeStyle = 'rgba(238,252,255,.95)'; ctx.lineWidth = Math.max(1.6, srr * 0.13); ctx.lineCap = 'round';
          for (var a1 = 0; a1 < 6; a1++) {
            ctx.save(); ctx.rotate(a1 * Math.PI / 3);
            ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, -srr); ctx.stroke();
            ctx.beginPath(); ctx.moveTo(0, -srr * 0.55); ctx.lineTo(srr * 0.34, -srr * 0.78);
            ctx.moveTo(0, -srr * 0.55); ctx.lineTo(-srr * 0.34, -srr * 0.78); ctx.stroke();
            ctx.restore();
          }
          ctx.beginPath(); ctx.arc(0, 0, srr * 0.17, 0, Math.PI * 2);
          ctx.fillStyle = 'rgba(255,255,255,.95)'; ctx.fill();
          ctx.restore();
        }
      } else if (id === 'notes') {
        ground(300, 92, [[0, 'rgba(255,232,168,.46)'], [0.55, 'rgba(255,196,84,.18)'], [1, 'rgba(255,196,84,0)']]);
        ctx.strokeStyle = 'rgba(255,226,146,.72)'; ctx.lineWidth = 3.4;
        ctx.beginPath(); ctx.ellipse(CX, FY - 2, 250, 58, 0, 0, Math.PI * 2); ctx.stroke();
        ctx.strokeStyle = 'rgba(255,248,206,.55)'; ctx.lineWidth = 1.6;
        ctx.beginPath(); ctx.ellipse(CX, FY - 2, 250, 58, 0, 0, Math.PI * 2); ctx.stroke();
        var nt = [[-238, 120, 1], [-150, 194, -1], [-30, 244, 1], [96, 214, -1], [214, 140, 1], [-206, -40, -1], [188, -46, 1]];
        for (var n1 = 0; n1 < nt.length; n1++) {
          var nxx = CX + nt[n1][0], nyy = FY - nt[n1][1], nsc = nt[n1][2];
          ctx.save(); ctx.translate(nxx, nyy); ctx.scale(nsc, 1);
          ctx.fillStyle = 'rgba(255,228,124,.97)'; ctx.strokeStyle = 'rgba(148,88,12,.7)'; ctx.lineWidth = 2;
          ctx.beginPath(); ctx.ellipse(0, 0, 17, 12, -0.35, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
          ctx.beginPath(); ctx.moveTo(15, -2); ctx.lineTo(15, -58); ctx.lineTo(34, -44); ctx.stroke();
          ctx.restore();
        }
      } else if (id === 'lightning') {
        ground(330, 108, [[0, 'rgba(196,150,255,.46)'], [0.45, 'rgba(126,86,236,.22)'], [1, 'rgba(126,86,236,0)']]);
        var bl = [[-262, 150], [-176, 212], [-70, 248], [46, 254], [160, 208], [254, 146]];
        for (var b1 = 0; b1 < bl.length; b1++) {
          var bxx = CX + bl[b1][0], bhh = bl[b1][1];
          ctx.save(); ctx.translate(bxx, FY + 10);
          ctx.beginPath(); ctx.moveTo(0, 0);
          for (var sg = 1; sg <= 5; sg++) {
            ctx.lineTo((sg % 2 ? 1 : -1) * (11 + sg * 3), -bhh * sg / 5);
          }
          ctx.lineJoin = 'round';
          ctx.strokeStyle = 'rgba(216,192,255,.95)'; ctx.lineWidth = 7; ctx.stroke();
          ctx.strokeStyle = 'rgba(124,78,236,.92)'; ctx.lineWidth = 3; ctx.stroke();
          ctx.restore();
        }
        ctx.fillStyle = rad(CX, FY + 6, 190, [[0, 'rgba(214,190,255,.5)'], [1, 'rgba(150,110,255,0)']]);
        ctx.beginPath(); ctx.ellipse(CX, FY + 6, 190, 50, 0, 0, Math.PI * 2); ctx.fill();
      }
      return;
    }
    /* 앞쪽 — 발밑 반짝임 */
    var frontPts = {
      clover: [[-206, 1452, 7], [-98, 1462, 6], [18, 1466, 7], [126, 1458, 6], [212, 1446, 7]],
      star_ring: [[-230, 1420, 8], [-150, 1470, 6], [-60, 1480, 7], [40, 1476, 6], [130, 1468, 8], [214, 1428, 7]],
      ice_crystal: [[-180, 1450, 7], [-60, 1464, 6], [70, 1460, 7], [180, 1446, 6]],
      aura: [[-200, 1440, 7], [-120, 1462, 6], [-30, 1470, 8], [80, 1462, 6], [170, 1444, 7], [-160, 1300, 5], [150, 1284, 5]],
      rainbow_aurora: [[-214, 1436, 8], [-120, 1470, 6], [-20, 1480, 7], [90, 1470, 6], [190, 1440, 8]],
      blackhole: [[-240, 1420, 8], [-150, 1466, 6], [-40, 1484, 7], [60, 1478, 6], [160, 1462, 8], [240, 1410, 7]],
      petals: [[-206, 1452, 7], [-98, 1462, 6], [18, 1466, 7], [126, 1458, 6], [212, 1446, 7], [-160, 1338, 5], [140, 1320, 5]],
      snow_aura: [[-224, 1444, 7], [-120, 1468, 6], [-10, 1480, 7], [100, 1470, 6], [206, 1436, 7], [-80, 1348, 5], [60, 1310, 5]],
      notes: [[-220, 1438, 7], [-110, 1466, 6], [0, 1478, 7], [110, 1466, 6], [210, 1438, 7]],
      lightning: [[-236, 1424, 8], [-150, 1464, 6], [-40, 1482, 7], [60, 1476, 6], [160, 1460, 8], [236, 1416, 7]]
    }[id];
    if (frontPts) for (var p = 0; p < frontPts.length; p++) star(CX + frontPts[p][0], frontPts[p][1], frontPts[p][2], 'rgba(255,255,255,.9)');
  }

  /* 메인 (v8) — 고퀄 SD 일러스트 스프라이트를 조립해 그린다 */
  function drawAvatar(ctx, W, H, av, opt) {
    if (!ctx) return null;
    if (!AV_SPR) return avDrawLegacy(ctx, W, H, av, opt);
    av = normAvatar(av); opt = opt || {};
    var bodyA = avPic('body', avColorId(av.color));
    var bi = avLoad(bodyA);
    if (!bi && avImgState(bodyA) === 2) return avDrawLegacy(ctx, W, H, av, opt);   // 그림을 못 받으면 예전 그림으로
    var tx = null;
    try {
      if (ctx.getTransform) { var m = ctx.getTransform(); tx = [m.a, m.b, m.c, m.d, m.e, m.f]; }
    } catch (e) { }
    var reg = { ctx: ctx, W: W, H: H, av: av, opt: opt, tx: tx };
    AV_DRAW_REG.push(reg);
    if (AV_DRAW_REG.length > 80) AV_DRAW_REG.shift();
    ctx.clearRect(0, 0, W, H);
    if (!bi) return av;                                        // 오는 중 — 오면 다시 그린다
    var F = AV_SPR.fixed;
    var S = (H * 0.86) / F.hh;
    var sw = (W * 0.98) / (bodyA.w || 620);
    if (sw < S) S = sw;
    ctx.save();
    ctx.translate(W / 2 - F.cx * S, H * 0.95 - F.feet * S);
    ctx.scale(S, S);
    ctx.imageSmoothingEnabled = true;
    if ('imageSmoothingQuality' in ctx) ctx.imageSmoothingQuality = 'high';
    var cos = av.cos || [];
    var auraId = cosWornOf(cos, 'aura'), backId = cosWornOf(cos, 'back'), bodyId = cosWornOf(cos, 'body'),
        eyeId = cosWornOf(cos, 'eye'), headId = cosWornOf(cos, 'head'), handId = cosWornOf(cos, 'hand');
    avAuraSprite(ctx, auraId, false);
    avLayer(ctx, avPic('cos', backId));
    avLayer(ctx, bodyA, bi);
    avLayer(ctx, avPic('cos', bodyId));
    /* 모자를 쓰면 모자 밖으로 튀어나온 머리카락을 가린다 */
    var hatKeys = [];
    if (headId && AV_HATCLIP['cos:' + headId]) hatKeys.push('cos:' + headId);
    if (av.acc && AV_HATCLIP['acc:' + av.acc]) hatKeys.push('acc:' + av.acc);
    ctx.save(); avHairClip(ctx, hatKeys);
    avLayer(ctx, avPic('hair', av.hair));
    ctx.restore();
    avLayer(ctx, avPic('cos', headId));   /* 모자·귀 — 머리 위에, 표정보다 아래 */
    avLayer(ctx, avPic('face', av.face)); /* 표정은 항상 마지막 얼굴 값이 이긴다 */
    avLayer(ctx, avPic('cos', eyeId));
    avLayer(ctx, avPic('acc', av.acc && av.acc !== 'none' ? av.acc : null));
    avLayer(ctx, avPic('cos', handId));
    avAuraSprite(ctx, auraId, true);
    ctx.restore();
    return av;
  }

  /* =====================================================================
     🕺 움직이는 학생 캐릭터 (GNS_AVATAR.rig) — 같은 SD 그림을 머리·몸통·양팔·양다리로 나눠
     관절마다 돌려서 걷고 · 손 흔들고 · 뛰고 · 춤춘다. 머리 모양·표정·옷장 아이템도 부위에 붙어 같이 움직인다.
     · 20가지 옷 색 몸 그림이 모두 같은 틀이라 부위 경계(틀 좌표)를 한 번만 정해 두면 모든 학생에게 맞는다.
     · 부위 그림은 처음 한 번 만들어 두고(오프스크린 캔버스), 매 프레임엔 6장을 돌려 그리기만 한다 → 가볍다.
     ===================================================================== */
  var RIG_FW = 1040, RIG_FH = 1460, RIG_Q = 0.5;      /* 틀 크기 · 부위 캔버스 해상도(틀의 절반) */
  function rigF(x, y) { return [205 + x * 619 / 340, 69 + y * 1350 / 743]; }   /* 몸 그림(340×743) → 틀 좌표 */
  var RIG_POLY = {
    head:  [[0, 0], [340, 0], [340, 323], [0, 323]],
    /* 몸통 — 어깨 둥근 부분까지는 몸통에도 남겨 팔을 들어도 어깨가 비지 않게 */
    torso: [[100, 300], [240, 300], [236, 380], [240, 445], [244, 562], [96, 562], [100, 445], [104, 380]],
    /* 팔 — 어깨 이음선(소매 위) → 겨드랑이 → 옆구리 바깥을 따라 나눈다 (짧은 소매·후드 긴 소매 모두) */
    armL:  [[0, 300], [124, 324], [113, 380], [100, 446], [92, 562], [0, 590]],
    armR:  [[340, 300], [216, 324], [227, 380], [240, 446], [248, 562], [340, 590]],
    legL:  [[80, 505], [170, 505], [170, 743], [34, 743]],
    legR:  [[166, 505], [262, 505], [306, 743], [166, 743]]
  };
  var RIG_PIV = { head: rigF(170, 322), torso: rigF(170, 520), armL: rigF(110, 352), armR: rigF(230, 352), legL: rigF(126, 512), legR: rigF(212, 512) };
  function rigClip(ctx, name) {
    var P = RIG_POLY[name]; ctx.beginPath();
    for (var i = 0; i < P.length; i++) { var q = rigF(P[i][0], P[i][1]); if (i) ctx.lineTo(q[0], q[1]); else ctx.moveTo(q[0], q[1]); }
    ctx.closePath(); ctx.clip();
  }
  function rigCanvas() {
    var c = document.createElement('canvas'); c.width = Math.round(RIG_FW * RIG_Q); c.height = Math.round(RIG_FH * RIG_Q);
    var x = c.getContext('2d'); x.scale(RIG_Q, RIG_Q); x.imageSmoothingEnabled = true; if ('imageSmoothingQuality' in x) x.imageSmoothingQuality = 'high';
    return { c: c, x: x };
  }
  function rigBuild(av) {
    av = normAvatar(av);
    var cos = av.cos || [];
    var W = { aura: cosWornOf(cos, 'aura'), back: cosWornOf(cos, 'back'), body: cosWornOf(cos, 'body'), eye: cosWornOf(cos, 'eye'), head: cosWornOf(cos, 'head'), hand: cosWornOf(cos, 'hand') };
    var L = {
      body: avPic('body', avColorId(av.color)), bodyCos: avPic('cos', W.body), back: avPic('cos', W.back), hair: avPic('hair', av.hair),
      headCos: avPic('cos', W.head), face: avPic('face', av.face), eyeCos: avPic('cos', W.eye),
      acc: avPic('acc', av.acc && av.acc !== 'none' ? av.acc : null), hand: avPic('cos', W.hand)
    };
    var need = Object.keys(L).filter(function (k) { return L[k]; });
    var imgs = {}, missing = 0;
    need.forEach(function (k) { var im = avLoad(L[k]); if (im) imgs[k] = im; else if (avImgState(L[k]) !== 2) missing++; });
    var rig = { av: av, ready: false, parts: null, aura: W.aura, lock: {} };
    /* 손 소품 그림에는 쥔 손·팔까지 그려져 있다 → 소품과 겹치는 손은 소품을 쥔 채 고정한다 */
    if (L.hand) {
      var hb = [L.hand.x, L.hand.y, L.hand.x + L.hand.w, L.hand.y + L.hand.h];
      var hit = function (a, b) { var p0 = rigF(a[0], a[1]), p1 = rigF(b[0], b[1]); return hb[0] < p1[0] && hb[2] > p0[0] && hb[1] < p1[1] && hb[3] > p0[1]; };
      if (hit([18, 468], [88, 548])) rig.lock.armL = 1;
      if (hit([252, 468], [322, 548])) rig.lock.armR = 1;
    }
    if (missing) return rig;                       /* 그림이 오는 중 — 다시 부르면 된다 */
    function lay(ctx, k) { var a = L[k], im = imgs[k]; if (a && im) ctx.drawImage(im, a.x, a.y, a.w, a.h); }
    var parts = {};
    /* 몸통 — 날개·망토(뒤) + 몸 + 의상 + 목도리 */
    ['torso', 'armL', 'armR', 'legL', 'legR'].forEach(function (nm) {
      var p = rigCanvas(); p.x.save(); rigClip(p.x, nm); lay(p.x, 'body'); lay(p.x, 'bodyCos');
      if (nm === 'torso' && av.acc === 'scarf') lay(p.x, 'acc');
      p.x.restore();
      parts[nm] = p.c;
    });
    if (L.hand) { var hn = rigCanvas(); lay(hn.x, 'hand'); parts.hand = hn.c; }
    var bk = rigCanvas(); lay(bk.x, 'back'); parts.back = bk.c;
    /* 머리 — 얼굴·머리카락(모자 가림)·모자·안경·장신구 */
    var hd = rigCanvas();
    hd.x.save(); rigClip(hd.x, 'head'); lay(hd.x, 'body'); hd.x.restore();
    var hatKeys = [];
    if (W.head && AV_HATCLIP['cos:' + W.head]) hatKeys.push('cos:' + W.head);
    if (av.acc && AV_HATCLIP['acc:' + av.acc]) hatKeys.push('acc:' + av.acc);
    hd.x.save(); avHairClip(hd.x, hatKeys); lay(hd.x, 'hair'); hd.x.restore();
    lay(hd.x, 'headCos'); lay(hd.x, 'face'); lay(hd.x, 'eyeCos');
    if (av.acc && av.acc !== 'none' && av.acc !== 'scarf') lay(hd.x, 'acc');
    parts.head = hd.c;
    rig.parts = parts; rig.ready = true;
    return rig;
  }
  /* 한 프레임 그리기 — pose: { x, y(위로 +), rot, sx, sy, torso, head, armL, armR, legL, legR } (라디안, 화면 시계방향 +) */
  function rigDraw(ctx, W, H, rig, pose) {
    if (!rig || !rig.ready) return false;
    pose = Object.assign({}, pose || {});
    /* 소품을 쥔 손이 인사·춤 동작을 맡으면 반대 손이 대신한다 */
    if (rig.lock.armR && !rig.lock.armL && (pose.armR || 0) < -0.9 && Math.abs(pose.armL || 0) < 0.6) { pose.armL = -pose.armR; }
    if (rig.lock.armL && !rig.lock.armR && (pose.armL || 0) > 0.9 && Math.abs(pose.armR || 0) < 0.6) { pose.armR = -pose.armL; }
    var F = AV_SPR.fixed, S = (H * 0.86) / F.hh, sw = (W * 0.98) / 700; if (sw < S) S = sw;
    var P = rig.parts;
    function part(nm, ang, piv) {
      var c = P[nm]; if (!c) return;
      piv = piv || RIG_PIV[nm];
      ctx.save();
      if (ang) { ctx.translate(piv[0], piv[1]); ctx.rotate(ang); ctx.translate(-piv[0], -piv[1]); }
      ctx.drawImage(c, 0, 0, RIG_FW, RIG_FH);
      ctx.restore();
    }
    ctx.save();
    ctx.translate(W / 2, H * 0.95);
    ctx.scale(S * (pose.sx || 1), S * (pose.sy || 1));
    if (pose.flip) ctx.scale(-1, 1);
    ctx.translate(-F.cx + (pose.x || 0), -F.feet - (pose.y || 0));
    if (rig.aura) avAuraSprite(ctx, rig.aura, false);
    /* 그림자 */
    ctx.fillStyle = 'rgba(18,24,36,.18)'; ctx.beginPath(); ctx.ellipse(F.cx - (pose.x || 0), F.feet - 6 + (pose.y || 0), 190 * (1 - Math.min(0.5, (pose.y || 0) / 400)), 34, 0, 0, Math.PI * 2); ctx.fill();
    /* 몸 전체 기울기(허리 기준) */
    var hip = RIG_PIV.torso;
    if (pose.rot) { ctx.translate(hip[0], hip[1]); ctx.rotate(pose.rot); ctx.translate(-hip[0], -hip[1]); }
    part('legL', pose.legL); part('legR', pose.legR);
    /* 몸통 위쪽(머리·팔)은 허리를 축으로 함께 기운다 */
    ctx.save();
    if (pose.torso) { ctx.translate(hip[0], hip[1]); ctx.rotate(pose.torso); ctx.translate(-hip[0], -hip[1]); }
    part('back', pose.back || 0, RIG_PIV.torso);
    part('torso', 0);
    part('head', pose.head);
    /* 팔은 머리보다 나중에 — 손을 머리 위로 들어도 팔이 보이게 */
    part('armL', rig.lock.armL ? 0 : pose.armL); part('armR', rig.lock.armR ? 0 : pose.armR);
    part('hand', 0, RIG_PIV.torso);
    ctx.restore();
    if (rig.aura) avAuraSprite(ctx, rig.aura, true);
    ctx.restore();
    return true;
  }
  /* 🎵 움직임 — t(초)로 자세를 만든다. 춤은 상점에서 사는 '춤 상품'의 id 와 같다 */
  var RIG_MOVES = {
    idle: function (t) { return { sy: 1 + Math.sin(t * 2) * 0.012, armL: 0.05 + Math.sin(t * 1.3) * 0.04, armR: -0.05 - Math.sin(t * 1.3) * 0.04, head: Math.sin(t * 0.8) * 0.04 }; },
    walk: function (t) { var s = Math.sin(t * 7); return { y: Math.abs(s) * 14, legL: s * 0.32, legR: -s * 0.32, armL: -s * 0.45, armR: -s * 0.45, torso: s * 0.03, head: -s * 0.03 }; },
    wave: function (t) { return { armR: -2.5 + Math.sin(t * 10) * 0.35, armL: 0.08, head: -0.1, torso: Math.sin(t * 10) * 0.02, y: Math.abs(Math.sin(t * 5)) * 6 }; },
    jump: function (t) { var k = (t % 1.1) / 1.1, up = Math.max(0, Math.sin(k * Math.PI * 1.25 - 0.2)); return { y: up * 120, sy: 1 + (up > 0.1 ? 0.04 : -0.06), armL: 2.4 * up, armR: -2.4 * up, legL: 0.15 * up, legR: -0.15 * up }; }
  };
  /* 🕺 춤 상품 — 코인 상점에서 사서 '추기'로 고르면, 3D 하늘섬 4층 건물 옥상에서 학생 캐릭터가 이 춤을 춘다.
     2026년 숏폼 유행(파라파라·캣댄스·포인트 안무 챌린지 등)에서 동작을 따 왔고, 곡·가수 이름은 쓰지 않는다. */
  function rigSm(x) { x = Math.max(0, Math.min(1, x)); return x * x * (3 - 2 * x); }
  function rigBeat(t, bpm) { return t * (bpm || 120) / 60; }
  var GNS_DANCES_LIST = [
    { id: 'groove', name: '기본 리듬', icon: '🎶', price: 0, rarity: 'common', ds: '무릎으로 리듬 타며 어깨 들썩 — 처음부터 가지고 있어요',
      pose: function (t) { var b = rigBeat(t, 110) * Math.PI * 2, s = Math.sin(b); return { y: Math.abs(Math.sin(b / 2)) * 16, torso: s * 0.05, head: -s * 0.05, armL: 0.25 + s * 0.15, armR: -0.25 + s * 0.15, legL: Math.max(0, s) * 0.08, legR: Math.min(0, s) * 0.08 }; } },
    { id: 'parapara', name: '파라파라', icon: '🙌', price: 280, rarity: 'rare', ds: '2026년 최고 유행 밈 — 박자마다 팔을 번갈아 뻗는 손 춤',
      pose: function (t) { var b = rigBeat(t, 128), k = b % 2, a = rigSm(k < 1 ? k * 3 : (k - 1) * 3), up = k < 1 ? a : 1 - a;
        var st = Math.sin(b * Math.PI); return { armR: -0.35 - up * 1.95, armL: 0.35 + (1 - up) * 1.95, head: (up - 0.5) * 0.14, torso: (0.5 - up) * 0.06, y: Math.abs(st) * 10, legL: Math.max(0, st) * 0.1, legR: Math.min(0, st) * 0.1 }; } },
    { id: 'catdance', name: '냥냥 캣댄스', icon: '🐱', price: 180, rarity: 'common', ds: '고양이 손을 머리 옆에 들고 냥냥 — 숏폼 캣댄스 밈',
      pose: function (t) { var b = rigBeat(t, 120) * Math.PI * 2, s = Math.sin(b); return { armL: 2.05 + Math.sin(b * 2) * 0.18, armR: -2.05 + Math.sin(b * 2 + 1) * 0.18, rot: s * 0.07, head: s * 0.1, y: Math.abs(s) * 8 }; } },
    { id: 'heart', name: '손하트 포인트', icon: '💗', price: 150, rarity: 'common', ds: '머리 위 큰 하트 → 가슴 앞 하트, 쉬운 포인트 안무',
      pose: function (t) { var b = rigBeat(t, 100), k = b % 4, up = k < 2 ? rigSm(k) : 1 - rigSm(k - 2); return { armL: 0.5 + up * 2.2, armR: -0.5 - up * 2.2, head: Math.sin(b * Math.PI) * 0.08, rot: (up - 0.5) * 0.06, y: up * 8 }; } },
    { id: 'shuffle', name: '셔플 스텝', icon: '👟', price: 320, rarity: 'rare', ds: '발을 번갈아 차며 미끄러지는 신나는 스텝',
      pose: function (t) { var b = rigBeat(t, 130) * Math.PI * 2, s = Math.sin(b), c = Math.cos(b); return { legL: Math.max(0, s) * 0.55, legR: Math.min(0, s) * 0.55, armL: 0.35 - s * 0.5, armR: -0.35 - s * 0.5, x: c * 30, y: Math.abs(s) * 18, torso: -s * 0.05 }; } },
    { id: 'robot', name: '로봇 춤', icon: '🤖', price: 260, rarity: 'rare', ds: '삐빅— 딱딱 끊어지는 로봇 동작',
      pose: function (t) { var q = Math.floor(t * 3) % 8, P = [[0.3, -0.3, 0, 0], [1.57, -0.3, 0.1, 0], [1.57, -1.57, 0.1, 0], [0.3, -1.57, -0.1, 0.05], [0.3, -0.3, 0, -0.05], [2.4, -2.4, 0, 0], [1.57, -1.57, -0.12, 0], [0.3, -0.3, 0.12, 0]][q];
        return { armL: P[0], armR: P[1], head: P[2], torso: P[3], y: (q % 2) * 6 }; } },
    { id: 'armwave', name: '팔 웨이브', icon: '🌊', price: 520, rarity: 'epic', ds: '양팔을 펼치고 물결이 어깨를 타고 넘어가는 웨이브',
      pose: function (t) { var b = rigBeat(t, 90) * Math.PI * 2; return { armL: 1.5 + Math.sin(b) * 0.35, armR: -1.5 + Math.sin(b - 1.6) * 0.35, head: Math.sin(b - 0.8) * 0.12, torso: Math.sin(b - 0.8) * 0.06, y: (Math.sin(b * 2) + 1) * 5 }; } },
    { id: 'floss', name: '플로스', icon: '🕺', price: 480, rarity: 'epic', ds: '팔은 한쪽으로, 엉덩이는 반대로 — 전 세계 어린이 인기 춤',
      pose: function (t) { var b = rigBeat(t, 140) * Math.PI * 2, s = Math.sin(b); return { armL: 0.45 + s * 0.6, armR: -0.45 + s * 0.6, rot: -s * 0.1, x: -s * 24, head: s * 0.05 }; } },
    { id: 'cheer', name: '응원단 치어', icon: '📣', price: 300, rarity: 'rare', ds: 'V자로 팔 뻗고 점프! 시험 통과 응원 세리머니',
      pose: function (t) { var k = (t % 1) , up = Math.max(0, Math.sin(k * Math.PI)); var v = Math.floor(t) % 2; return { y: up * 70, armL: v ? 2.5 : 1.2, armR: v ? -2.5 : -1.2, legL: up * 0.2, legR: -up * 0.2, head: v ? -0.06 : 0.06 }; } },
    { id: 'gise', name: '기세 막춤', icon: '🔥', price: 650, rarity: 'epic', ds: '흥만 있으면 된다 — 팔다리 아무렇게나 기세 좋게',
      pose: function (t) { var b = rigBeat(t, 150) * Math.PI * 2; return { armL: 1.2 + Math.sin(b * 1.3) * 1.1, armR: -1.2 + Math.sin(b * 0.9 + 2) * 1.1, legL: Math.max(0, Math.sin(b)) * 0.35, legR: Math.min(0, Math.sin(b + 1)) * 0.35, rot: Math.sin(b * 0.5) * 0.12, head: Math.sin(b * 1.7) * 0.15, y: Math.abs(Math.sin(b)) * 26 }; } },
    { id: 'spin', name: '빙글빙글 턴', icon: '🌀', price: 900, rarity: 'legendary', ds: '팔을 펼치고 제자리에서 빙그르르 한 바퀴',
      pose: function (t) { var k = (t % 2.4) / 2.4, ang = rigSm(Math.min(1, k * 1.6)) * Math.PI * 2, c = Math.cos(ang); return { sx: Math.max(0.12, Math.abs(c)), flip: c < 0, armL: 1.3 + (1 - Math.abs(c)) * 0.6, armR: -1.3 - (1 - Math.abs(c)) * 0.6, y: Math.sin(Math.min(1, k * 1.6) * Math.PI) * 30 }; } },
    { id: 'victory', name: '승리의 세리머니', icon: '🏆', price: 1500, rarity: 'mythic', ds: '점프 → 주먹 불끈 → 한 바퀴 돌고 브이! 단원 완공 기념 최종 세리머니',
      pose: function (t) { var k = t % 4;
        if (k < 1) { var u = Math.sin(k * Math.PI); return { y: u * 110, armL: 2.6 * u, armR: -2.6 * u, legL: 0.2 * u, legR: -0.2 * u }; }
        if (k < 2) { var p = Math.sin((k - 1) * Math.PI * 4); return { armR: -2.2 - p * 0.3, armL: 0.3, torso: -0.06, head: -0.08, y: Math.abs(p) * 10 }; }
        if (k < 3.2) { var a = rigSm((k - 2) / 1.2) * Math.PI * 2, c = Math.cos(a); return { sx: Math.max(0.12, Math.abs(c)), flip: c < 0, armL: 1.4, armR: -1.4 }; }
        return { armR: -2.7, armL: 0.25, head: -0.12, torso: -0.04 }; } }
  ];
  var GNS_DANCES = {}; GNS_DANCES_LIST.forEach(function (d) { GNS_DANCES[d.id] = d; });
  window.GNS_DANCES = GNS_DANCES;
  function danceOf(sid) {
    var r = record(sid) || {}; var d = isObj(r.dances) ? r.dances : {};
    var owned = { groove: true }; if (isObj(d.owned)) Object.keys(d.owned).forEach(function (k) { if (GNS_DANCES[k] && d.owned[k]) owned[k] = true; });
    var on = (typeof d.on === 'string' && owned[d.on]) ? d.on : 'groove';
    return { owned: owned, on: on };
  }
  function danceBuy(sid, id) {
    var d = GNS_DANCES[id]; if (!d) return { ok: false, reason: 'item' };
    if (!deviceAcademy()) return { ok: false, reason: 'device' };
    var r = record(sid); if (!r) return { ok: false, reason: 'student' };
    var cur = danceOf(sid);
    if (cur.owned[id]) return { ok: false, reason: 'owned' };
    if (r.coins < d.price) return { ok: false, reason: 'coins', need: d.price - r.coins };
    var next = Object.assign({}, r); next.coins = r.coins - d.price;
    var owned = Object.assign({}, cur.owned); owned[id] = true;
    next.dances = { owned: owned, on: id };          /* 사면 바로 그 춤을 춘다 */
    writeOf(sid, next, 'dance-buy');
    return { ok: true, coins: next.coins };
  }
  function danceSet(sid, id) {
    if (!deviceAcademy()) return false;
    var r = record(sid); if (!r) return false; var cur = danceOf(sid);
    if (!cur.owned[id]) return false;
    var next = Object.assign({}, r); next.dances = { owned: cur.owned, on: id }; writeOf(sid, next, 'dance-on'); return true;
  }
  function rigPose(name, t) {
    var f = RIG_MOVES[name] || (window.GNS_DANCES && window.GNS_DANCES[name] && window.GNS_DANCES[name].pose) || RIG_MOVES.idle;
    try { return f(t) || {}; } catch (e) { return {}; }
  }
  /* 예전 그림(도형) — 그림 파일을 못 받았을 때만 쓴다 */
  function avDrawLegacy(ctx, W, H, av, opt) {
    if (!ctx) return null;
    av = normAvatar(av); opt = opt || {};
    var S = Math.min(W / 114, H / 114);
    ctx.clearRect(0, 0, W, H);
    ctx.save();
    ctx.translate(W / 2, (H - 114 * S) / 2 + 12 * S);
    ctx.scale(S, S);
    ctx.lineJoin = 'round'; ctx.lineCap = 'round';
    var clothes = av.color, clothesD = avShade(av.color, 0.70), clothesL = avShade(av.color, 1.30);
    var skin = '#F8DCC0', skinD = '#E6B694';
    var hair = '#4A3229', hairD = '#33211C', hairL = '#7A5744';
    var cos = av.cos || [];
    var o = { hair: hair, hairD: hairD, hairL: hairL, clothes: clothes, clothesD: clothesD, clothesL: clothesL, skin: skin, skinD: skinD, av: av };
    var auraId = cosWornOf(cos, 'aura');
    var backId = cosWornOf(cos, 'back');
    var bodyId = cosWornOf(cos, 'body');
    var eyeId = cosWornOf(cos, 'eye');
    var headId = cosWornOf(cos, 'head');
    var handId = cosWornOf(cos, 'hand');

    /* 발밑 그림자 */
    ctx.fillStyle = 'rgba(18,24,36,.20)';
    avEll(ctx, 0, 96.6, 25, 5, 0); ctx.fill();
    /* 🧥 뒤겹 — 오라 · 날개 · 망토 */
    avAuraDraw(ctx, auraId);
    avBackDraw(ctx, backId);

    /* 다리 · 신발 */
    ctx.strokeStyle = clothesD; ctx.lineWidth = 10.4; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(-7.2, 71); ctx.lineTo(-7.9, 88); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(7.2, 71); ctx.lineTo(7.9, 88); ctx.stroke();
    ctx.fillStyle = '#2B2333';
    avEll(ctx, -8.4, 91.6, 8.2, 5, 0); ctx.fill();
    avEll(ctx, 8.4, 91.6, 8.2, 5, 0); ctx.fill();
    ctx.fillStyle = 'rgba(255,255,255,.22)';
    avEll(ctx, -8.4, 90.6, 6.4, 1.6, 0); ctx.fill();
    avEll(ctx, 8.4, 90.6, 6.4, 1.6, 0); ctx.fill();

    /* 팔 (몸 뒤) */
    ctx.strokeStyle = clothes; ctx.lineWidth = 8.6;
    ctx.beginPath(); ctx.moveTo(-12.6, 53); ctx.lineTo(-18.4, 71); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(12.6, 53); ctx.lineTo(18.4, 71); ctx.stroke();
    /* 소매 그늘 */
    ctx.strokeStyle = avRgba('#000000', .10); ctx.lineWidth = 2.4;
    ctx.beginPath(); ctx.moveTo(-13.4, 56); ctx.lineTo(-17.6, 69); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(13.4, 56); ctx.lineTo(17.6, 69); ctx.stroke();

    /* 몸통 */
    ctx.beginPath();
    ctx.moveTo(-13.6, 50.4);
    ctx.quadraticCurveTo(0, 46.4, 13.6, 50.4);
    ctx.lineTo(16.4, 70.4);
    ctx.quadraticCurveTo(0, 75.6, -16.4, 70.4);
    ctx.closePath();
    ctx.fillStyle = clothes; ctx.fill();
    ctx.strokeStyle = AV_OL; ctx.lineWidth = 1.7; ctx.stroke();
    /* 옷 결 · 명암 */
    ctx.strokeStyle = clothesL; ctx.lineWidth = 1.4;
    ctx.beginPath(); ctx.moveTo(-8.4, 52.4); ctx.quadraticCurveTo(0, 57.4, 8.4, 52.4); ctx.stroke();
    ctx.fillStyle = avRgba('#000000', .06);
    ctx.beginPath(); ctx.moveTo(6, 50); ctx.lineTo(16.4, 70.4); ctx.quadraticCurveTo(10, 73, 4, 72); ctx.closePath(); ctx.fill();
    /* 셔츠 카라 */
    ctx.beginPath(); ctx.moveTo(-7.4, 48.6); ctx.lineTo(0, 57.6); ctx.lineTo(7.4, 48.6);
    ctx.closePath(); ctx.fillStyle = '#F6F1E6'; ctx.fill();
    ctx.strokeStyle = AV_OL; ctx.lineWidth = 1.3; ctx.stroke();
    ctx.fillStyle = 'rgba(0,0,0,.06)';
    ctx.beginPath(); ctx.moveTo(0, 50.4); ctx.lineTo(0, 57.6); ctx.lineTo(7.4, 48.6); ctx.closePath(); ctx.fill();
    /* 벨트 */
    ctx.fillStyle = clothesD;
    avRR(ctx, -15.6, 66.6, 31.2, 5.8, 2.6); ctx.fill();
    ctx.fillStyle = '#F2C868'; ctx.strokeStyle = '#8A6520'; ctx.lineWidth = 1;
    avRR(ctx, -3.4, 66.2, 6.8, 6.6, 1.8); ctx.fill(); ctx.stroke();
    /* 🧥 의상 — 몸통 위(팔·손보다 먼저 그려 소매가 손을 덮지 않게) */
    avBodyDraw(ctx, bodyId);
    avBackFront(ctx, backId);
    /* 손 */
    ctx.fillStyle = skin; ctx.strokeStyle = AV_OL; ctx.lineWidth = 1.2;
    ctx.beginPath(); ctx.arc(-19, 73.4, 4.3, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.arc(19, 73.4, 4.3, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    ctx.fillStyle = 'rgba(255,255,255,.3)';
    ctx.beginPath(); ctx.arc(-20.2, 72, 1.5, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.arc(17.8, 72, 1.5, 0, Math.PI * 2); ctx.fill();
    /* 손에 든 소품 */
    avHandDraw(ctx, handId);

    /* 목 */
    ctx.fillStyle = skinD;
    ctx.fillRect(-4.6, 42.4, 9.2, 8);
    ctx.fillStyle = avRgba('#C98F6B', .35);
    avEll(ctx, 0, 45, 4.6, 2.2, 0); ctx.fill();
    /* 머리 뒤 머리카락 */
    avHairBack(ctx, av.hair, hair, hairD, hairL);
    /* 귀 */
    ctx.fillStyle = skin; ctx.strokeStyle = AV_OL; ctx.lineWidth = 1.3;
    ctx.beginPath(); ctx.arc(-19.2, 27.4, 4.3, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.arc(19.2, 27.4, 4.3, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    ctx.fillStyle = avRgba('#E8A98A', .55);
    avEll(ctx, -19.2, 27.4, 1.9, 2.6, 0); ctx.fill();
    avEll(ctx, 19.2, 27.4, 1.9, 2.6, 0); ctx.fill();
    /* 얼굴 */
    ctx.beginPath(); ctx.arc(0, 26, 19.2, 0, Math.PI * 2);
    ctx.fillStyle = avRG(ctx, -6, 18, 30, [[0, '#FFF0DF'], [0.55, skin], [1, '#EFC7A6']]);
    ctx.fill(); ctx.strokeStyle = AV_OL; ctx.lineWidth = 1.7; ctx.stroke();
    /* 턱 그늘 */
    ctx.fillStyle = 'rgba(224,170,130,.20)';
    avEll(ctx, 0, 40.6, 9, 3.2, 0); ctx.fill();

    avHairTop(ctx, av.hair, hair, hairD, hairL);
    avFace(ctx, skin, skinD, av.face);
    avEyeDraw(ctx, eyeId);
    avAcc(ctx, av.acc, av);
    avHeadDraw(ctx, headId, o);
    avAuraFront(ctx, auraId);

    ctx.restore();
    return av;
  }

  /* 이름표 미리보기용 짧은 이름 */
  function avLabel(v) {
    v = normAvatar(v);
    var out = [];
    AV_HAIRS.forEach(function (h) { if (h.id === v.hair) out.push(h.name); });
    AV_COLORS.forEach(function (c) { if (c.v.toLowerCase() === v.color.toLowerCase()) out.push(c.name); });
    AV_ACCS.forEach(function (a) { if (a.id === v.acc) out.push(a.name); });
    AV_FACES.forEach(function (f) { if (f.id === v.face && v.face !== AV_DEF.face) out.push(f.name); });
    return out.join(' · ');
  }

  /* ---------------------------------------------------- 고르개 UI (세 화면 공용) */
  var avCssDone = false;
  function avCss() {
    if (avCssDone || typeof document === 'undefined' || document.getElementById('gnsAvCss')) { avCssDone = true; return; }
    var css = document.createElement('style');
    css.id = 'gnsAvCss';
    css.textContent =
      '.gav{display:flex;gap:10px;align-items:flex-start;padding:9px;border-radius:12px;' +
      'background:rgba(128,128,128,.10);border:1px solid rgba(128,128,128,.26);color:inherit;font-family:inherit}' +
      '.gav-stage{flex:0 0 auto;width:84px;padding:3px 0 0}' +
      '.gav-cv{display:block;width:84px;height:112px;border-radius:9px;' +
      'background:radial-gradient(circle at 50% 30%,rgba(255,255,255,.14),rgba(128,128,128,.10))}' +
      '.gav-ctl{flex:1;min-width:0;display:flex;flex-direction:column;gap:5px}' +
      '.gav-row{display:flex;align-items:center;gap:5px;min-width:0}' +
      '.gav-lbl{flex:0 0 26px;font-size:9.5px;font-weight:800;opacity:.66;letter-spacing:.02em}' +
      '.gav-opts{display:flex;flex-wrap:wrap;gap:3px;min-width:0}' +
      '.gav-op{appearance:none;font:inherit;cursor:pointer;border-radius:7px;padding:3px 6px;font-size:9.5px;font-weight:800;' +
      'background:rgba(255,255,255,.06);border:1px solid rgba(128,128,128,.34);color:inherit;opacity:.86;line-height:1.25;transition:.14s}' +
      '.gav-op:hover{opacity:1;border-color:rgba(128,128,128,.62)}' +
      '.gav-op.on{opacity:1;background:rgba(242,200,104,.22);border-color:rgba(242,200,104,.86);box-shadow:0 0 0 1px rgba(242,200,104,.34)}' +
      '.gav-sw{appearance:none;width:15px;height:15px;border-radius:50%;border:2px solid rgba(255,255,255,.5);cursor:pointer;padding:0;' +
      'box-shadow:0 1px 3px rgba(0,0,0,.35);transition:.14s}' +
      '.gav-sw:hover{transform:scale(1.12)}' +
      '.gav-sw.on{border-color:#fff;box-shadow:0 0 0 2px rgba(242,200,104,.9)}' +
      '@media (max-width:460px){.gav{gap:8px;padding:8px}.gav-stage{width:64px}.gav-cv{width:64px;height:84px}.gav-lbl{flex-basis:22px;font-size:9px}}';
    (document.head || document.body).appendChild(css);
    avCssDone = true;
  }

  /* el 안에 미리보기 + 머리·표정·옷·소품 고르개를 그린다.
     picker = GNS_AVATAR.picker(el, 초기값, function(av){…})  → {get, set, draw} */
  /* 🧊 3D 학생 모델 불러오기 — 캐릭터는 이제 3D 로만 보여 준다(2026-12-19) */
  var AV3D_BASE = (function () { try { var sc = document.currentScript && document.currentScript.src; return sc ? sc.replace(/[^\/]*$/, '') : ''; } catch (e) { return ''; } })();
  var av3dWait = null;
  function load3d(cb) {
    if (typeof window === 'undefined' || typeof document === 'undefined') return cb(false);
    if (window.THREE && window.GNS_HERO3D && window.GNS_HERO3D.studentViewer) return cb(true);
    if (av3dWait) { av3dWait.push(cb); return; }
    av3dWait = [cb];
    var fin = function (ok) { var w = av3dWait || []; av3dWait = null; w.forEach(function (f) { try { f(ok); } catch (e) { } }); };
    function ld(src, next) { var sc = document.createElement('script'); sc.src = AV3D_BASE + src; sc.onload = next; sc.onerror = function () { fin(false); }; document.head.appendChild(sc); }
    var go = function () { if (window.GNS_HERO3D && window.GNS_HERO3D.studentViewer) return fin(true); ld('gns-hero3d.js?v=29', function () { fin(!!(window.GNS_HERO3D && window.GNS_HERO3D.studentViewer)); }); };
    if (window.THREE) go(); else ld('vendor/three-r128.min.js', go);
  }
  function avPicker(el, initial, onChange) {
    if (!el || typeof document === 'undefined') return null;
    avCss();
    var cur = normAvatar(initial);
    var dpr = Math.min(2, (window.devicePixelRatio || 1));
    var CW = 84, CH = 112;
    el.innerHTML =
      '<div class="gav">' +
      '<div class="gav-stage"><canvas class="gav-cv" width="' + Math.round(CW * dpr) + '" height="' + Math.round(CH * dpr) + '" role="img" aria-label="내 캐릭터 미리보기"></canvas></div>' +
      '<div class="gav-ctl">' +
        '<div class="gav-row"><span class="gav-lbl">주인공</span><div class="gav-opts" data-g="model">' +
          AV_MODELS.map(function (m) { return '<button type="button" class="gav-op" data-g="model" data-v="' + m.id + '" title="' + m.sub + '">' + m.name + ' <small style="opacity:.7">' + m.sub + '</small></button>'; }).join('') +
        '</div></div>' +
        '<div class="gav-row"><span class="gav-lbl">머리</span><div class="gav-opts" data-g="hair">' +
          AV_HAIRS.map(function (h) { return '<button type="button" class="gav-op" data-g="hair" data-v="' + h.id + '">' + h.name + '</button>'; }).join('') +
        '</div></div>' +
        '<div class="gav-row"><span class="gav-lbl">표정</span><div class="gav-opts" data-g="face">' +
          AV_FACES.map(function (f) { return '<button type="button" class="gav-op" data-g="face" data-v="' + f.id + '">' + f.name + '</button>'; }).join('') +
        '</div></div>' +
        '<div class="gav-row"><span class="gav-lbl">옷 색</span><div class="gav-opts" data-g="color">' +
          AV_COLORS.map(function (c) { return '<button type="button" class="gav-sw" data-g="color" data-v="' + c.v + '" title="' + c.name + '" aria-label="옷 색 ' + c.name + '" style="background:' + c.v + '"></button>'; }).join('') +
        '</div></div>' +
        '<div class="gav-row"><span class="gav-lbl">소품</span><div class="gav-opts" data-g="acc">' +
          AV_ACCS.map(function (a) { return '<button type="button" class="gav-op" data-g="acc" data-v="' + a.id + '">' + a.name + '</button>'; }).join('') +
        '</div></div>' +
      '</div></div>';
    var cv = el.querySelector('.gav-cv');
    var ctx = cv ? cv.getContext('2d') : null;
    function paint() {
      if (ctx) { ctx.save(); ctx.scale(cv.width / CW, cv.height / CH); drawAvatar(ctx, CW, CH, cur); ctx.restore(); }
      el.querySelectorAll('[data-g][data-v]').forEach(function (b) {
        var g = b.getAttribute('data-g'), v = b.getAttribute('data-v');
        b.classList.toggle('on', g === 'color' ? String(cur.color).toLowerCase() === String(v).toLowerCase() : cur[g] === v);
      });
    }
    el.addEventListener('click', function (e) {
      var b = e.target.closest ? e.target.closest('[data-g][data-v]') : null;
      if (!b || !el.contains(b)) return;
      e.preventDefault();
      var g = b.getAttribute('data-g'), v = b.getAttribute('data-v');
      if (g === 'model') {
        /* 주인공을 고르면 그 주인공의 기본 머리로 맞춘다 (그림 미리보기도 같은 성별로) */
        var md = null; AV_MODELS.forEach(function (m) { if (m.id === v) md = m; });
        cur = normAvatar(Object.assign({}, cur, { model: v }, md ? { hair: md.hair } : {}));
      } else if (g === 'hair' || g === 'acc' || g === 'color' || g === 'face') cur = normAvatar(Object.assign({}, cur, { [g]: v }));
      paint();
      if (onChange) { try { onChange(Object.assign({}, cur)); } catch (err) { } }
    });
    paint();
    /* 미리보기는 3D 학생 모델 — 머리·표정·옷 색을 고르면 바로 갈아입는다 */
    if (cv) load3d(function (ok) {
      if (!ok || !cv.parentNode) return;
      var c3 = document.createElement('canvas'); c3.className = 'gav-cv'; c3.style.cssText = 'width:' + CW + 'px;height:' + CH + 'px';
      c3.setAttribute('role', 'img'); c3.setAttribute('aria-label', '내 3D 캐릭터 미리보기');
      var v = window.GNS_HERO3D.studentViewer(c3, { av: function () { return cur; }, sid: function () { return ''; }, dist: 6.4, ty: 1.15 });
      if (v) { cv.parentNode.replaceChild(c3, cv); ctx = null; }
    });
    return {
      el: el,
      get: function () { return Object.assign({}, cur); },
      set: function (v) { cur = normAvatar(v); paint(); },
      draw: paint
    };
  }

  /* 🏫 학원 기기 — 코인 상점의 구매·착용은 학원 컴퓨터·패드에서만 (2026-12-25)
     · 원장님이 그 기기에서 PIN 으로 한 번 등록하면 localStorage 에 표시가 남는다.
     · 학생 앱(GNSStudent)이나 학생 로그인 세션이 있는 기기는 개인 기기로 보고 등록돼 있어도 막는다.
     · 화면 쪽 잠금이라 기기를 조작하면 뚫을 수 있다 — 학생 휴대폰에서 실수·몰래 구매를 막는 용도 */
  var DEVICE_KEY = 'gns-academy-device-v1';
  function devicePersonal() {
    try { if (/GNSStudent/.test(navigator.userAgent || '')) return true; } catch (e) { }
    var ss = null; try { ss = JSON.parse(localStorage.getItem('gns-web-session-v1') || 'null'); } catch (e) { ss = null; }
    return !!(ss && ss.token && ss.sid && !(ss.expiresAt && +ss.expiresAt <= Date.now()));
  }
  function deviceInfo() {
    var d = null; try { d = JSON.parse(localStorage.getItem(DEVICE_KEY) || 'null'); } catch (e) { d = null; }
    return isObj(d) && d.on ? { on: true, name: String(d.name || ''), at: +d.at || 0 } : { on: false, name: '', at: 0 };
  }
  function deviceAcademy() { return !devicePersonal() && deviceInfo().on; }
  function deviceSet(on, name) {
    try {
      if (on) localStorage.setItem(DEVICE_KEY, JSON.stringify({ on: true, name: String(name || '').slice(0, 20), at: Date.now() }));
      else localStorage.removeItem(DEVICE_KEY);
    } catch (e) { return false; }
    try { document.dispatchEvent(new CustomEvent('gns:device-change', { detail: deviceInfo() })); } catch (e) { }
    return true;
  }

  function stuAvatar(id) {
    var s = findStudent(id);
    return normAvatar(s && s.avatar ? s.avatar : null);
  }
  /* 학생의 캐릭터를 저장한다 — 명부의 다른 항목은 건드리지 않는다 */
  function stuSetAvatar(id, av) {
    var sid = String(id == null ? '' : id); if (!sid) return null;
    var d = stuRawDoc(), hit = null;
    d.students.forEach(function (s) { if (s && String(s.id) === sid) hit = s; });
    if (!hit) return null;
    hit.avatar = normAvatar(av);
    stuSaveRaw(d);
    try { document.dispatchEvent(new CustomEvent('gns:avatar-change', { detail: { id: sid, avatar: hit.avatar } })); } catch (e) { }
    return hit.avatar;
  }

  /* ── 옷장 API — 구매(코인 차감) · 보유 · 다부위 착용/해제 ───────────── */
  function cosOwnedMap(sid) {
    var r = record(sid);
    var o = (r && r.cosmetics && isObj(r.cosmetics.owned)) ? r.cosmetics.owned : null;
    return o ? Object.assign({}, o) : {};
  }
  function cosBuy(sid, id) {
    var item = cosItem(id);
    if (!item) return { ok: false, reason: 'item' };
    if (!deviceAcademy()) return { ok: false, reason: 'device', item: item };
    var r = record(sid);
    if (!r) return { ok: false, reason: 'student' };
    if (r.cosmetics && r.cosmetics.owned && r.cosmetics.owned[id]) return { ok: false, reason: 'owned', item: item };
    if (r.coins < item.price) return { ok: false, reason: 'coins', item: item, need: item.price - r.coins };
    var next = Object.assign({}, r);
    next.coins = r.coins - item.price;
    var owned = Object.assign({}, r.cosmetics && r.cosmetics.owned ? r.cosmetics.owned : {});
    owned[id] = true;
    next.cosmetics = { owned: owned };
    writeOf(sid, next);
    return { ok: true, item: item, coins: next.coins, owned: owned };
  }
  /* 같은 부위만 교체 — head·eye·body·back·hand·aura 는 겹쳐 입는다 */
  function cosWear(sid, id, on) {
    if (!deviceAcademy()) return null;
    var av = stuAvatar(sid);
    var list = normCosList(av.cos);
    var item = cosItem(id);
    var i = list.indexOf(id);
    if (on === false) { if (i >= 0) list.splice(i, 1); }
    else if (item) {
      list = list.filter(function (x) { var it = cosItem(x); return !it || it.slot !== item.slot; });
      list.push(id);
    }
    var saved = stuSetAvatar(sid, Object.assign({}, av, { cos: list }));
    try { document.dispatchEvent(new CustomEvent('gns:avatar-change', { detail: { id: sid } })); } catch (e) { }
    return (saved || av).cos || [];
  }
  /* 여러 벌을 한 번에 갈아입기 (추천 세트 · 미리보기 저장) */
  function cosWearList(sid, ids) {
    var av = stuAvatar(sid);
    var saved = stuSetAvatar(sid, Object.assign({}, av, { cos: normCosList(ids) }));
    try { document.dispatchEvent(new CustomEvent('gns:avatar-change', { detail: { id: sid } })); } catch (e) { }
    return (saved || av).cos || [];
  }

  window.__AVV = 'v9-sd';
  window.GNS_DEVICE = { isAcademy: deviceAcademy, isPersonal: devicePersonal, info: deviceInfo, set: deviceSet };
  window.GNS_AVATAR = {
    DEF: AV_DEF, MODELS: AV_MODELS.map(function (m) { return Object.assign({}, m); }),
    HAIRS: AV_HAIRS.slice(), FACES: AV_FACES.slice(), COLORS: AV_COLORS.slice(), ACCS: AV_ACCS.slice(),
    COSMETICS: AV_COS.map(function (c) { return Object.assign({}, c); }),
    SLOTS: AV_SLOTS.slice(),
    RARITY: AV_RARITY, RARITY_ORDER: AV_RARITY_ORDER,
    SETS: AV_SETS.map(function (s) { return Object.assign({}, s, { items: s.items.slice() }); }),
    cosmeticItem: cosItem, slotOf: cosSlot, wornOf: cosWornOf,
    norm: normAvatar, draw: drawAvatar, label: avLabel, picker: avPicker, load3d: load3d,
    /* 🕺 움직이는 학생 캐릭터 */
    rig: rigBuild, rigDraw: rigDraw, pose: rigPose, MOVES: RIG_MOVES,
    DANCES: GNS_DANCES_LIST, danceOf: function (sid) { return danceOf(sid == null ? activeId() : sid); },
    buyDance: function (id, sid) { return danceBuy(sid == null ? activeId() : sid, id); },
    setDance: function (id, sid) { return danceSet(sid == null ? activeId() : sid, id); },
    of: stuAvatar, set: stuSetAvatar,
    canvas: function (av, w, h) {
      w = w || 264; h = h || 352;
      var c = document.createElement('canvas'); c.width = w; c.height = h;
      drawAvatar(c.getContext('2d'), w, h, av);
      return c;
    }
  };

  /* =====================================================================
     💾 내 PC 저장 폴더 · 📦 전체 백업 (원장님 PC 크롬·엣지)
       · showDirectoryPicker 로 폴더를 한 번 연결해 두면, 시험 확정 때 시험지 사진과
         전체 백업 JSON 이 그 폴더에 파일로 바로 저장된다 (브라우저가 못 하면 다운로드).
       · 폴더 핸들은 IndexedDB(gns-pc-v1)에 보관해 다음에도 다시 연결하지 않는다.
       · 백업 JSON = 학생 명부 · 진도 · 시험기록 · 코인 · 상점 주문 · 펫 · 옷장 · 게임 진행.
     ===================================================================== */
  var PC_DB = 'gns-pc-v1';
  var PC_STORE = 'handles';
  var PC_DIR = 'dir';
  var BACKUP_KEYS = [
    'gns-students-v1', 'gns_shared_by_student_v1', 'gns_shared_v1', 'gns-exams-v1',
    'gns-shop-v1', 'gns-coins-v1', 'gns-report-v1', 'gns-pet-proto-v1', 'gns_stage_v1',
    'gns-math-map-progress-v2', 'gns-city-quality-v1', 'gns-world-combat-v1',
    'gns-world-unlock-v1', 'gns-exam-unit-v1', 'gns_def_v1', 'gns-coin-logs-v1'
  ];
  var BACKUP_SECRET_KEYS = ['gns-exam-settings-v1', 'gns-cloud-v1'];

  function idbOpen(name, store) {
    return new Promise(function (resolve, reject) {
      if (typeof indexedDB === 'undefined') { reject(new Error('IndexedDB 없음')); return; }
      var req = indexedDB.open(name, 1);
      req.onupgradeneeded = function () {
        var db = req.result;
        if (!db.objectStoreNames.contains(store)) db.createObjectStore(store);
      };
      req.onsuccess = function () { resolve(req.result); };
      req.onerror = function () { reject(req.error || new Error('IndexedDB 열기 실패')); };
    });
  }
  function idbRun(name, store, mode, fn) {
    return idbOpen(name, store).then(function (db) {
      return new Promise(function (resolve, reject) {
        var tx = db.transaction(store, mode);
        var os = tx.objectStore(store);
        var out;
        try { out = fn(os); } catch (e) { reject(e); return; }
        tx.oncomplete = function () { resolve(out && out.result !== undefined ? out.result : out); };
        tx.onerror = function () { reject(tx.error); };
        tx.onabort = function () { reject(tx.error || new Error('aborted')); };
      });
    });
  }
  function pcSupported() { return typeof window !== 'undefined' && typeof window.showDirectoryPicker === 'function'; }
  function pcGetHandle() {
    if (!idbOpen) return Promise.resolve(null);
    return idbRun(PC_DB, PC_STORE, 'readonly', function (os) { return os.get(PC_DIR); })
      .then(function (h) { return h || null; }, function () { return null; });
  }
  function pcSetHandle(h) {
    return idbRun(PC_DB, PC_STORE, 'readwrite', function (os) { os.put(h, PC_DIR); return true; })
      .then(function () { return true; }, function () { return false; });
  }
  function pcClearHandle() {
    return idbRun(PC_DB, PC_STORE, 'readwrite', function (os) { os.delete(PC_DIR); return true; })
      .then(function () { return true; }, function () { return false; });
  }
  function pcPerm(h) {
    if (!h || !h.queryPermission) return Promise.resolve('unknown');
    var opt = { mode: 'readwrite' };
    return h.queryPermission(opt).then(function (s) { return s; }, function () { return 'unknown'; });
  }
  function pcEnsure(interactive) {
    return pcGetHandle().then(function (h) {
      if (!h) return null;
      return pcPerm(h).then(function (s) {
        if (s === 'granted') return h;
        if (!interactive || !h.requestPermission) return null;
        return h.requestPermission({ mode: 'readwrite' }).then(function (r) { return r === 'granted' ? h : null; }, function () { return null; });
      });
    });
  }
  function pcPick() {
    if (!pcSupported()) return Promise.resolve({ ok: false, reason: 'unsupported' });
    return window.showDirectoryPicker({ id: 'gns-pc', mode: 'readwrite' }).then(function (h) {
      return pcSetHandle(h).then(function () {
        return { ok: true, name: h.name || '내 폴더' };
      });
    }, function (e) {
      return { ok: false, reason: (e && e.name === 'AbortError') ? 'cancel' : 'error', error: String((e && e.message) || e) };
    });
  }
  function pcSafeName(s) {
    return String(s == null ? '' : s).replace(/[\\/:*?"<>|\n\r\t]+/g, '_').replace(/\s+/g, ' ').trim().slice(0, 120) || 'gns';
  }
  function downloadBlob(name, data, mime) {
    try {
      var blob = (data instanceof Blob) ? data : new Blob([data], { type: mime || 'application/octet-stream' });
      var url = URL.createObjectURL(blob);
      var a = document.createElement('a');
      a.href = url; a.download = name;
      document.body.appendChild(a); a.click();
      setTimeout(function () { try { document.body.removeChild(a); URL.revokeObjectURL(url); } catch (e) { } }, 1500);
      return { ok: true, how: 'download', name: name };
    } catch (e) { return { ok: false, error: String((e && e.message) || e) }; }
  }
  /* 폴더에 쓰기 — 폴더가 없거나 권한이 없으면 다운로드로 대신한다 */
  function pcWrite(name, data, mime) {
    var safe = pcSafeName(name);
    return pcEnsure(false).then(function (h) {
      if (!h) return downloadBlob(safe, data, mime);
      var blob = (data instanceof Blob) ? data : new Blob([data], { type: mime || 'application/octet-stream' });
      return h.getFileHandle(safe, { create: true }).then(function (fh) {
        return fh.createWritable().then(function (w) {
          return w.write(blob).then(function () { return w.close(); });
        });
      }).then(function () {
        return { ok: true, how: 'folder', name: safe, dir: h.name || '' };
      }, function (e) {
        return downloadBlob(safe, data, mime);
      });
    });
  }
  function dataUrlToBlob(dataUrl) {
    try {
      var s = String(dataUrl || ''), i = s.indexOf(',');
      var head = s.slice(0, i), body = s.slice(i + 1);
      var mime = (/data:([^;,]+)/.exec(head) || [])[1] || 'image/jpeg';
      var bin = atob(body), arr = new Uint8Array(bin.length);
      for (var k = 0; k < bin.length; k++) arr[k] = bin.charCodeAt(k);
      return new Blob([arr], { type: mime });
    } catch (e) { return null; }
  }
  function stampNow(d) {
    d = d || new Date();
    var p = function (x) { return (x < 10 ? '0' : '') + x; };
    return d.getFullYear() + '-' + p(d.getMonth() + 1) + '-' + p(d.getDate()) + '_' + p(d.getHours()) + p(d.getMinutes());
  }
  function backupDoc(opts) {
    opts = opts || {};
    var data = {}, keys = BACKUP_KEYS.slice();
    if (opts.secrets) keys = keys.concat(BACKUP_SECRET_KEYS);
    keys.forEach(function (k) {
      var raw = lsGet(k);
      if (raw == null) return;
      try { data[k] = JSON.parse(raw); } catch (e) { data[k] = raw; }
    });
    /* 펫 아지트 방처럼 학생별로 붙는 키도 함께 */
    try {
      for (var i = 0; i < localStorage.length; i++) {
        var key = localStorage.key(i);
        if (!key || BACKUP_KEYS.indexOf(key) >= 0) continue;
        if (key.indexOf('gns-pet-proto-v1::') !== 0 && key.indexOf('gns-room') !== 0) continue;
        var rv = lsGet(key);
        if (rv == null) continue;
        try { data[key] = JSON.parse(rv); } catch (e) { data[key] = rv; }
      }
    } catch (e) { }
    return {
      app: 'GNS 영어수학 · 전체 통합 백업', version: 1,
      exportedAt: new Date().toISOString(),
      students: studentList().length, keys: Object.keys(data), data: data
    };
  }
  function backupAll(opts) {
    var doc = backupDoc(opts);
    var txt = JSON.stringify(doc, null, 1);
    return pcWrite('GNS_전체백업_' + stampNow() + '.json', txt, 'application/json').then(function (r) {
      return Object.assign({}, r, { keys: doc.keys.length, bytes: txt.length });
    });
  }
  function restoreBackup(obj, opts) {
    opts = opts || {};
    var data = (obj && obj.data) ? obj.data : (obj && typeof obj === 'object' ? obj : null);
    if (!data || typeof data !== 'object') return { ok: false, reason: 'format' };
    var allowed = BACKUP_KEYS.concat(BACKUP_SECRET_KEYS);
    var n = 0;
    Object.keys(data).forEach(function (k) {
      if (allowed.indexOf(k) < 0 && k.indexOf('gns-pet-proto-v1::') !== 0) return;
      if (!opts.overwrite) return;
      var v = data[k];
      lsSet(k, typeof v === 'string' ? v : JSON.stringify(v));
      n++;
    });
    /* 지금 창의 메모리 사본도 다시 읽도록 알린다 */
    try { window.dispatchEvent(new CustomEvent('gns:backup-restored', { detail: { keys: n } })); } catch (e) { }
    boxCache = { raw: null, box: null };
    emit();
    return { ok: true, keys: n };
  }
  /* 시험지 사진 저장 파일 이름 — 학생이름_단원_단계_날짜.jpg */
  function examPhotoName(o) {
    o = o || {};
    var d = new Date(o.at || Date.now());
    var p = function (x) { return (x < 10 ? '0' : '') + x; };
    var date = d.getFullYear() + '-' + p(d.getMonth() + 1) + '-' + p(d.getDate());
    return pcSafeName([o.student, o.unit, o.stage, date].filter(Boolean).join('_')) + (o.slot === 2 ? '_2쪽' : '') + '.jpg';
  }
  function saveExamPhoto(name, dataUrl) {
    var blob = dataUrlToBlob(dataUrl);
    if (!blob) return Promise.resolve({ ok: false, reason: 'data' });
    return pcWrite(name, blob, blob.type || 'image/jpeg');
  }
  function pcStatus() {
    return pcGetHandle().then(function (h) {
      if (!h) return { supported: pcSupported(), connected: false, name: '' };
      return pcPerm(h).then(function (s) {
        return { supported: pcSupported(), connected: s === 'granted', permission: s, name: h.name || '' };
      });
    });
  }
  function pcCss() {
    if (typeof document === 'undefined' || document.getElementById('gnsPcCss')) return;
    var css = document.createElement('style');
    css.id = 'gnsPcCss';
    css.textContent =
      '.gnpc{display:flex;flex-direction:column;gap:7px;margin-top:8px}' +
      '.gnpc-row{display:flex;gap:6px;flex-wrap:wrap;align-items:center}' +
      '.gnpc-st{font-size:11px;font-weight:800;padding:4px 9px;border-radius:999px;background:rgba(128,128,128,.16);border:1px solid rgba(128,128,128,.3)}' +
      '.gnpc-st.on{color:#0E7A4F;background:rgba(14,164,122,.14);border-color:rgba(14,164,122,.45)}' +
      '.gnpc-note{font-size:10.5px;line-height:1.5;opacity:.72;font-weight:600;margin:0}';
    document.head.appendChild(css);
  }
  /* 설정 화면에 붙는 💾 PC 폴더 · 📦 백업 블록 */
  function mountPcBlock(box, opts) {
    if (!box) return null;
    opts = opts || {};
    pcCss();
    box.innerHTML =
      '<div class="gnpc">' +
      '<div class="gnpc-row"><span class="gnpc-st" id="gnpcSt">확인 중…</span>' +
      '<button class="btn btn-ghost" type="button" id="gnpcPick">💾 내 PC 저장 폴더 연결</button>' +
      (pcSupported() ? '' : '<span class="gnpc-st">이 브라우저는 폴더 연결 미지원 → 다운로드로 저장</span>') +
      '</div>' +
      '<div class="gnpc-row">' +
      '<button class="btn btn-ghost" type="button" id="gnpcBackup">📦 전체 백업 JSON 저장</button>' +
      '<button class="btn btn-ghost" type="button" id="gnpcRestore">📤 백업 복원</button>' +
      '<input type="file" id="gnpcFile" accept=".json,application/json" hidden>' +
      '</div>' +
      '<p class="gnpc-note">폴더를 연결해 두면 <b>시험 확정 때 시험지 사진</b>(학생이름_단원_단계_날짜.jpg)과 <b>전체 백업 JSON</b>(명부·진도·시험기록·코인·상점주문·펫·옷장)이 그 폴더에 파일로 바로 저장됩니다. 연결하지 않으면 다운로드 폴더로 내려받습니다.</p>' +
      '</div>';
    var st = box.querySelector('#gnpcSt');
    function paint() {
      pcStatus().then(function (s) {
        if (!st) return;
        st.className = 'gnpc-st' + (s.connected ? ' on' : '');
        st.textContent = s.connected ? ('폴더 연결됨 · ' + s.name) : (s.supported ? '폴더 연결 안 됨 · 다운로드로 저장' : '폴더 미지원 · 다운로드로 저장');
      });
    }
    paint();
    var pick = box.querySelector('#gnpcPick');
    if (pick) pick.addEventListener('click', function () {
      if (!pcSupported()) { if (opts.toast) opts.toast('이 브라우저는 폴더 연결을 지원하지 않아 다운로드 폴더로 저장합니다'); return; }
      pcPick().then(function (r) {
        if (r.ok) { if (opts.toast) opts.toast('💾 ' + r.name + ' 폴더에 저장합니다'); paint(); }
        else if (r.reason !== 'cancel' && opts.toast) opts.toast('폴더를 연결하지 못했습니다 · ' + (r.error || r.reason));
      });
    });
    var bk = box.querySelector('#gnpcBackup');
    if (bk) bk.addEventListener('click', function () {
      bk.disabled = true;
      backupAll().then(function (r) {
        bk.disabled = false;
        if (opts.toast) opts.toast(r.ok
          ? (r.how === 'folder' ? '📦 백업 저장 완료 · ' + r.name : '📦 백업 파일을 다운로드 폴더로 내려받았습니다')
          : '백업하지 못했습니다 · ' + (r.error || ''));
        paint();
      });
    });
    var rs = box.querySelector('#gnpcRestore'), fl = box.querySelector('#gnpcFile');
    if (rs && fl) {
      rs.addEventListener('click', function () { fl.click(); });
      fl.addEventListener('change', function () {
        var f = fl.files && fl.files[0];
        fl.value = '';
        if (!f) return;
        f.text().then(function (t) {
          var obj = null;
          try { obj = JSON.parse(t); } catch (e) { obj = null; }
          if (!obj) { if (opts.toast) opts.toast('백업 파일을 읽지 못했습니다 (JSON 아님)'); return; }
          var cnt = (obj.data ? Object.keys(obj.data).length : Object.keys(obj).length);
          if (typeof confirm === 'function' && !confirm('백업 파일의 자료 ' + cnt + '종으로 이 기기의 자료를 바꿀까요?\n지금 자료는 덮어써집니다.')) return;
          var r = restoreBackup(obj, { overwrite: true });
          if (opts.toast) opts.toast(r.ok ? '📤 복원 완료 · ' + r.keys + '종 · 화면을 새로고침합니다' : '복원하지 못했습니다');
          if (r.ok) setTimeout(function () { try { location.reload(); } catch (e) { } }, 900);
        });
      });
    }
    return { paint: paint };
  }

  /* ----------------------------------------------------------- 내보내기 */
  window.GNS_WALLET = {
    KEY: KEY, LEGACY_KEY: LEGACY, STUDENT_KEY: STU, ACTIVE_KEY: ACTIVE,
    STARTER: STARTER.slice(),
    activeId: activeId, setActive: setActive, students: studentList, activeStudent: activeStudent,
    state: state, write: write, record: record, stateOf: record, writeOf: writeOf, exists: exists,
    defGet: defGet, defSet: defSet,
    repOf: repOf, setRep: setRep,
    roomRead: roomRead, roomWrite: roomWrite, roomClear: roomClear,
    defaultState: defaultState, norm: norm,
    on: on, emit: emit,
    cloudConfigured: cloudConfigured, cloudSync: cloudSync, cloudDoc: cloudDoc,
    cloudSig: cloudSig, cloudStatus: function () { return { state: cb.state, msg: cb.msg }; },
    mountSwitcher: mountSwitcher, repaintSwitcher: repaintSwitcher,
    avatarOf: stuAvatar, setAvatar: stuSetAvatar,
    /* 🧥 옷장 — 코인 상점에서 사고, 착용하면 3D 산책·미리보기에 바로 반영 */
    cosmeticsOf: function (sid) { return cosOwnedMap(sid == null ? activeId() : sid); },
    buyCosmetic: function (id, sid) { return cosBuy(sid == null ? activeId() : sid, id); },
    wearCosmetic: function (id, on, sid) { return cosWear(sid == null ? activeId() : sid, id, on !== false); },
    cosmeticItem: cosItem,
    /* 🪙 코인 감사 로그 (최근 20건) */
    coinLogs: coinLogs, logCoin: coinLogAdd,
    admin: ADMIN, lock: ADMIN
  };

  /* 💾 내 PC 저장 폴더 · 📦 전체 백업 — 모든 화면에서 같은 API */
  window.GNS_PC = {
    supported: pcSupported,
    status: pcStatus, pick: pcPick, clear: pcClearHandle,
    write: pcWrite, download: downloadBlob, photoName: examPhotoName, savePhoto: saveExamPhoto,
    backupDoc: backupDoc, backup: backupAll, restore: restoreBackup,
    mount: mountPcBlock
  };
  window.GNS_HASH = fnv1a;
  window.__GNS_BUILD__ = '2026.12.08-desk2';

  /* 시작 */
  try { ensure(); } catch (e) { }
  try {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { mountSwitcher(); cloudStart(); });
    else { mountSwitcher(); cloudStart(); }
  } catch (e) { }
})();
