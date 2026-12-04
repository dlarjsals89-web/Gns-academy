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
  var CLOUD_EVERY = 30000;                  /* 살아 있는 탭에서 서버 확인 주기 */
  var STARTER = ['gauss', 'pythagoras', 'newton', 'euclid', 'pascal', 'ada'];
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
      pet: { species: 'fox', lv: 1, name: '여우', icon: '🦊' },
      wins: 0, pvpWins: 0, battleClears: 0, defenseWave: 0, coopClears: 0,
      owned: {}, def: defaultDef(), updated: 0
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
      });
    }
    STARTER.forEach(function (id) { if (!o[id]) o[id] = { lv: 1, star: 1 }; });
    return o;
  }
  function norm(raw) {
    var s = Object.assign(defaultState(), isObj(raw) ? raw : {});
    ['coins', 'xp', 'wins', 'pvpWins', 'battleClears', 'defenseWave', 'coopClears'].forEach(function (k) {
      s[k] = Math.max(0, num(s[k], 0));
    });
    s.owned = normOwned(s.owned);
    var p = isObj(s.pet) ? s.pet : {};
    s.pet = {
      species: (p.species === 'dragon' || p.species === 'owl') ? p.species : 'fox',
      lv: clamp(num(p.lv, 1), 1, 4),
      name: String(p.name || ({ fox: '여우', dragon: '드래곤', owl: '부엉이' })[p.species === 'dragon' || p.species === 'owl' ? p.species : 'fox']),
      icon: String(p.icon || ({ fox: '🦊', dragon: '🐉', owl: '🦉' })[p.species === 'dragon' || p.species === 'owl' ? p.species : 'fox']),
      coinPct: (typeof p.coinPct === 'number') ? p.coinPct : undefined
    };
    if (s.pet.coinPct === undefined) delete s.pet.coinPct;
    s.def = normDef(s.def);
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
    lsSet(KEY, raw);
    boxCache = { raw: raw, box: b };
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
  function write(s) {
    var b = ensure(), aid = activeId();
    var rec = norm(Object.assign({}, s));
    rec.updated = Date.now();
    b.byStudent[aid] = rec;
    saveBox(b);
    mirror(rec);
    emit();
    cloudTouch();
    return rec;
  }
  function writeOf(id, s) {
    var b = ensure(), sid = String(id);
    var rec = norm(Object.assign({}, s));
    rec.updated = Date.now();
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
  var cb = { busy: false, timer: null, tick: null, state: 'off', msg: '', sig: '' };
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
  function cloudDoc() {
    var b = loadBox();
    var by = {};
    Object.keys(b.byStudent).forEach(function (sid) { by[sid] = norm(b.byStudent[sid]); });
    return { v: 1, app: 'GNS 학생별 게임 지갑', sharedByStudent: by, updated: new Date().toISOString() };
  }
  function cloudPush() {
    var c = cloudCfg();
    var body = JSON.stringify({
      id: CLOUD_ROW, students: cloudDoc(), exams: { v: 1, records: [] }, updated_at: new Date().toISOString()
    });
    return fetchTimeout(c.url + '/rest/v1/' + CLOUD_TABLE + '?on_conflict=id', {
      method: 'POST',
      headers: cloudHeaders(c.key, { Prefer: 'resolution=merge-duplicates,return=minimal' }),
      body: body
    }, 15000).then(function (r) {
      if (!r.ok) return r.text().catch(function () { return ''; }).then(function (t) { throw new Error(cloudErr(r.status, t)); });
      return true;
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
    return s.length + '|' + s.slice(0, 64) + '|' + s.slice(-64);
  }
  function cloudSync() {
    if (!cloudConfigured()) { cb.state = 'off'; return Promise.resolve({ ok: false, reason: 'nocfg' }); }
    if (cb.busy) return Promise.resolve({ ok: false, reason: 'busy' });
    cb.busy = true;
    return cloudPull().then(function (row) {
      var merged = cloudMerge(row);
      var sig = cloudSig();
      if (!row || merged || sig !== cb.sig) {
        return cloudPush().then(function () { cb.sig = cloudSig(); });
      }
      cb.sig = sig;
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
      if (cb.sig && cloudSig() === cb.sig) return;      /* 달라진 것이 없으면 올리지 않는다 */
      cloudSync();
    }, 1600);
  }
  function cloudStart() {
    if (!cloudConfigured()) return;
    setTimeout(function () { cloudSync(); }, 400);
    if (cb.tick) clearInterval(cb.tick);
    cb.tick = setInterval(function () {
      if (typeof document !== 'undefined' && document.hidden) return;
      if (!cloudConfigured() || cb.busy) return;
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
      if (setActive(sel.value)) {
        try { document.dispatchEvent(new CustomEvent('gns:student-change', { detail: { id: sel.value } })); } catch (e) { }
        emit();
      }
      repaintSwitcher();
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

  /* ----------------------------------------------------------- 내보내기 */
  window.GNS_WALLET = {
    KEY: KEY, LEGACY_KEY: LEGACY, STUDENT_KEY: STU, ACTIVE_KEY: ACTIVE,
    STARTER: STARTER.slice(),
    activeId: activeId, setActive: setActive, students: studentList, activeStudent: activeStudent,
    state: state, write: write, record: record, stateOf: record, writeOf: writeOf, exists: exists,
    defGet: defGet, defSet: defSet,
    roomRead: roomRead, roomWrite: roomWrite, roomClear: roomClear,
    defaultState: defaultState, norm: norm,
    on: on, emit: emit,
    cloudConfigured: cloudConfigured, cloudSync: cloudSync, cloudDoc: cloudDoc, cloudStatus: function () { return { state: cb.state, msg: cb.msg }; },
    mountSwitcher: mountSwitcher, repaintSwitcher: repaintSwitcher
  };

  /* 시작 */
  try { ensure(); } catch (e) { }
  try {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { mountSwitcher(); cloudStart(); });
    else { mountSwitcher(); cloudStart(); }
  } catch (e) { }
})();
