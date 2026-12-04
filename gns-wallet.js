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
      'background:linear-gradient(180deg,#F0C963,#D9A32C);color:#241B05;font-size:11.5px;font-weight:900}';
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
  function stuAdd(name, grade) {
    var d = stuRawDoc();
    var g = STU_GRADES.some(function (x) { return x[0] === grade; }) ? grade : 'm1';
    var st = {
      id: 'stu-' + Date.now().toString(36) + '-' + Math.random().toString(36).slice(2, 6),
      name: String(name || '').trim().slice(0, 20) || '이름 없음',
      grade: g, memo: '', createdAt: Date.now(),
      statuses: {}, conquest: {}, exams: [], pin: null, demo: false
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
    adminCss();
    var label = {};
    STU_GRADES.forEach(function (g) { label[g[0]] = g[1]; });
    function list() { return stuRawDoc().students.filter(function (s) { return s && s.id; }); }
    function paint() {
      var l = list();
      var rows = l.map(function (s) {
        return '<div class="gsm-row" data-id="' + String(s.id).replace(/"/g, '&quot;') + '">' +
          '<span class="gsm-nm">' + String(s.name || '이름 없음').replace(/[<>&]/g, '') + '</span>' +
          '<span class="gsm-gr">' + (label[s.grade] || String(s.grade || '')) + '</span>' +
          '<button type="button" class="gsm-del" data-del="1">삭제</button></div>';
      }).join('') || '<p class="gsm-none">아직 등록된 학생이 없습니다 — 이름과 학년을 넣고 등록해 주세요.</p>';
      box.innerHTML = '<div class="gsm-list">' + rows + '</div>' +
        '<div class="gsm-add">' +
        '<input type="text" class="gsm-name" maxlength="12" placeholder="학생 이름" aria-label="새 학생 이름">' +
        '<select class="gsm-grade" aria-label="새 학생 학년">' +
        STU_GRADES.map(function (g) { return '<option value="' + g[0] + '"' + (g[0] === 'm1' ? ' selected' : '') + '>' + g[1] + '</option>'; }).join('') +
        '</select><button type="button" class="gsm-addbtn">＋ 등록</button></div>';
      var nm = box.querySelector('.gsm-name'), gr = box.querySelector('.gsm-grade');
      box.querySelector('.gsm-addbtn').addEventListener('click', function () {
        var v = String(nm.value || '').trim();
        if (!v) { if (opts.toast) opts.toast('학생 이름을 넣어 주세요'); try { nm.focus(); } catch (e) { } return; }
        var st = stuAdd(v, gr.value);
        paint();
        if (opts.onChange) opts.onChange(st.id, 'add');
        if (opts.toast) opts.toast(v + ' 학생을 등록했습니다 · ' + (label[st.grade] || st.grade));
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
          paint();
          if (opts.onChange) opts.onChange(sid, 'remove');
          if (opts.toast) opts.toast(nm2 + ' 학생을 명부에서 지웠습니다');
        });
      });
    }
    paint();
    return { paint: paint, list: list };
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
    manager: mountStudentManager
  };
  window.GNS_LOCK = ADMIN;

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
    admin: ADMIN, lock: ADMIN
  };

  /* 시작 */
  try { ensure(); } catch (e) { }
  try {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { mountSwitcher(); cloudStart(); });
    else { mountSwitcher(); cloudStart(); }
  } catch (e) { }
})();
