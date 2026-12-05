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
    /* 펫 종 — 사신수 4종 + 12간지 12종 (예전 여우/드래곤/부엉이는 새 종으로 옮긴다) */
    var LEGACY_PET = { fox: 'tiger', owl: 'phoenix', dragon: 'dragon' };
    var sp = (typeof p.species === 'string' && /^[a-z][a-z_]{1,15}$/.test(p.species)) ? p.species : 'dragon';
    var moved = !!LEGACY_PET[sp];
    if (moved) sp = LEGACY_PET[sp];
    var DEF_SP = { tiger: '백호', phoenix: '주작', tortoise: '현무', dragon: '청룡' };
    var DEF_IC = { tiger: '🐯', phoenix: '🐦‍🔥', tortoise: '🐢', dragon: '🐉' };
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
     · 4자리 PIN(처음 값 9393)은 해시(FNV-1a)로만 남긴다 — 기기에 번호를 그대로 쓰지 않는다.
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
  var pinFail = { n: 0, until: 0 };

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
      lockSwitch: !!raw.lockSwitch,
      confirmPin: !!raw.confirmPin,
      at: num(raw.at, 0)
    };
  }
  function adminSave(patch) {
    var c = adminCfg();
    var o = { hash: c.hash, custom: c.custom, keep: c.keep, lockSwitch: c.lockSwitch, confirmPin: c.confirmPin, at: c.at };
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
    if (c.keep) { var t = +lsGet(ADMIN_KEEP) || 0; if (t > Date.now()) return true; }
    return false;
  }
  function grantAdmin(keep) {
    ssSet(ADMIN_SESS, String(Date.now()));
    lsSet(ADMIN_KEEP, keep ? String(Date.now() + ADMIN_KEEP_MS) : '0');
    adminEvent(true);
  }
  function lockAdmin() {
    ssDel(ADMIN_SESS);
    lsSet(ADMIN_KEEP, '0');
    pinFail.n = 0; pinFail.until = 0;
    adminEvent(false);
  }
  function checkPin(v) { return pinHash(String(v == null ? '' : v).replace(/\D/g, '')) === adminCfg().hash; }
  function setPin(current, next) {
    if (!checkPin(current)) return { ok: false, reason: 'current' };
    if (!/^\d{4}$/.test(String(next == null ? '' : next))) return { ok: false, reason: 'format' };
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
      if (pinFail.until > Date.now()) { resolve(false); return; }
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
        '<label class="gp-keep"><input type="checkbox" id="gpKeep"> 이 기기에서 12시간 유지</label>' +
        '<div class="gp-btns"><button type="button" class="gp-btn" data-gp-x>취소</button><button type="button" class="gp-btn pri" id="gpOk">확인</button></div>' +
        '</div>';
      document.body.appendChild(wrap);
      var sub = wrap.querySelector('#gpSub'), input = wrap.querySelector('#gpIn'), err = wrap.querySelector('#gpErr');
      var keep = wrap.querySelector('#gpKeep'), card = wrap.querySelector('.gp-card');
      sub.textContent = opt.sub || '원장님만 바꿀 수 있는 기능입니다. 4자리 PIN을 넣어 주세요.';
      keep.checked = !!adminCfg().keep;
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
      function submit() {
        var v = String(input.value || '').replace(/\D/g, '');
        if (v.length !== 4) { err.textContent = '숫자 4자리를 넣어 주세요'; shake(); input.focus(); return; }
        if (checkPin(v)) { pinFail.n = 0; pinFail.until = 0; grantAdmin(!!keep.checked); close(true); return; }
        pinFail.n++;
        input.value = '';
        if (pinFail.n >= 5) {
          pinFail.n = 0; pinFail.until = Date.now() + 30000;
          err.textContent = '5번 틀렸습니다 · 30초 뒤에 다시 시도해 주세요';
          close(false);
          return;
        }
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
  function stuAdd(name, grade, avatar) {
    var d = stuRawDoc();
    var g = STU_GRADES.some(function (x) { return x[0] === grade; }) ? grade : 'm1';
    var st = {
      id: 'stu-' + Date.now().toString(36) + '-' + Math.random().toString(36).slice(2, 6),
      name: String(name || '').trim().slice(0, 20) || '이름 없음',
      grade: g, memo: '', createdAt: Date.now(),
      statuses: {}, conquest: {}, exams: [], pin: null, demo: false,
      avatar: normAvatar(avatar)
    };
    d.students.push(st);
    if (!d.selected) d.selected = st.id;
    stuSaveRaw(d);
    return st;
  }
  function stuRemove(id) {
    var sid = String(id == null ? '' : id), d = stuRawDoc();
    if (!sid) return false;
    d.students = d.students.filter(function (s) { return s && String(s.id) !== sid; });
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
      }).join('') || '<p class="gsm-none">아직 등록된 학생이 없습니다 — 이름과 학년을 넣고 등록해 주세요.</p>';
      box.innerHTML = '<div class="gsm-list">' + rows + '</div>' +
        '<div class="gsm-add">' +
        '<input type="text" class="gsm-name" maxlength="12" placeholder="학생 이름" aria-label="새 학생 이름">' +
        '<select class="gsm-grade" aria-label="새 학생 학년">' +
        STU_GRADES.map(function (g) { return '<option value="' + g[0] + '"' + (g[0] === 'm1' ? ' selected' : '') + '>' + g[1] + '</option>'; }).join('') +
        '</select><button type="button" class="gsm-addbtn">＋ 등록</button></div>' +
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
        var st = stuAdd(v, gr.value, newAv);
        newAv = normAvatar(null); newAvOpen = false;
        openAv[st.id] = true;            /* 등록하자마자 그 학생 캐릭터를 다듬게 */
        paint();
        var np = box.querySelector('[data-avp="' + st.id + '"]');
        var nb = box.querySelector('[data-art="' + st.id + '"]');
        if (nb) nb.click();
        if (opts.onChange) opts.onChange(st.id, 'add');
        if (opts.toast) opts.toast(v + ' 학생을 등록했습니다 · ' + (label[st.grade] || st.grade) + ' · 🎨 캐릭터를 골라 주세요');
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
    GRADES: STU_GRADES.slice(),
    students: studentList,
    addStudent: stuAdd,
    removeStudent: stuRemove,
    avatar: stuAvatar,
    setAvatar: stuSetAvatar,
    manager: mountStudentManager
  };
  window.GNS_LOCK = ADMIN;

  /* =====================================================================
     🎨 GNS_AVATAR — 학생 SD 캐릭터 (2.5등신) · 머리 · 옷 색 · 소품
       · 학생 명부(gns-students-v1)의 각 학생에 avatar:{hair,color,acc} 로 저장된다.
         모르는 항목은 건드리지 않으므로 진도·시험 기록 그대로, Supabase 동기화에도 함께 실린다.
       · math-3d.html 의 3D 산책 캐릭터와 등록 화면 미리보기가 **같은 그림**을 쓴다.
       · 아무것도 안 고른 학생(예전 학생·빈 값)은 기본값(짧은 머리 · 네이비 · 없음)으로 그려진다.
     ===================================================================== */
  var AV_HAIRS = [
    { id: 'short', name: '짧은 머리' },
    { id: 'bob', name: '단발' },
    { id: 'pony', name: '포니테일' },
    { id: 'twin', name: '양갈래' },
    { id: 'spiky', name: '삐죽 머리' },
    { id: 'curl', name: '곱슬 머리' },
    { id: 'long', name: '긴 머리' },
    { id: 'bun', name: '묶은 머리' }
  ];
  var AV_COLORS = [
    { id: 'navy', name: '네이비', v: '#34518F' },
    { id: 'sky', name: '하늘', v: '#3C9BD8' },
    { id: 'mint', name: '민트', v: '#2FA98C' },
    { id: 'leaf', name: '연두', v: '#6FAE3A' },
    { id: 'sun', name: '노랑', v: '#E3A93A' },
    { id: 'coral', name: '주황', v: '#E0793C' },
    { id: 'ruby', name: '빨강', v: '#CE4A40' },
    { id: 'pink', name: '분홍', v: '#DE6C9B' },
    { id: 'violet', name: '보라', v: '#8260C6' },
    { id: 'slate', name: '회색', v: '#6C7887' }
  ];
  var AV_ACCS = [
    { id: 'none', name: '없음' },
    { id: 'cap', name: '모자' },
    { id: 'glasses', name: '안경' },
    { id: 'bow', name: '리본' },
    { id: 'crown', name: '왕관' },
    { id: 'phones', name: '헤드폰' },
    { id: 'scarf', name: '목도리' },
    { id: 'wizard', name: '마법 모자' }
  ];
  /* 🧥 코인 상점에서 사는 **디지털 의상·소품** — 산 캐릭터가 그대로 입는다
     · 지갑(gns_shared_by_student_v1)의 cosmetics.owned 에 영구 보관
     · 착용 상태는 학생 명부의 avatar.cos 에 남겨 3D 산책·미리보기가 같이 읽는다 */
  var AV_COS = [
    { id: 'visor',   name: '별빛 왕관핀',   icon: '✨', price: 80,  slot: 'head', ds: '머리에 반짝이는 별 핀' },
    { id: 'hood',    name: '네온 후드',     icon: '🧥', price: 120, slot: 'head', ds: '시안 빛이 흐르는 네온 후드' },
    { id: 'jumper',  name: 'GNS 학원 점퍼', icon: '🎽', price: 180, slot: 'body', ds: 'GNS 로고가 박힌 학원 점퍼' },
    { id: 'cloak',   name: '마법사 망토',   icon: '🧙', price: 220, slot: 'back', ds: '보랏빛 망토가 바람에 휘날린다' },
    { id: 'goggles', name: '사이버 고글',   icon: '🥽', price: 260, slot: 'eye',  ds: '스캔 라인이 흐르는 사이버 고글' },
    { id: 'crown',   name: '황금 왕관',     icon: '👑', price: 380, slot: 'head', ds: '반짝이는 황금 왕관' },
    { id: 'wings',   name: '천사 날개',     icon: '🪽', price: 520, slot: 'back', ds: '등 뒤로 펼쳐지는 빛의 날개' },
    { id: 'aura',    name: '불꽃 오라',     icon: '🔥', price: 600, slot: 'aura', ds: '발밑에서 타오르는 불꽃 오라' }
  ];
  var AV_COS_IDS = AV_COS.map(function (c) { return c.id; });
  function cosItem(id) {
    for (var i = 0; i < AV_COS.length; i++) if (AV_COS[i].id === id) return AV_COS[i];
    return null;
  }
  function normCosList(v) {
    var out = [], seen = {};
    (Array.isArray(v) ? v : []).forEach(function (id) {
      id = String(id == null ? '' : id);
      if (!cosItem(id) || seen[id]) return;
      seen[id] = 1; out.push(id);
    });
    return out;
  }
  var AV_DEF = { hair: 'short', color: '#34518F', acc: 'none' };
  var AV_OL = '#2A2233';

  function avHex(v) {
    var s = String(v == null ? '' : v).trim().toLowerCase();
    for (var i = 0; i < AV_COLORS.length; i++) if (AV_COLORS[i].id === s || AV_COLORS[i].v.toLowerCase() === s) return AV_COLORS[i].v;
    return /^#[0-9a-f]{6}$/.test(s) ? s : AV_DEF.color;
  }
  function normAvatar(v) {
    var o = isObj(v) ? v : {};
    var hair = String(o.hair == null ? '' : o.hair), acc = String(o.acc == null ? '' : o.acc);
    var okHair = hair, okAcc = acc;
    for (var i = 0; i < AV_HAIRS.length; i++) if (AV_HAIRS[i].id === hair) { okHair = hair; break; }
    if (i >= AV_HAIRS.length) okHair = AV_DEF.hair;
    for (var j = 0; j < AV_ACCS.length; j++) if (AV_ACCS[j].id === acc) { okAcc = acc; break; }
    if (j >= AV_ACCS.length) okAcc = AV_DEF.acc;
    return { hair: okHair, color: avHex(o.color), acc: okAcc, cos: normCosList(o.cos) };
  }
  function avShade(hex, k) {
    var h = String(hex || '').replace('#', '');
    if (h.length === 3) h = h[0] + h[0] + h[1] + h[1] + h[2] + h[2];
    var n = parseInt(h, 16); if (!isFinite(n)) n = 0x34518F;
    var f = function (x) { return Math.max(0, Math.min(255, Math.round(x))); };
    return 'rgb(' + f(((n >> 16) & 255) * k) + ',' + f(((n >> 8) & 255) * k) + ',' + f((n & 255) * k) + ')';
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
    ctx.beginPath(); ctx.ellipse(x, y, rx, ry, rot || 0, 0, Math.PI * 2);
  }

  /* 머리 — 얼굴 뒤로 지나가는 부분 (긴 머리·묶은 머리 꼬리) */
  function avHairBack(ctx, style, hair, hairD) {
    ctx.fillStyle = hair; ctx.strokeStyle = AV_OL; ctx.lineWidth = 1.5;
    if (style === 'long') {
      ctx.beginPath();
      ctx.moveTo(-20.5, 20); ctx.quadraticCurveTo(-25, 40, -21, 55);
      ctx.quadraticCurveTo(0, 60, 21, 55); ctx.quadraticCurveTo(25, 40, 20.5, 20);
      ctx.closePath(); ctx.fill(); ctx.stroke();
    } else if (style === 'pony') {
      ctx.save(); ctx.translate(19, 33); ctx.rotate(0.35);
      ctx.beginPath(); ctx.ellipse(0, 0, 7.2, 13.5, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.restore();
    } else if (style === 'twin') {
      ctx.beginPath(); ctx.ellipse(-21.5, 34, 6.6, 11.5, -0.18, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.beginPath(); ctx.ellipse(21.5, 34, 6.6, 11.5, 0.18, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    } else if (style === 'bun') {
      ctx.beginPath(); ctx.ellipse(0, 4.6, 8.2, 7.2, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = hairD; avEll(ctx, -1.4, 3.4, 4.6, 3.6, -0.4); ctx.fill();
    }
  }
  /* 머리 — 얼굴 위로 덮는 부분 (앞머리) */
  function avHairTop(ctx, style, hair, hairD, hairL) {
    ctx.strokeStyle = AV_OL; ctx.lineWidth = 1.5; ctx.fillStyle = hair;
    if (style === 'bob') {
      ctx.beginPath();
      ctx.moveTo(-21, 40); ctx.quadraticCurveTo(-23, 22, -17.5, 12);
      ctx.quadraticCurveTo(0, 1.5, 17.5, 12); ctx.quadraticCurveTo(23, 22, 21, 40);
      ctx.quadraticCurveTo(15, 43, 15.4, 34); ctx.quadraticCurveTo(16.5, 18, 0, 16.5);
      ctx.quadraticCurveTo(-16.5, 18, -15.4, 34); ctx.quadraticCurveTo(-15, 43, -21, 40);
      ctx.closePath(); ctx.fill(); ctx.stroke();
    } else {
      /* 기본 덮개 + 앞머리 */
      ctx.beginPath();
      ctx.moveTo(-19.8, 27);
      ctx.bezierCurveTo(-21, 5, 21, 5, 19.8, 27);
      ctx.lineTo(14.6, 26.4);
      ctx.bezierCurveTo(13.2, 16, 5.6, 12.4, -1.2, 13.6);
      ctx.bezierCurveTo(-9, 15, -15, 17.4, -14.6, 26.4);
      ctx.closePath(); ctx.fill(); ctx.stroke();
    }
    /* 결 하이라이트 */
    ctx.strokeStyle = hairL; ctx.lineWidth = 1.3;
    ctx.beginPath(); ctx.moveTo(-11, 9.5); ctx.quadraticCurveTo(-2, 5.6, 8.5, 8.4); ctx.stroke();

    if (style === 'spiky') {
      ctx.fillStyle = hair; ctx.strokeStyle = AV_OL; ctx.lineWidth = 1.4;
      ctx.beginPath(); ctx.moveTo(-19.4, 20);
      ctx.lineTo(-15, 6.5); ctx.lineTo(-11, 17); ctx.lineTo(-5.5, 2.5); ctx.lineTo(0.5, 15.5);
      ctx.lineTo(6, 3.5); ctx.lineTo(11, 16.5); ctx.lineTo(16, 8.5); ctx.lineTo(19.6, 21);
      ctx.quadraticCurveTo(0, 12, -19.4, 20); ctx.closePath(); ctx.fill(); ctx.stroke();
    } else if (style === 'curl') {
      ctx.fillStyle = hair; ctx.strokeStyle = AV_OL; ctx.lineWidth = 1.3;
      [[-16.5, 14, 6], [-9, 7.5, 6.6], [-0.5, 5.2, 7], [8, 7.5, 6.6], [15.5, 14, 6], [-19, 23, 5], [19, 23, 5]].forEach(function (c) {
        ctx.beginPath(); ctx.arc(c[0], c[1], c[2], 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      });
    } else if (style === 'pony') {
      ctx.fillStyle = hairD; avEll(ctx, 14.6, 12.5, 3.4, 2.6, -0.4); ctx.fill();
    } else if (style === 'twin') {
      ctx.fillStyle = '#EF7FA8';
      avEll(ctx, -19.4, 27, 2.8, 2.2, 0); ctx.fill();
      avEll(ctx, 19.4, 27, 2.8, 2.2, 0); ctx.fill();
    }
  }
  function avFace(ctx, skin, skinD) {
    /* 볼 */
    ctx.fillStyle = 'rgba(238,122,122,.30)';
    avEll(ctx, -12.6, 32.4, 4.2, 2.6, 0.1); ctx.fill();
    avEll(ctx, 12.6, 32.4, 4.2, 2.6, -0.1); ctx.fill();
    /* 눈 */
    [-7.6, 7.6].forEach(function (x) {
      ctx.fillStyle = '#2C2431';
      avEll(ctx, x, 27.4, 3.5, 4.5, 0); ctx.fill();
      ctx.fillStyle = 'rgba(255,255,255,.92)';
      ctx.beginPath(); ctx.arc(x - 1.15, 25.9, 1.3, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = 'rgba(255,255,255,.55)';
      ctx.beginPath(); ctx.arc(x + 1.1, 29.2, 0.8, 0, Math.PI * 2); ctx.fill();
    });
    /* 눈썹 */
    ctx.strokeStyle = '#4A3229'; ctx.lineWidth = 1.5; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(-11.2, 21.2); ctx.quadraticCurveTo(-7.6, 19.4, -4.4, 21); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(4.4, 21); ctx.quadraticCurveTo(7.6, 19.4, 11.2, 21.2); ctx.stroke();
    /* 입 */
    ctx.strokeStyle = '#A4544C'; ctx.lineWidth = 1.6;
    ctx.beginPath(); ctx.arc(0, 32.6, 3.7, 0.20 * Math.PI, 0.80 * Math.PI); ctx.stroke();
  }
  function avAcc(ctx, kind, av) {
    if (!kind || kind === 'none') return;
    if (kind === 'cap') {
      ctx.fillStyle = '#2F4A78'; ctx.strokeStyle = AV_OL; ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(-19.6, 18.6); ctx.bezierCurveTo(-19, 2.6, 19, 2.6, 19.6, 18.6);
      ctx.quadraticCurveTo(0, 23, -19.6, 18.6); ctx.closePath(); ctx.fill(); ctx.stroke();
      ctx.fillStyle = '#243A5E';
      avEll(ctx, 0, 19.4, 22.4, 4.6, 0); ctx.fill(); ctx.strokeStyle = AV_OL; ctx.lineWidth = 1.3; ctx.stroke();
      ctx.fillStyle = '#F2C868'; ctx.beginPath(); ctx.arc(0, 9.6, 2.4, 0, Math.PI * 2); ctx.fill();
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
    } else if (kind === 'bow') {
      ctx.fillStyle = '#EF6E9C'; ctx.strokeStyle = AV_OL; ctx.lineWidth = 1.4;
      ctx.save(); ctx.translate(-17.6, 13.4); ctx.rotate(-0.35);
      ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(-8.2, -4.4); ctx.lineTo(-8.2, 4.4); ctx.closePath(); ctx.fill(); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(-1.8, 8.6); ctx.lineTo(3.6, 7.2); ctx.closePath(); ctx.fill(); ctx.stroke();
      ctx.beginPath(); ctx.arc(0, 0, 2.4, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.restore();
    } else if (kind === 'crown') {
      ctx.fillStyle = '#F2C868'; ctx.strokeStyle = '#8A6520'; ctx.lineWidth = 1.3;
      ctx.beginPath();
      ctx.moveTo(-11, 9.5); ctx.lineTo(-11, 1.5); ctx.lineTo(-5.5, 6); ctx.lineTo(0, -0.6);
      ctx.lineTo(5.5, 6); ctx.lineTo(11, 1.5); ctx.lineTo(11, 9.5); ctx.closePath();
      ctx.fill(); ctx.stroke();
      ctx.fillStyle = '#E24C6A'; ctx.beginPath(); ctx.arc(0, 6.4, 1.7, 0, Math.PI * 2); ctx.fill();
    } else if (kind === 'phones') {
      ctx.strokeStyle = '#2E3A48'; ctx.lineWidth = 3.8; ctx.lineCap = 'round';
      ctx.beginPath(); ctx.arc(0, 26, 21.4, 1.06 * Math.PI, 1.94 * Math.PI); ctx.stroke();
      ctx.fillStyle = '#2E3A48';
      avRR(ctx, -25.6, 21.4, 8, 13.4, 3.6); ctx.fill();
      avRR(ctx, 17.6, 21.4, 8, 13.4, 3.6); ctx.fill();
      ctx.fillStyle = '#65E6F5';
      avRR(ctx, -24.2, 24.4, 5.2, 7.4, 2.2); ctx.fill();
      avRR(ctx, 19, 24.4, 5.2, 7.4, 2.2); ctx.fill();
    } else if (kind === 'scarf') {
      ctx.fillStyle = '#D2553F'; ctx.strokeStyle = AV_OL; ctx.lineWidth = 1.4;
      avRR(ctx, -13.4, 45.4, 26.8, 7.6, 3.8); ctx.fill(); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(5.6, 50.4); ctx.quadraticCurveTo(11.4, 56, 8.6, 63);
      ctx.quadraticCurveTo(5.4, 65.6, 3.4, 61.6); ctx.quadraticCurveTo(5.2, 55, 1.8, 50.8);
      ctx.closePath(); ctx.fill(); ctx.stroke();
      ctx.fillStyle = 'rgba(255,255,255,.22)';
      avRR(ctx, -11, 47, 22, 1.9, 0.95); ctx.fill();
    } else if (kind === 'wizard') {
      ctx.fillStyle = '#6D4FB0'; ctx.strokeStyle = '#3A2A63'; ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.moveTo(-20, 15.6); ctx.quadraticCurveTo(-6, 4, 0, -0.8);
      ctx.quadraticCurveTo(7, 4.4, 20, 15.6); ctx.closePath(); ctx.fill(); ctx.stroke();
      ctx.fillStyle = '#5A3F96';
      avEll(ctx, 0, 16.2, 22.4, 4.6, 0); ctx.fill(); ctx.strokeStyle = '#3A2A63'; ctx.lineWidth = 1.3; ctx.stroke();
      ctx.fillStyle = '#FFE9A8';
      [[-7, 10.4], [2.6, 7.4], [8.6, 12.4]].forEach(function (p) {
        ctx.beginPath(); ctx.arc(p[0], p[1], 1.4, 0, Math.PI * 2); ctx.fill();
      });
    }
  }

  /* 의상·소품 그리기 — 뒤(back) 겹부터, 몸·머리 위(front) 겹 순서로 */
  function avCosBack(ctx, cos) {
    if (!cos || !cos.length) return;
    if (cos.indexOf('aura') >= 0) {
      var g = ctx.createRadialGradient(0, 86, 2, 0, 86, 36);
      g.addColorStop(0, 'rgba(255,214,120,.60)');
      g.addColorStop(0.42, 'rgba(255,120,60,.26)');
      g.addColorStop(1, 'rgba(255,80,20,0)');
      ctx.fillStyle = g;
      avEll(ctx, 0, 86, 34, 18, 0); ctx.fill();
      ctx.fillStyle = 'rgba(255,176,64,.80)';
      for (var i = 0; i < 7; i++) {
        var a = Math.PI + (i / 6) * Math.PI, rr = 13 + (i % 3) * 4;
        var fx = Math.cos(a) * rr, fy = 86 + Math.sin(a) * 4;
        ctx.beginPath();
        ctx.moveTo(fx - 3.4, fy + 2);
        ctx.quadraticCurveTo(fx, fy - 10 - (i % 2) * 5, fx + 3.4, fy + 2);
        ctx.closePath(); ctx.fill();
      }
    }
    if (cos.indexOf('wings') >= 0) {
      [-1, 1].forEach(function (s) {
        ctx.fillStyle = 'rgba(228,247,255,.94)';
        ctx.strokeStyle = 'rgba(120,200,255,.92)'; ctx.lineWidth = 1.2;
        ctx.beginPath();
        ctx.moveTo(s * 9, 56);
        ctx.quadraticCurveTo(s * 34, 34, s * 41, 58);
        ctx.quadraticCurveTo(s * 31, 62, s * 31, 70);
        ctx.quadraticCurveTo(s * 23, 66, s * 19, 74);
        ctx.quadraticCurveTo(s * 13, 66, s * 9, 70);
        ctx.closePath(); ctx.fill(); ctx.stroke();
        ctx.strokeStyle = 'rgba(150,215,255,.75)'; ctx.lineWidth = 1;
        ctx.beginPath(); ctx.moveTo(s * 12, 58); ctx.quadraticCurveTo(s * 26, 48, s * 36, 60); ctx.stroke();
      });
    }
    if (cos.indexOf('cloak') >= 0) {
      ctx.fillStyle = '#5C3FA8'; ctx.strokeStyle = '#2E1F5C'; ctx.lineWidth = 1.6;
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
      ctx.fillStyle = '#FFE9A8';
      [[-14, 66], [12, 72], [0, 82]].forEach(function (p) {
        ctx.beginPath(); ctx.arc(p[0], p[1], 1.5, 0, Math.PI * 2); ctx.fill();
      });
    }
  }

  function avCosFront(ctx, cos) {
    if (!cos || !cos.length) return;
    if (cos.indexOf('jumper') >= 0) {
      ctx.beginPath();
      ctx.moveTo(-13.6, 50.4);
      ctx.quadraticCurveTo(0, 46.4, 13.6, 50.4);
      ctx.lineTo(16.4, 70.4);
      ctx.quadraticCurveTo(0, 75.6, -16.4, 70.4);
      ctx.closePath();
      ctx.fillStyle = '#12213A'; ctx.fill();
      ctx.strokeStyle = '#5AE6F5'; ctx.lineWidth = 1.4; ctx.stroke();
      ctx.fillStyle = '#5AE6F5';
      ctx.font = '900 7.4px system-ui,-apple-system,sans-serif';
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText('GNS', 0, 60.5);
      ctx.strokeStyle = 'rgba(90,230,245,.65)'; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(-10.6, 66.4); ctx.lineTo(10.6, 66.4); ctx.stroke();
      /* 지퍼 */
      ctx.strokeStyle = 'rgba(200,244,255,.55)';
      ctx.beginPath(); ctx.moveTo(0, 51.5); ctx.lineTo(0, 70); ctx.stroke();
    }
    if (cos.indexOf('hood') >= 0) {
      ctx.beginPath();
      ctx.moveTo(-22.5, 30.5);
      ctx.quadraticCurveTo(-25, -2, 0, -4.5);
      ctx.quadraticCurveTo(25, -2, 22.5, 30.5);
      ctx.quadraticCurveTo(12, 16.5, 0, 16.5);
      ctx.quadraticCurveTo(-12, 16.5, -22.5, 30.5);
      ctx.closePath();
      ctx.fillStyle = '#101A2E'; ctx.fill();
      ctx.strokeStyle = '#5AE6F5'; ctx.lineWidth = 1.9; ctx.stroke();
      ctx.strokeStyle = 'rgba(90,230,245,.55)'; ctx.lineWidth = 1.1;
      ctx.beginPath(); ctx.moveTo(-15, 22.5); ctx.quadraticCurveTo(0, 12.5, 15, 22.5); ctx.stroke();
    }
    if (cos.indexOf('goggles') >= 0) {
      ctx.strokeStyle = '#0E2230'; ctx.lineWidth = 3.4;
      ctx.beginPath(); ctx.moveTo(-20, 26.5); ctx.lineTo(20, 26.5); ctx.stroke();
      ctx.fillStyle = 'rgba(90,230,245,.50)'; ctx.strokeStyle = '#5AE6F5'; ctx.lineWidth = 1.3;
      avRR(ctx, -17.5, 21, 14.4, 9, 3.4); ctx.fill(); ctx.stroke();
      avRR(ctx, 3.1, 21, 14.4, 9, 3.4); ctx.fill(); ctx.stroke();
      ctx.fillStyle = 'rgba(255,255,255,.55)';
      avRR(ctx, -15.6, 22.8, 4.6, 2, 1); ctx.fill();
      avRR(ctx, 5, 22.8, 4.6, 2, 1); ctx.fill();
    }
    if (cos.indexOf('crown') >= 0) {
      ctx.fillStyle = '#FFC94D'; ctx.strokeStyle = '#8A5E14'; ctx.lineWidth = 1.2;
      ctx.beginPath();
      ctx.moveTo(-13, 8.5); ctx.lineTo(-13, 0); ctx.lineTo(-6.6, 5); ctx.lineTo(0, -3.4);
      ctx.lineTo(6.6, 5); ctx.lineTo(13, 0); ctx.lineTo(13, 8.5);
      ctx.quadraticCurveTo(0, 12.4, -13, 8.5);
      ctx.closePath(); ctx.fill(); ctx.stroke();
      ctx.fillStyle = '#FF5C8A';
      ctx.beginPath(); ctx.arc(0, 6.2, 1.9, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = 'rgba(255,255,255,.75)';
      ctx.beginPath(); ctx.arc(-8.6, 3.4, 1.1, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.arc(8.6, 3.4, 1.1, 0, Math.PI * 2); ctx.fill();
    }
    if (cos.indexOf('visor') >= 0) {
      ctx.fillStyle = '#FFE9A8'; ctx.strokeStyle = '#8A6520'; ctx.lineWidth = 0.9;
      ctx.beginPath();
      for (var i = 0; i < 10; i++) {
        var a2 = -Math.PI / 2 + i * Math.PI / 5, rr = (i % 2) ? 2.1 : 4.8;
        var px = 13.5 + Math.cos(a2) * rr, py = 8.5 + Math.sin(a2) * rr;
        if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      }
      ctx.closePath(); ctx.fill(); ctx.stroke();
    }
  }

  /* 메인 — 캔버스에 2.5등신 SD 학생 캐릭터를 그린다 */
  function drawAvatar(ctx, W, H, av, opt) {
    if (!ctx) return null;
    av = normAvatar(av); opt = opt || {};
    var S = Math.min(W / 110, H / 110);
    ctx.clearRect(0, 0, W, H);
    ctx.save();
    ctx.translate(W / 2, (H - 110 * S) / 2 + 5 * S);
    ctx.scale(S, S);
    ctx.lineJoin = 'round'; ctx.lineCap = 'round';
    var clothes = av.color, clothesD = avShade(av.color, 0.70), clothesL = avShade(av.color, 1.30);
    var skin = '#F8DCC0', skinD = '#E6B694';
    var hair = '#4A3229', hairD = '#33211C', hairL = '#7A5744';

    /* 발밑 그림자 */
    ctx.fillStyle = 'rgba(18,24,36,.20)';
    avEll(ctx, 0, 96.6, 25, 5, 0); ctx.fill();
    /* 🧥 옷장 소품 — 뒤겹(오라·날개·망토) */
    avCosBack(ctx, av.cos);

    /* 다리 · 신발 */
    ctx.strokeStyle = clothesD; ctx.lineWidth = 10.4; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(-7.2, 71); ctx.lineTo(-7.9, 88); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(7.2, 71); ctx.lineTo(7.9, 88); ctx.stroke();
    ctx.fillStyle = '#2B2333';
    avEll(ctx, -8.4, 91.6, 8.2, 5, 0); ctx.fill();
    avEll(ctx, 8.4, 91.6, 8.2, 5, 0); ctx.fill();
    /* 신발 밑창 하이라이트 */
    ctx.fillStyle = 'rgba(255,255,255,.22)';
    avEll(ctx, -8.4, 90.6, 6.4, 1.6, 0); ctx.fill();
    avEll(ctx, 8.4, 90.6, 6.4, 1.6, 0); ctx.fill();

    /* 팔 (몸 뒤) */
    ctx.strokeStyle = clothes; ctx.lineWidth = 8.6;
    ctx.beginPath(); ctx.moveTo(-12.6, 53); ctx.lineTo(-18.4, 71); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(12.6, 53); ctx.lineTo(18.4, 71); ctx.stroke();

    /* 몸통 */
    ctx.beginPath();
    ctx.moveTo(-13.6, 50.4);
    ctx.quadraticCurveTo(0, 46.4, 13.6, 50.4);
    ctx.lineTo(16.4, 70.4);
    ctx.quadraticCurveTo(0, 75.6, -16.4, 70.4);
    ctx.closePath();
    ctx.fillStyle = clothes; ctx.fill();
    ctx.strokeStyle = AV_OL; ctx.lineWidth = 1.7; ctx.stroke();
    /* 옷 결 */
    ctx.strokeStyle = clothesL; ctx.lineWidth = 1.4;
    ctx.beginPath(); ctx.moveTo(-8.4, 52.4); ctx.quadraticCurveTo(0, 57.4, 8.4, 52.4); ctx.stroke();
    /* 셔츠 카라 — 학생복 느낌 */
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
    /* 손 */
    ctx.fillStyle = skin; ctx.strokeStyle = AV_OL; ctx.lineWidth = 1.2;
    ctx.beginPath(); ctx.arc(-19, 73.4, 4.3, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.arc(19, 73.4, 4.3, 0, Math.PI * 2); ctx.fill(); ctx.stroke();

    /* 목 */
    ctx.fillStyle = skinD;
    ctx.fillRect(-4.6, 42.4, 9.2, 8);
    /* 머리 뒤 머리카락 */
    avHairBack(ctx, av.hair, hair, hairD);
    /* 귀 */
    ctx.fillStyle = skin; ctx.strokeStyle = AV_OL; ctx.lineWidth = 1.3;
    ctx.beginPath(); ctx.arc(-19.2, 27.4, 4.3, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.arc(19.2, 27.4, 4.3, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    /* 얼굴 */
    ctx.beginPath(); ctx.arc(0, 26, 19.2, 0, Math.PI * 2);
    ctx.fillStyle = skin; ctx.fill(); ctx.strokeStyle = AV_OL; ctx.lineWidth = 1.7; ctx.stroke();
    /* 턱 그늘 */
    ctx.fillStyle = 'rgba(224,170,130,.20)';
    avEll(ctx, 0, 40.6, 9, 3.2, 0); ctx.fill();

    avHairTop(ctx, av.hair, hair, hairD, hairL);
    avFace(ctx, skin, skinD);
    avAcc(ctx, av.acc, av);
    /* 🧥 옷장 소품 — 앞겹(점퍼·후드·고글·왕관·핀) */
    avCosFront(ctx, av.cos);

    ctx.restore();
    return av;
  }

  /* 이름표 미리보기용 짧은 머리 이름 */
  function avLabel(v) {
    v = normAvatar(v);
    var out = [];
    AV_HAIRS.forEach(function (h) { if (h.id === v.hair) out.push(h.name); });
    AV_COLORS.forEach(function (c) { if (c.v.toLowerCase() === v.color.toLowerCase()) out.push(c.name); });
    AV_ACCS.forEach(function (a) { if (a.id === v.acc) out.push(a.name); });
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

  /* el 안에 미리보기 + 머리·옷·소품 고르개를 그린다.
     picker = GNS_AVATAR.picker(el, 초기값, function(av){…})  → {get, set, draw} */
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
        '<div class="gav-row"><span class="gav-lbl">머리</span><div class="gav-opts" data-g="hair">' +
          AV_HAIRS.map(function (h) { return '<button type="button" class="gav-op" data-g="hair" data-v="' + h.id + '">' + h.name + '</button>'; }).join('') +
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
      if (g === 'hair' || g === 'acc' || g === 'color') cur = normAvatar(Object.assign({}, cur, { [g]: v }));
      paint();
      if (onChange) { try { onChange(Object.assign({}, cur)); } catch (err) { } }
    });
    paint();
    return {
      el: el,
      get: function () { return Object.assign({}, cur); },
      set: function (v) { cur = normAvatar(v); paint(); },
      draw: paint
    };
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

  /* ── 옷장 API — 구매(코인 차감) · 보유 · 착용/해제 ───────────────── */
  function cosOwnedMap(sid) {
    var r = record(sid);
    var o = (r && r.cosmetics && isObj(r.cosmetics.owned)) ? r.cosmetics.owned : null;
    return o ? Object.assign({}, o) : {};
  }
  function cosBuy(sid, id) {
    var item = cosItem(id);
    if (!item) return { ok: false, reason: 'item' };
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
  function cosWear(sid, id, on) {
    var av = stuAvatar(sid);
    var list = normCosList(av.cos);
    var i = list.indexOf(id);
    if (on === false) { if (i >= 0) list.splice(i, 1); }
    else if (i < 0) list.push(id);
    var saved = stuSetAvatar(sid, Object.assign({}, av, { cos: list }));
    try { document.dispatchEvent(new CustomEvent('gns:avatar-change', { detail: { id: sid } })); } catch (e) { }
    return (saved || av).cos || [];
  }

  window.GNS_AVATAR = {
    DEF: AV_DEF, HAIRS: AV_HAIRS.slice(), COLORS: AV_COLORS.slice(), ACCS: AV_ACCS.slice(),
    COSMETICS: AV_COS.map(function (c) { return Object.assign({}, c); }),
    norm: normAvatar, draw: drawAvatar, label: avLabel, picker: avPicker,
    of: stuAvatar, set: stuSetAvatar,
    canvas: function (av, w, h) {
      w = w || 264; h = h || 352;
      var c = document.createElement('canvas'); c.width = w; c.height = h;
      drawAvatar(c.getContext('2d'), w, h, av);
      return c;
    }
  };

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
    mountSwitcher: mountSwitcher, repaintSwitcher: repaintSwitcher,
    avatarOf: stuAvatar, setAvatar: stuSetAvatar,
    /* 🧥 옷장 — 코인 상점에서 사고, 착용하면 3D 산책·미리보기에 바로 반영 */
    cosmeticsOf: function (sid) { return cosOwnedMap(sid == null ? activeId() : sid); },
    buyCosmetic: function (id, sid) { return cosBuy(sid == null ? activeId() : sid, id); },
    wearCosmetic: function (id, on, sid) { return cosWear(sid == null ? activeId() : sid, id, on !== false); },
    cosmeticItem: cosItem,
    admin: ADMIN, lock: ADMIN
  };

  /* 시작 */
  try { ensure(); } catch (e) { }
  try {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { mountSwitcher(); cloudStart(); });
    else { mountSwitcher(); cloudStart(); }
  } catch (e) { }
})();
