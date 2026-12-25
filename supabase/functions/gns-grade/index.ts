// GNS 시험장 채점 서버 함수 (gns-grade)
// ------------------------------------------------------------------
// · 채점 AI (2026-12-25 원장님 결정): 서버의 Claude(ANTHROPIC_API_KEY)가 먼저 채점하고, Gemini(GEMINI_API_KEY · 무료)가
//   두 번째로 채점한다. 두 채점이 다른 문항만 Claude가 한 번 더 채점해 다수결로 정한다(비교·다수결은 exam-zone.html).
//   Claude 채점은 gns_ai_conf 의 engine.on 이 true 이고 키가 있을 때만 켜진다. 꺼져 있으면 예전 방식 그대로다.
// · 키는 Supabase 비밀값에만 둔다. 태블릿·코드에는 두지 않는다.
// · AI 두 개 교차 판독: 주 채점(문항별 O/X·점수)과 별도로, 다른 Gemini 모델이 "학생이 쓴 답만"
//   받아 적는다. 두 판독이 다른 문항은 시험장 화면에서 원장님 확인으로 넘어간다.
//   (OPENAI_API_KEY 와 OPENAI_MODEL 비밀값이 있으면 두 번째 판독은 OpenAI 모델이 맡는다 · 유료)
// · 학생별 글씨 견본 / 시험지 누적 보관 / 회차 정답표 / 인쇄용 시험지 / 보관함 내려받기는 예전과 같다.
// · GNS 사이트(github.io)에서 온 요청만 받는다.
// ------------------------------------------------------------------
const ALLOW = ["https://dlarjsals89-web.github.io"];
const GEMINI_MODELS = ["gemini-3.5-flash", "gemini-3.5-flash-lite"];
const SB_URL = Deno.env.get("SUPABASE_URL") ?? "";
const SB_KEY = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY") ?? "";

function decodeBase64(b: string): Uint8Array<ArrayBuffer> { const t = atob(b); const u = new Uint8Array(t.length); for (let i = 0; i < t.length; i++) u[i] = t.charCodeAt(i); return u; }
function encodeBase64(u: Uint8Array): string { let t = ""; for (let i = 0; i < u.length; i += 0x8000) t += String.fromCharCode(...u.subarray(i, i + 0x8000)); return btoa(t); }

type Json = Record<string, unknown>;
const KEEP_REF = 3;
/* 📷 시험지 사진 창고 (2026-12-21) — 사진은 DB가 아니라 Supabase Storage(exam-photos, 비공개)에 둔다.
   · DB 칸(photo1·photo2)에는 "sb:<경로>" 만 적는다. 예전 data URL 은 조금씩 창고로 옮긴다.
   · 학생 앱은 student-photos 로 '내 시험지'만 15분짜리 서명 주소로 본다.
   · 보관 기간(RETAIN_DAYS)이 지나고 원장님 PC로 내려받은(exported_at) 사진만 창고에서 지운다 — 원본은 PC(·네이버 웍스)에 영구 보관. */
const BUCKET = "exam-photos";
const RETAIN_DAYS = 180;
function stHead(extra: Record<string, string> = {}) { return { apikey: SB_KEY, Authorization: `Bearer ${SB_KEY}`, ...extra }; }
async function stPut(path: string, dataUrl: string): Promise<boolean> {
  const m = /^data:(image\/[a-z]+);base64,([\s\S]*)$/.exec(dataUrl);
  if (!m) return false;
  const r = await fetch(`${SB_URL}/storage/v1/object/${BUCKET}/${path}`, { method: "POST", headers: stHead({ "content-type": m[1], "x-upsert": "true" }), body: decodeBase64(m[2]) });
  if (!r.ok) console.log("stPut", r.status, await r.text().catch(() => ""));
  return r.ok;
}
async function stData(path: string): Promise<string> {
  const r = await fetch(`${SB_URL}/storage/v1/object/${BUCKET}/${path}`, { headers: stHead() });
  if (!r.ok) return "";
  const ct = r.headers.get("content-type") || "image/jpeg";
  return `data:${ct.split(";")[0]};base64,${encodeBase64(new Uint8Array(await r.arrayBuffer()))}`;
}
async function stSign(paths: string[], sec = 900): Promise<Record<string, string>> {
  const outMap: Record<string, string> = {};
  if (!paths.length) return outMap;
  const r = await fetch(`${SB_URL}/storage/v1/object/sign/${BUCKET}`, { method: "POST", headers: stHead({ "content-type": "application/json" }), body: JSON.stringify({ expiresIn: sec, paths }) });
  if (!r.ok) return outMap;
  for (const x of (await r.json().catch(() => [])) as Json[]) if (x && x.signedURL) outMap[String(x.path)] = `${SB_URL}/storage/v1${String(x.signedURL)}`;
  return outMap;
}
async function stDel(paths: string[]) {
  if (!paths.length) return;
  await fetch(`${SB_URL}/storage/v1/object/${BUCKET}`, { method: "DELETE", headers: stHead({ "content-type": "application/json" }), body: JSON.stringify({ prefixes: paths }) }).catch(() => {});
}
/** DB 칸 값 → data URL (창고에 있으면 내려받아서) */
async function photoData(v: unknown): Promise<string> {
  const s = String(v ?? "");
  if (s.startsWith("sb:")) return await stData(s.slice(3));
  return s;
}
/** 한 줄의 data URL 사진을 창고로 옮기고 칸을 "sb:경로" 로 바꾼다 */
async function toStore(row: Json): Promise<Json> {
  const id = Number(row.id), sid = cleanId(row.student_id).replace(/[^\w.-]/g, "_") || "x";
  const patch: Json = {};
  for (const n of [1, 2]) {
    const v = String(row["photo" + n] ?? "");
    if (!v.startsWith("data:")) continue;
    const ext = /^data:image\/png/.test(v) ? "png" : /^data:image\/webp/.test(v) ? "webp" : "jpg";
    const path = `${sid}/${id}-${n}.${ext}`;
    if (await stPut(path, v)) patch["photo" + n] = "sb:" + path;
  }
  if (Object.keys(patch).length) {
    const r = await db(`gns_exam_archive?id=eq.${id}`, { method: "PATCH", headers: { Prefer: "return=minimal" }, body: JSON.stringify(patch) });
    if (r.ok) return { ...row, ...patch };
  }
  return row;
}
let photoChoreAt = 0;
/** 가끔(10분에 한 번) — 예전 data URL 사진 몇 장을 창고로 옮기고, 보관 기간이 지난 '내려받은' 사진을 지운다 */
async function photoChores(force = false): Promise<Json> {
  if (!force && Date.now() - photoChoreAt < 600_000) return {};
  photoChoreAt = Date.now();
  let moved = 0, pruned = 0;
  try {
    const r = await db(`gns_exam_archive?or=(photo1.like.data:*,photo2.like.data:*)&select=id,student_id,photo1,photo2&order=id.asc&limit=${force ? 20 : 6}`);
    for (const row of (r.ok ? await r.json() : []) as Json[]) { const n = await toStore(row); if (n.photo1 !== row.photo1 || n.photo2 !== row.photo2) moved++; }
    const cut = new Date(Date.now() - RETAIN_DAYS * 86_400_000).toISOString();
    const q = await db(`gns_exam_archive?confirmed_at=lt.${cut}&exported_at=not.is.null&photo1=not.is.null&select=id,photo1,photo2&limit=200`);
    const old = (q.ok ? await q.json() : []) as Json[];
    if (old.length) {
      const paths = old.flatMap((x) => [x.photo1, x.photo2]).map((v) => String(v ?? "")).filter((v) => v.startsWith("sb:")).map((v) => v.slice(3));
      await stDel(paths);
      const d = await db(`gns_exam_archive?id=in.(${old.map((x) => Number(x.id)).join(",")})`, { method: "PATCH", headers: { Prefer: "return=minimal" }, body: JSON.stringify({ photo1: null, photo2: null }) });
      if (d.ok) pruned = old.length;
    }
  } catch (e) { console.log("photoChores", String(e)); }
  return { moved, pruned };
}
type Ref = { photo: string; answers: Json[]; unit: string; at: string };

function out(obj: unknown, status: number, cors: Record<string, string>) {
  return new Response(JSON.stringify(obj), { status, headers: { ...cors, "content-type": "application/json" } });
}

function cleanId(v: unknown): string {
  return String(v ?? "").trim().slice(0, 80);
}

async function db(path: string, init: RequestInit = {}) {
  return await fetch(`${SB_URL}/rest/v1/${path}`, {
    ...init,
    headers: {
      apikey: SB_KEY,
      Authorization: `Bearer ${SB_KEY}`,
      "content-type": "application/json",
      ...(init.headers ?? {}),
    },
  });
}

async function loadHw(studentId: string): Promise<{ sheet: string; notes: Json[] } | null> {
  if (!studentId || !SB_URL || !SB_KEY) return null;
  const r = await db(`gns_handwriting?student_id=eq.${encodeURIComponent(studentId)}&select=sheet,notes`);
  if (!r.ok) return null;
  const rows = await r.json();
  if (!Array.isArray(rows) || !rows.length) return null;
  return { sheet: String(rows[0].sheet ?? ""), notes: Array.isArray(rows[0].notes) ? rows[0].notes : [] };
}

async function loadRefs(studentId: string, unit: string): Promise<Ref[]> {
  if (!studentId || !SB_URL || !SB_KEY) return [];
  const r = await db(`gns_exam_archive?student_id=eq.${encodeURIComponent(studentId)}&photo1=not.is.null&select=photo1,answers,unit_label,confirmed_at&order=confirmed_at.desc&limit=2`);
  if (!r.ok) return [];
  const rows = await r.json();
  for (const x of (Array.isArray(rows) ? rows : []) as Json[]) x.photo1 = await photoData(x.photo1);
  return (Array.isArray(rows) ? rows : []).map((x: Json) => ({
    photo: String(x.photo1 ?? ""), answers: Array.isArray(x.answers) ? x.answers as Json[] : [],
    unit: String(x.unit_label ?? unit ?? ""), at: String(x.confirmed_at ?? ""),
  })).filter((x) => x.photo);
}

function refText(refs: Ref[]): string {
  if (!refs.length) return "";
  const lines = ["[이 학생이 예전에 쓴 시험지 — 원장님이 확정한 답 포함]",
    "다음 사진(들)은 이 학생이 예전에 직접 푼 시험지다. 각 사진 아래 목록은 그 시험지에서 학생이 쓴 것으로 확인된 답이다.",
    "채점할 시험지에서 애매한 글자는 이 학생이 예전에 같은 숫자·기호를 어떻게 썼는지와 비교해 판독하라. 예전 시험지는 채점 대상이 아니다."];
  return lines.join("\n");
}
function refAnswers(ref: Ref): string {
  const list = ref.answers.slice(0, 60).map((a) => `${String(a.label ?? a.no ?? "")}: ${String(a.student_answer ?? "")}`).filter((t) => !/:\s*$/.test(t));
  return `(${ref.unit} · 확정된 학생 답) ` + (list.length ? list.join(" / ") : "목록 없음");
}

function imgPart(dataUrl: string) {
  const m = /^data:([^;,]+)[;,]/.exec(dataUrl);
  return { inlineData: { mimeType: m ? m[1] : "image/jpeg", data: dataUrl.replace(/^data:[^,]+,/, "").replace(/\s/g, "") } };
}

function hwText(hw: { sheet: string; notes: Json[] } | null): string {
  if (!hw) return "";
  const lines: string[] = [];
  if (hw.sheet) {
    lines.push(
      "[이 학생의 글씨 견본]",
      "바로 다음 사진은 이 학생이 칸마다 인쇄된 기호(0~9, 연산 기호, 문자 등)를 보고 직접 따라 쓴 글씨 견본이다.",
      "채점할 시험지에서 애매한 글자는 이 견본의 같은 기호 모양과 비교해 판독하라. 견본 사진은 채점 대상이 아니다.",
    );
  }
  const notes = hw.notes.slice(-15).filter((n) => n && (n as Json).truth);
  if (notes.length) {
    lines.push("[이 학생의 지난 판독 교정 기록 — 원장님이 확인한 결과]");
    for (const n of notes) {
      const a = String((n as Json).a ?? ""), b = String((n as Json).b ?? ""), t = String((n as Json).truth ?? "");
      lines.push(`- AI가 "${a}" / "${b}"(으)로 엇갈렸고, 실제로 학생이 쓴 것은 "${t}"`);
    }
  }
  return lines.join("\n");
}

/* 하루 사용량이 끝난 모델 — 다시 채워지는 시각(미국 태평양 자정 = 한국 오후 5시)까지 부르지 않는다 (따뜻한 인스턴스 안에서만 기억) */
const quotaOutUntil: Record<string, number> = {};
function nextPacificMidnight(): number {
  const now = new Date();
  const pt = new Date(now.toLocaleString("en-US", { timeZone: "America/Los_Angeles" }));
  const diff = now.getTime() - pt.getTime();
  const next = new Date(pt); next.setHours(24, 0, 0, 0);
  return next.getTime() + diff;
}
async function callGemini(key: string, model: string, parts: unknown[], schema: unknown, timeoutMs: number) {
  if ((quotaOutUntil[model] || 0) > Date.now()) throw new Error(`Gemini 429 하루 사용량 초과 (${model}) · 오후 5시에 다시 채워짐`);
  const generationConfig: Json = { temperature: 0.05, topP: 0.9, maxOutputTokens: 16384, responseMimeType: "application/json" };
  if (schema && typeof schema === "object") generationConfig.responseSchema = schema;
  /* 채점은 깊게 생각할 필요가 적다 — 생각 시간을 줄여 85초 시간 초과(502)를 막는다. 모델이 이 설정을 모르면 빼고 다시 보낸다 */
  if (/^gemini-3/.test(model)) generationConfig.thinkingConfig = { thinkingLevel: "low" };
  const ctl = new AbortController();
  const t = setTimeout(() => ctl.abort(), timeoutMs);
  try {
    for (let attempt = 0; attempt < 3; attempt++) {
      const r = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent`, {
        method: "POST",
        headers: { "content-type": "application/json", "x-goog-api-key": key },
        body: JSON.stringify({ contents: [{ role: "user", parts }], generationConfig }),
        signal: ctl.signal,
      });
      if (r.status === 400 && generationConfig.thinkingConfig) {
        const tx = await r.text().catch(() => "");
        if (/thinking/i.test(tx)) { delete generationConfig.thinkingConfig; attempt--; continue; }
        throw new Error(`Gemini 400 ${tx.slice(0, 160)}`);
      }
      /* 429 '하루 사용량 초과'는 기다려도 안 풀린다 — 다시 보내면 한도만 더 깎이니 바로 포기.
         503(붐빔)·분당 한도 429는 한 번만 잠깐 쉬었다 다시 보낸다 (예전엔 3번씩 보내 하루 한도를 빨리 썼다) */
      if (r.status === 429 || r.status === 503) {
        const tx = await r.clone().text().catch(() => "");
        if (r.status === 429 && /per ?day|PerDay|daily|exceeded your current quota/i.test(tx)) {
          quotaOutUntil[model] = nextPacificMidnight();
          throw new Error(`Gemini 429 하루 사용량 초과 (${model})`);
        }
        if (attempt < 1) { await new Promise((res) => setTimeout(res, 2500)); continue; }
      }
      const j = await r.json().catch(() => ({}));
      if (!r.ok) throw new Error(`Gemini ${r.status} ${(j as Json)?.error ? JSON.stringify((j as Json).error).slice(0, 160) : ""}`);
      const cand = (j as Json).candidates as Json[] | undefined;
      const ps = ((cand?.[0]?.content as Json)?.parts as Json[]) ?? [];
      const text = ps.map((p) => String(p.text ?? "")).join("").trim();
      return parseJson(text);
    }
    throw new Error("Gemini 재시도 실패");
  } finally {
    clearTimeout(t);
  }
}

/* ---------- 🤖 서버 Claude ---------- */
type Engine = { on: boolean; model: string; effort: string; effort_big: string; cap: number; down: string };
const EFFORTS = ["low", "medium", "high"];
async function loadEngine(): Promise<Engine> {
  const e: Engine = { on: false, model: "claude-sonnet-5-6", effort: "medium", effort_big: "low", cap: 200, down: "" };
  const r = await db("gns_ai_conf?key=in.(engine,health)&select=key,val").catch(() => null);
  if (!r || !r.ok) return e;
  for (const row of (await r.json().catch(() => [])) as Json[]) {
    const v = (row.val ?? {}) as Json;
    if (row.key === "engine") {
      e.on = v.on === true;
      if (/^claude-[a-z0-9.-]+$/.test(String(v.model ?? ""))) e.model = String(v.model);
      if (EFFORTS.includes(String(v.effort))) e.effort = String(v.effort);
      if (EFFORTS.includes(String(v.effort_big))) e.effort_big = String(v.effort_big);
      if (Number(v.cap) > 0) e.cap = Number(v.cap);
    } else if (row.key === "health" && Date.parse(String(v.until ?? "")) > Date.now()) e.down = String(v.why ?? "막힘").slice(0, 60);
  }
  return e;
}
/** 키가 틀렸거나 크레딧이 떨어진 것처럼 기다려도 안 풀리는 고장 — 20분 동안 Claude 를 부르지 않고 바로 PC 채점으로 넘긴다 */
async function engineDown(why: string) {
  await db("gns_ai_conf?key=eq.health", { method: "PATCH", headers: { Prefer: "return=minimal" },
    body: JSON.stringify({ val: { until: new Date(Date.now() + 20 * 60000).toISOString(), why }, updated_at: new Date().toISOString() }) }).catch(() => null);
}
/** 오늘(한국 시각) 부른 횟수 — 크레딧이 한꺼번에 새지 않게 하루 상한을 둔다 */
async function usedToday(): Promise<number> {
  const k = new Date(Date.now() + 9 * 3600e3).toISOString().slice(0, 10);
  const from = new Date(Date.parse(k + "T00:00:00Z") - 9 * 3600e3).toISOString();
  const r = await db(`gns_ai_usage?at=gte.${from}&select=id&limit=1`, { headers: { Prefer: "count=exact" } });
  await r.body?.cancel();
  if (!r.ok) throw new Error("사용량을 확인하지 못했습니다");
  return Number((r.headers.get("content-range") ?? "").split("/")[1]) || 0;
}
async function logUsage(row: Json) {
  await db("gns_ai_usage", { method: "POST", headers: { Prefer: "return=minimal" }, body: JSON.stringify(row) }).catch(() => null);
}
class ClaudeError extends Error { status: number; constructor(m: string, status = 502) { super(m); this.status = status; } }
async function callClaude(key: string, model: string, effort: string, content: unknown[], timeoutMs: number): Promise<{ json: Json; in_tok: number; out_tok: number }> {
  const ctl = new AbortController();
  const t = setTimeout(() => ctl.abort(), timeoutMs);
  const t0 = Date.now();
  try {
    for (let attempt = 0; ; attempt++) {
      const r = await fetch("https://api.anthropic.com/v1/messages", {
        method: "POST", signal: ctl.signal,
        headers: { "content-type": "application/json", "x-api-key": key, "anthropic-version": "2023-06-01" },
        body: JSON.stringify({ model, max_tokens: 20000, output_config: { effort }, messages: [{ role: "user", content }] }),
      });
      const d = await r.json().catch(() => ({})) as Json;
      if (!r.ok) {
        const msg = String(((d.error as Json) || {}).message ?? "").slice(0, 160);
        /* 붐빔(429·5xx·529)은 한 번만 잠깐 쉬었다 다시 */
        if ((r.status === 429 || r.status >= 500) && attempt < 1 && Date.now() - t0 < 40_000) { await new Promise((res) => setTimeout(res, 3000)); continue; }
        throw new ClaudeError(`Claude ${r.status} ${msg}`, r.status);
      }
      if (d.stop_reason === "refusal") throw new ClaudeError("Claude 가 채점을 거절했습니다");
      const text = ((d.content as Json[]) || []).filter((c) => c.type === "text").map((c) => String(c.text)).join("");
      const json = d.stop_reason === "max_tokens" ? null : parseJson(text);
      const u = (d.usage ?? {}) as Json;
      if (!json) throw new ClaudeError("Claude 응답을 끝까지 받지 못했습니다");
      return { json, in_tok: Number(u.input_tokens) || 0, out_tok: Number(u.output_tokens) || 0 };
    }
  } finally { clearTimeout(t); }
}

async function callOpenAI(key: string, model: string, prompt: string, images: string[], timeoutMs: number) {
  const ctl = new AbortController();
  const t = setTimeout(() => ctl.abort(), timeoutMs);
  try {
    const content: unknown[] = [{ type: "text", text: prompt }];
    for (const im of images) content.push({ type: "image_url", image_url: { url: im } });
    const r = await fetch("https://api.openai.com/v1/chat/completions", {
      method: "POST",
      headers: { "content-type": "application/json", Authorization: `Bearer ${key}` },
      body: JSON.stringify({ model, messages: [{ role: "user", content }], response_format: { type: "json_object" } }),
      signal: ctl.signal,
    });
    const j = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(`OpenAI ${r.status}`);
    const text = String(((j as Json).choices as Json[])?.[0]?.message ? (((j as Json).choices as Json[])[0].message as Json).content ?? "" : "");
    return parseJson(text);
  } finally {
    clearTimeout(t);
  }
}

function parseJson(text: string): Json | null {
  if (!text) return null;
  try { return JSON.parse(text); } catch { /* 아래에서 다시 */ }
  const m = text.match(/\{[\s\S]*\}/);
  if (m) { try { return JSON.parse(m[0]); } catch { /* 실패 */ } }
  return null;
}

function pts(v: unknown) { const n = Number(v); return Number.isInteger(n) ? String(n) : String(Math.round(n * 100) / 100); }
function keyLine(part: Json, it: Json): string {
  const no = String(part.id ?? "") + String(it.no ?? "");
  const acc = Array.isArray(it.accept) && it.accept.length ? ` (허용: ${(it.accept as unknown[]).join(", ")})` : "";
  const t = String(it.type ?? part.kind ?? "");
  if (t === "essay") {
    const rub = Array.isArray(it.rubric) ? (it.rubric as Json[]).map((r, i) => `(${i + 1}) ${r.text} ${pts(r.points)}점`).join(" ") : "";
    return `${no}) 서술형: ${it.prompt}\n   모범답안: ${it.model ?? ""}\n   핵심 요소: ${Array.isArray(it.keyPoints) ? (it.keyPoints as unknown[]).join(" / ") : ""}\n   채점기준: ${rub} (요소별 부분점수, 합계 ${pts(it.points)}점)`;
  }
  if (t === "arith") return `${no}) ${it.label} = ${it.answer}${acc}  [${pts(it.points)}점]`;
  if (t === "mc") {
    const ch = Array.isArray(it.choices) ? (it.choices as unknown[]) : [];
    return `${no}) [객관식] ${String(it.prompt ?? "").slice(0, 120)}\n   → 정답 번호: ${it.answer} (${ch[Number(it.answer) - 1] ?? ""})  학생은 답 칸에 번호(1~5)를 쓴다  [${pts(it.points)}점]`;
  }
  return `${no}) ${it.prompt}\n   → 정답: ${it.answer}${it.unit ? " " + it.unit : ""}${acc}  [${pts(it.points)}점]`;
}
function keyBlock(key: Json, sides: number[]): string {
  const pages = Array.isArray(key.pages) ? key.pages as Json[] : [];
  const out: string[] = [`[공식 정답표 · ${key.code} · ${pages.length}쪽 중 ${sides.join("·")}쪽 대조]`];
  sides.forEach((sd) => {
    const p = pages[sd - 1];
    if (!p) return;
    out.push(`===== ${p.label ?? sd + "쪽"} =====`);
    for (const part of (p.parts as Json[]) ?? []) {
      out.push(`[${part.id ? "PART " + part.id + " " : ""}${part.name ?? ""}]`);
      for (const it of (part.items as Json[]) ?? []) out.push(keyLine(part, it));
    }
  });
  return out.join("\n");
}
function skeleton(key: Json): Json {
  const pages = (Array.isArray(key.pages) ? key.pages as Json[] : []).map((p) => ({
    label: p.label,
    parts: ((p.parts as Json[]) ?? []).map((part) => ({
      id: part.id ?? "", name: part.name ?? "", kind: part.kind ?? "",
      items: ((part.items as Json[]) ?? []).map((it) => ({ no: it.no, type: it.type, points: it.points, topic: it.topic ?? "" })),
    })),
  }));
  return { code: key.code, unit: key.unit, stage: key.stage, version: key.version, label: key.label, points: key.points, minutes: key.minutes ?? null, pages };
}
async function loadKey(code: string): Promise<Json | null> {
  const r = await db(`gns_exam_keys?code=eq.${encodeURIComponent(code)}&select=key`);
  if (!r.ok) return null;
  const rows = await r.json();
  return Array.isArray(rows) && rows.length ? rows[0].key as Json : null;
}

const READ_SCHEMA = {
  type: "OBJECT",
  properties: {
    items: {
      type: "ARRAY",
      items: {
        type: "OBJECT",
        properties: {
          no: { type: "INTEGER" },
          page: { type: "INTEGER" },
          part: { type: "STRING" },
          student_answer: { type: "STRING" },
          confidence: { type: "NUMBER", description: "이 문항 판독 확신도 0~1" },
        },
        required: ["no", "student_answer"],
      },
    },
  },
  required: ["items"],
};

Deno.serve(async (req: Request) => {
  const origin = req.headers.get("origin") ?? "";
  const cors: Record<string, string> = {
    "Access-Control-Allow-Origin": ALLOW.includes(origin) ? origin : ALLOW[0],
    "Access-Control-Allow-Headers": "content-type, apikey, authorization, x-client-info",
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    Vary: "Origin",
  };
  if (req.method === "OPTIONS") return new Response("ok", { headers: cors });
  if (req.method !== "POST") return out({ error: "POST only" }, 405, cors);
  const raw = await req.text();
  if (raw.length > 14_000_000) return out({ error: "요청이 너무 큽니다" }, 413, cors);
  let body: Json;
  try { body = JSON.parse(raw); } catch { return out({ error: "잘못된 요청 형식" }, 400, cors); }
  const action = String(body.action ?? "grade");
  /* 다른 웹사이트(브라우저)에서 온 요청은 막는다. 예외: 원장님 PC의 비상 채점 도구(브라우저가 아니라 Origin 없음)가
     원장님 코드를 들고 부르는 rescue-list / rescue-get / rescue-done 만 받는다 (코드 확인은 아래에서) */
  const pcTool = origin === "" && /^rescue-(list|get|done)$/.test(action);
  if (!ALLOW.includes(origin) && !pcTool) return out({ error: "허용되지 않은 사이트에서 온 요청입니다" }, 403, cors);

  /* ---------- 글씨 견본 저장 (덮어쓰기만 · 읽어 가는 길은 없다) ---------- */
  if (action === "hw-save") {
    const sid = cleanId(body.student_id);
    const sheet = String(body.image ?? "");
    if (!sid) return out({ error: "학생이 필요합니다" }, 400, cors);
    if (!/^data:image\/(jpeg|png|webp);base64,/.test(sheet) || sheet.length > 1_500_000) return out({ error: "견본 사진 형식·크기를 확인해 주세요 (1.5MB 이하 JPEG)" }, 400, cors);
    const r = await db("gns_handwriting?on_conflict=student_id", {
      method: "POST",
      headers: { Prefer: "resolution=merge-duplicates,return=minimal" },
      body: JSON.stringify({ student_id: sid, student_name: String(body.student_name ?? "").slice(0, 40), sheet, updated_at: new Date().toISOString() }),
    });
    if (!r.ok) return out({ error: "저장 실패 " + r.status }, 500, cors);
    return out({ ok: true }, 200, cors);
  }

  /* ---------- 판독 교정 기록 추가 ---------- */
  if (action === "hw-note") {
    const sid = cleanId(body.student_id);
    const notes = Array.isArray(body.notes) ? body.notes.slice(0, 10) : [];
    if (!sid || !notes.length) return out({ error: "학생·기록이 필요합니다" }, 400, cors);
    const clean = notes.map((n: Json) => ({
      a: String(n.a ?? "").slice(0, 40), b: String(n.b ?? "").slice(0, 40), truth: String(n.truth ?? "").slice(0, 40),
      unit: String(n.unit ?? "").slice(0, 40), at: new Date().toISOString(),
    })).filter((n) => n.truth);
    if (!clean.length) return out({ ok: true, added: 0 }, 200, cors);
    const cur = await loadHw(sid);
    const merged = [...(cur?.notes ?? []), ...clean].slice(-40);
    const r = await db("gns_handwriting?on_conflict=student_id", {
      method: "POST",
      headers: { Prefer: "resolution=merge-duplicates,return=minimal" },
      body: JSON.stringify({ student_id: sid, notes: merged, updated_at: new Date().toISOString() }),
    });
    if (!r.ok) return out({ error: "기록 실패 " + r.status }, 500, cors);
    return out({ ok: true, added: clean.length }, 200, cors);
  }

  /* ---------- 견본 등록 현황 (사진은 내보내지 않음) ---------- */
  if (action === "hw-status") {
    const ids = (Array.isArray(body.student_ids) ? body.student_ids : []).map(cleanId).filter(Boolean).slice(0, 80);
    if (!ids.length) return out({ items: [] }, 200, cors);
    const list = ids.map((i) => `"${i.replace(/"/g, "")}"`).join(",");
    const r = await db(`gns_handwriting?student_id=in.(${encodeURIComponent(list)})&select=student_id,updated_at,notes,sheet`);
    if (!r.ok) return out({ error: "조회 실패 " + r.status }, 500, cors);
    const rows = await r.json();
    return out({
      items: (rows as Json[]).map((x) => ({
        student_id: x.student_id, updated_at: x.updated_at,
        has_sheet: !!x.sheet, notes: Array.isArray(x.notes) ? x.notes.length : 0,
      })),
    }, 200, cors);
  }

  /* ---------- 확정된 시험지 보관 (시험장에서 확정할 때 자동 호출) ---------- */
  /* ---------- 📷 학생 앱 성적표: 내 시험지 사진 (로그인 토큰으로 본인 확인 · 정답은 보내지 않는다) ---------- */
  if (action === "student-photos" || action === "photo-chores") {
    if (action === "photo-chores") return out({ ok: true, ...(await photoChores(true)) }, 200, cors);
    const tok = String(body.token ?? "").trim().slice(0, 200);
    if (!tok) return out({ error: "INVALID_TOKEN" }, 401, cors);
    const sr = await db("rpc/gns_session_sid", { method: "POST", body: JSON.stringify({ p_token: tok }) });
    const sid = cleanId(sr.ok ? await sr.json() : "");
    if (!sid) return out({ error: "INVALID_TOKEN" }, 401, cors);
    if (!sid || sid === "principal") return out({ ok: true, items: [] }, 200, cors);
    const unit = cleanId(body.unit);
    const r = await db(`gns_exam_archive?student_id=eq.${encodeURIComponent(sid)}&photo1=not.is.null${unit ? "&unit=eq." + encodeURIComponent(unit) : ""}&select=id,student_id,unit,unit_label,stage,score,confirmed_at,photo1,photo2,answers&order=confirmed_at.desc&limit=30`);
    let rows = (r.ok ? await r.json() : []) as Json[];
    rows = await Promise.all(rows.map((x) => String(x.photo1 ?? "").startsWith("data:") || String(x.photo2 ?? "").startsWith("data:") ? toStore(x) : Promise.resolve(x)));
    const paths = rows.flatMap((x) => [x.photo1, x.photo2]).map((v) => String(v ?? "")).filter((v) => v.startsWith("sb:")).map((v) => v.slice(3));
    const signed = await stSign(paths, 900);
    const items = rows.map((x) => ({
      id: x.id, unit: x.unit, unit_label: x.unit_label, stage: x.stage, score: x.score, at: x.confirmed_at,
      urls: [x.photo1, x.photo2].map((v) => String(v ?? "")).filter((v) => v.startsWith("sb:")).map((v) => signed[v.slice(3)] || "").filter(Boolean),
      /* 사진 위에 ⭕·❌ 를 그리는 데 필요한 것만 — 학생 답·정답은 보내지 않는다 */
      marks: (Array.isArray(x.answers) ? x.answers as Json[] : []).map((a) => ({ label: a.label, img: a.img, box: a.box, ok: !!a.ok, points: a.points ?? null, max: a.max ?? null })),
    })).filter((x) => x.urls.length);
    return out({ ok: true, items }, 200, cors);
  }

  if (action === "archive-add") {
    const sid = cleanId(body.student_id);
    const p1 = String(body.photo1 ?? ""), p2 = String(body.photo2 ?? "");
    const okImg = (v: string) => !v || (/^data:image\/(jpeg|png|webp);base64,/.test(v) && v.length < 3_000_000);
    if (!sid || !p1 || !okImg(p1) || !okImg(p2)) return out({ error: "학생·사진을 확인해 주세요" }, 400, cors);
    const answers = (Array.isArray(body.answers) ? body.answers : []).slice(0, 80).map((a: Json) => ({
      label: String(a.label ?? a.no ?? "").slice(0, 12), no: Number(a.no) || 0, student_answer: String(a.student_answer ?? "").slice(0, 60),
      correct_answer: String(a.correct_answer ?? "").slice(0, 60), ok: !!a.ok,
      /* 서술형 부분점수 — 받은 점수·배점·요소별 충족(①○ ②×) */
      points: Number.isFinite(Number(a.points)) && a.points !== null && a.points !== undefined ? Math.max(0, Math.min(1000, Number(a.points))) : null,
      max: Number.isFinite(Number(a.max)) && a.max !== null && a.max !== undefined ? Math.max(0, Math.min(1000, Number(a.max))) : null,
      steps: a.steps ? String(a.steps).slice(0, 80) : undefined,
      /* 답 칸 위치(사진 기준 0~1000) — 성적표에서 사진 위에 O·✓ 를 그린다 */
      img: Number(a.img) === 2 ? 2 : 1,
      box: Array.isArray(a.box) && a.box.length === 4 && a.box.every((v: unknown) => typeof v === "number" && v >= 0 && v <= 1000) ? (a.box as number[]).map((v) => Math.round(v)) : null,
      /* 📊 정확도 기록 — AI가 처음 매긴 O/X 와 최종을 정한 쪽(ai·vote·auto·t=원장님) */
      ai: typeof a.ai === "boolean" ? a.ai : undefined,
      by: ["ai", "vote", "auto", "t"].includes(String(a.by)) ? String(a.by) : undefined,
    }));
    const r = await db("gns_exam_archive", {
      method: "POST", headers: { Prefer: "return=representation" },
      body: JSON.stringify({
        student_id: sid, student_name: String(body.student_name ?? "").slice(0, 40), unit: String(body.unit ?? "").slice(0, 40),
        unit_label: String(body.unit_label ?? "").slice(0, 80), stage: String(body.stage ?? "").slice(0, 20),
        score: Number.isFinite(Number(body.score)) ? Math.round(Number(body.score)) : null, answers, photo1: p1, photo2: p2 || null,
        exam_code: body.exam_code ? String(body.exam_code).slice(0, 60) : null,
      }),
    });
    if (!r.ok) return out({ error: "보관 실패 " + r.status }, 500, cors);
    const rows = await r.json().catch(() => []);
    const row0 = Array.isArray(rows) && rows[0] ? rows[0] as Json : null;
    if (row0) { try { await toStore(row0); } catch (e) { console.log("toStore", String(e)); } }   /* 사진은 창고로 — 실패하면 DB에 그대로 남는다 */
    photoChores().catch(() => {});
    return out({ ok: true, id: row0 ? row0.id : null }, 200, cors);
  }

  /* ---------- 회차 정답표: 문항 구성(정답 없음) ---------- */
  if (action === "key-plan") {
    const code = cleanId(body.code);
    const key = code ? await loadKey(code) : null;
    if (!key) return out({ error: "NO_KEY · 이 회차의 정답표가 아직 서버에 없습니다 (" + code + ")" }, 404, cors);
    return out({ plan: skeleton(key) }, 200, cors);
  }
  if (action === "key-list") {
    const unit = cleanId(body.unit), stage = cleanId(body.stage);
    const r = await db(`gns_exam_keys?unit=eq.${encodeURIComponent(unit)}&stage=eq.${encodeURIComponent(stage)}&select=code,version&order=version.asc`);
    return out({ items: r.ok ? await r.json() : [] }, 200, cors);
  }
  /* ---------- 📄 답지 인쇄용 회차 정답표 전체 (GNS_STAFF_CODE 필요 · 2026-12-16) ---------- */
  if (action === "key-get") {
    const sc = Deno.env.get("GNS_STAFF_CODE") ?? "";
    if (!sc) return out({ error: "NO_STAFF_CODE · Supabase 비밀값 GNS_STAFF_CODE 를 먼저 정해 주세요" }, 503, cors);
    if (String(body.staff_code ?? "") !== sc) return out({ error: "원장님 코드가 맞지 않습니다" }, 401, cors);
    const code = cleanId(body.code);
    const key = code ? await loadKey(code) : null;
    if (!key) return out({ error: "NO_KEY · 이 회차의 정답표가 아직 서버에 없습니다 (" + code + ")" }, 404, cors);
    return out({ key }, 200, cors);
  }
  if (action === "keys-upload") {
    const code = Deno.env.get("GNS_STAFF_CODE") ?? "";
    if (!code) return out({ error: "NO_STAFF_CODE · Supabase 비밀값 GNS_STAFF_CODE 를 먼저 정해 주세요" }, 503, cors);
    if (String(body.staff_code ?? "") !== code) return out({ error: "원장님 코드가 맞지 않습니다" }, 401, cors);
    const items = (Array.isArray(body.items) ? body.items : []).slice(0, 120).filter((k: Json) => k && typeof k.code === "string" && Array.isArray(k.pages));
    if (!items.length) return out({ error: "올릴 정답표가 없습니다" }, 400, cors);
    const rows = items.map((k: Json) => ({ code: String(k.code).slice(0, 60), unit: String(k.unit ?? "").slice(0, 40), stage: String(k.stage ?? "").slice(0, 20), version: Number(k.version) || 0, key: k, updated_at: new Date().toISOString() }));
    const r = await db("gns_exam_keys?on_conflict=code", { method: "POST", headers: { Prefer: "resolution=merge-duplicates,return=minimal" }, body: JSON.stringify(rows) });
    if (!r.ok) return out({ error: "정답표 저장 실패 " + r.status + " " + (await r.text()).slice(0, 120) }, 500, cors);
    return out({ ok: true, saved: rows.length }, 200, cors);
  }

  /* ---------- 태블릿 인쇄용 시험지 (GNS_STAFF_CODE 필요) ---------- */
  if (action === "sheets-upload" || action === "sheet-list" || action === "sheet-get") {
    const code = Deno.env.get("GNS_STAFF_CODE") ?? "";
    if (!code) return out({ error: "NO_STAFF_CODE · Supabase 비밀값 GNS_STAFF_CODE 를 먼저 정해 주세요" }, 503, cors);
    if (String(body.staff_code ?? "") !== code) return out({ error: "원장님 코드가 맞지 않습니다" }, 401, cors);
    if (action === "sheets-upload") {
      const HIDE = ["answer", "accept", "why", "model", "keyPoints", "rubric"];
      const items = (Array.isArray(body.items) ? body.items : []).slice(0, 120).filter((k: Json) => k && typeof k.code === "string" && Array.isArray(k.pages));
      if (!items.length) return out({ error: "올릴 시험지가 없습니다" }, 400, cors);
      const rows = items.map((k: Json) => {
        const clean = JSON.parse(JSON.stringify(k), (key, val) => (HIDE.includes(key) ? undefined : val));
        return { code: String(k.code).slice(0, 60), unit: String(k.unit ?? "").slice(0, 40), stage: String(k.stage ?? "").slice(0, 20), version: Number(k.version) || 0, grade: String(k.grade ?? "").slice(0, 10), sheet: clean, updated_at: new Date().toISOString() };
      });
      const r = await db("gns_exam_sheets?on_conflict=code", { method: "POST", headers: { Prefer: "resolution=merge-duplicates,return=minimal" }, body: JSON.stringify(rows) });
      if (!r.ok) return out({ error: "시험지 저장 실패 " + r.status + " " + (await r.text()).slice(0, 120) }, 500, cors);
      return out({ ok: true, saved: rows.length }, 200, cors);
    }
    if (action === "sheet-list") {
      /* Supabase REST 는 한 번에 최대 1,000줄만 준다 — 시험지가 5,000장이 넘으므로 끝까지 나눠 받는다 */
      const all: Json[] = [];
      for (let off = 0; off < 100000;) {
        const r = await db(`gns_exam_sheets?select=code,unit,stage,version,grade,tag:sheet->>tag,title:sheet->>title&order=code.asc&limit=1000&offset=${off}`);
        if (!r.ok) return out({ error: "조회 실패 " + r.status }, 500, cors);
        const page = await r.json();
        if (!Array.isArray(page) || !page.length) break;
        all.push(...(page as Json[]));
        off += page.length;
      }
      return out({ items: all }, 200, cors);
    }
    const c = cleanId(body.code);
    const r = await db(`gns_exam_sheets?code=eq.${encodeURIComponent(c)}&select=sheet`);
    const rows = r.ok ? await r.json() : [];
    if (!Array.isArray(rows) || !rows.length) return out({ error: "없는 시험지 (" + c + ")" }, 404, cors);
    return out({ sheet: rows[0].sheet }, 200, cors);
  }

  /* ---------- 원장님 PC 내려받기 (GNS_STAFF_CODE 필요) ---------- */
  if (action === "archive-list" || action === "archive-get" || action === "archive-mark" || action === "archive-edit") {
    const code = Deno.env.get("GNS_STAFF_CODE") ?? "";
    if (!code) return out({ error: "NO_STAFF_CODE · Supabase 비밀값 GNS_STAFF_CODE 를 먼저 정해 주세요" }, 503, cors);
    if (String(body.staff_code ?? "") !== code) return out({ error: "원장님 코드가 맞지 않습니다" }, 401, cors);
    if (action === "archive-list") {
      const all = body.all === true;
      const r = await db(`gns_exam_archive?select=id,student_id,student_name,unit,unit_label,stage,score,confirmed_at,exported_at${all ? "" : "&exported_at=is.null&photo1=not.is.null"}&order=confirmed_at.asc&limit=500`);
      if (!r.ok) return out({ error: "조회 실패 " + r.status }, 500, cors);
      return out({ items: await r.json() }, 200, cors);
    }
    if (action === "archive-get") {
      const id = Number(body.id);
      if (!Number.isFinite(id)) return out({ error: "id 필요" }, 400, cors);
      const r = await db(`gns_exam_archive?id=eq.${id}&select=*`);
      const rows = r.ok ? await r.json() : [];
      if (!Array.isArray(rows) || !rows.length) return out({ error: "없는 시험지" }, 404, cors);
      rows[0].photo1 = (await photoData(rows[0].photo1)) || null;
      rows[0].photo2 = (await photoData(rows[0].photo2)) || null;
      return out({ item: rows[0] }, 200, cors);
    }
    /* ✏️ archive-edit: 성적표 시험지 검토에서 원장님이 문항 채점(맞음·부분점수·틀림)과 점수를 고친다 */
    if (action === "archive-edit") {
      const id = Number(body.id);
      if (!Number.isFinite(id)) return out({ error: "id 필요" }, 400, cors);
      const g = await db(`gns_exam_archive?id=eq.${id}&select=answers,score`);
      const rows = g.ok ? await g.json() : [];
      if (!Array.isArray(rows) || !rows.length) return out({ error: "없는 시험지" }, 404, cors);
      const answers = Array.isArray(rows[0].answers) ? rows[0].answers as Json[] : [];
      const edits = (Array.isArray(body.edits) ? body.edits : []).slice(0, 80) as Json[];
      for (const e of edits) {
        const i = Number(e.i);
        if (!Number.isInteger(i) || i < 0 || i >= answers.length) continue;
        const a = answers[i];
        if (a.ai_ok === undefined) { a.ai_ok = !!a.ok; a.ai_points = a.points ?? null; }
        a.ok = !!e.ok;
        if (e.points !== null && e.points !== undefined && Number.isFinite(Number(e.points))) a.points = Math.max(0, Math.min(1000, Number(e.points)));
        a.ed = true;
      }
      const score = Number.isFinite(Number(body.score)) ? Math.max(0, Math.min(1000, Math.round(Number(body.score)))) : rows[0].score;
      const r = await db(`gns_exam_archive?id=eq.${id}`, { method: "PATCH", headers: { Prefer: "return=minimal" }, body: JSON.stringify({ answers, score }) });
      if (!r.ok) return out({ error: "저장 실패 " + r.status }, 500, cors);
      return out({ ok: true, score, answers }, 200, cors);
    }
    // archive-mark: PC로 옮겼다고 표시하고, 학생마다 최근 KEEP_REF 장을 뺀 나머지 사진은 비운다
    const ids = (Array.isArray(body.ids) ? body.ids : []).map(Number).filter(Number.isFinite).slice(0, 500);
    if (!ids.length) return out({ ok: true, marked: 0 }, 200, cors);
    const now = new Date().toISOString();
    const r = await db(`gns_exam_archive?id=in.(${ids.join(",")})`, { method: "PATCH", headers: { Prefer: "return=representation" }, body: JSON.stringify({ exported_at: now }) });
    if (!r.ok) return out({ error: "표시 실패 " + r.status }, 500, cors);
    const marked = await r.json();
    /* 📷 2026-12-21: 사진은 창고(Storage)에 보관 기간 동안 남겨 학생 앱에서 본다 — 내려받았다고 바로 지우지 않는다 (지우기는 photoChores) */
    const sids: string[] = [];
    let pruned = 0;
    for (const s of sids) {
      const k = await db(`gns_exam_archive?student_id=eq.${encodeURIComponent(s)}&photo1=not.is.null&select=id&order=confirmed_at.desc&offset=${KEEP_REF}&limit=1000`);
      const old = k.ok ? (await k.json() as Json[]).map((x) => Number(x.id)) : [];
      if (!old.length) continue;
      const del = await db(`gns_exam_archive?id=in.(${old.join(",")})&exported_at=not.is.null`, { method: "PATCH", headers: { Prefer: "return=representation" }, body: JSON.stringify({ photo1: null, photo2: null }) });
      if (del.ok) pruned += (await del.json() as Json[]).length;
    }
    return out({ ok: true, marked: (marked as Json[]).length, pruned }, 200, cors);
  }

  /* ---------- 🆘 비상 채점 (사무실 1층 채점 로봇 · 원장님 PC의 Claude) ----------
     Gemini가 자동 재시도까지 모두 실패한 시험지를 대기줄(gns_grade_rescue)에 올려 두면,
     원장님 PC의 Claude(Claude Code 구독 · 유료 API 아님)가 같은 채점 지시문·사진으로 채점해 결과를 돌려준다.
     · rescue-add / rescue-poll : 태블릿(시험장)이 부른다 — 원장님 코드 없음. id는 추측할 수 없는 UUID.
     · rescue-list / rescue-get / rescue-done : 원장님 PC 채점 도구가 부른다 — GNS_STAFF_CODE 필요. */
  if (action === "rescue-add") {
    const imgsR = (Array.isArray(body.images) ? body.images : []).map((x) => String(x));
    const okImg = (v: string) => /^data:image\/(jpeg|png|webp);base64,/.test(v) && v.length < 4_000_000;
    if (!imgsR.length || imgsR.length > 2 || !imgsR.every(okImg)) return out({ error: "사진은 1~2장이어야 합니다" }, 400, cors);
    let promptR = body.prompt;
    if (typeof body.exam_code === "string" && body.exam_code) {
      const vk = await loadKey(cleanId(body.exam_code));
      if (!vk) return out({ error: "NO_KEY · 이 회차의 정답표가 아직 서버에 없습니다 (" + body.exam_code + ")" }, 404, cors);
      const sidesR = (Array.isArray(body.sides) ? body.sides : [1, 2]).map(Number).filter((n: number) => n === 1 || n === 2);
      if (typeof promptR === "string") promptR = promptR.replace("{{KEY}}", keyBlock(vk, sidesR.length ? sidesR : [1, 2]));
    }
    if (typeof promptR !== "string" || !promptR || promptR.length > 200_000) return out({ error: "prompt 가 필요합니다" }, 400, cors);
    const w = await db("gns_grade_rescue?status=eq.wait&select=id");
    if (w.ok && (await w.json() as Json[]).length >= 200) return out({ error: "비상 채점 대기줄이 가득 찼습니다 (200장)" }, 429, cors);
    const id = crypto.randomUUID();
    const r = await db("gns_grade_rescue", {
      method: "POST", headers: { Prefer: "return=minimal" },
      body: JSON.stringify({
        id, status: "wait", prompt: promptR, schema: body.schema && typeof body.schema === "object" ? body.schema : null, images: imgsR,
        student_id: cleanId(body.student_id), student_name: String(body.student_name ?? "").slice(0, 40),
        unit: String(body.unit ?? "").slice(0, 40), unit_label: String(body.unit_label ?? "").slice(0, 80),
        stage: String(body.stage ?? "").slice(0, 20), exam_code: body.exam_code ? String(body.exam_code).slice(0, 60) : null,
        reason: String(body.reason ?? "").slice(0, 200),
      }),
    });
    if (!r.ok) return out({ error: "대기줄 저장 실패 " + r.status + " " + (await r.text()).slice(0, 120) }, 500, cors);
    /* 2주 지난 줄은 정리 */
    db(`gns_grade_rescue?created_at=lt.${new Date(Date.now() - 14 * 864e5).toISOString()}`, { method: "DELETE" }).catch(() => null);
    return out({ ok: true, id }, 200, cors);
  }
  if (action === "rescue-poll") {
    const ids = (Array.isArray(body.ids) ? body.ids : []).map((x: unknown) => cleanId(x)).filter((x: string) => /^[0-9a-f-]{36}$/.test(x)).slice(0, 30);
    if (!ids.length) return out({ items: [] }, 200, cors);
    const r = await db(`gns_grade_rescue?id=in.(${ids.join(",")})&select=id,status,result,model,note,done_at`);
    return out({ items: r.ok ? await r.json() : [] }, 200, cors);
  }
  if (action === "rescue-list" || action === "rescue-get" || action === "rescue-done" || action === "rescue-count") {
    if (action === "rescue-count") {
      /* 사무실 화면용 — 건수만 (원장님 코드 없이) */
      const r = await db("gns_grade_rescue?select=status,done_at&order=created_at.desc&limit=500");
      const rows = r.ok ? await r.json() as Json[] : [];
      const today = new Date(Date.now() + 9 * 3600e3).toISOString().slice(0, 10);
      return out({
        wait: rows.filter((x) => x.status === "wait").length,
        done_today: rows.filter((x) => x.status === "done" && String(x.done_at ?? "") && new Date(Date.parse(String(x.done_at)) + 9 * 3600e3).toISOString().slice(0, 10) === today).length,
      }, 200, cors);
    }
    const code = Deno.env.get("GNS_STAFF_CODE") ?? "";
    if (!code) return out({ error: "NO_STAFF_CODE · Supabase 비밀값 GNS_STAFF_CODE 를 먼저 정해 주세요" }, 503, cors);
    if (String(body.staff_code ?? "") !== code) return out({ error: "원장님 코드가 맞지 않습니다" }, 401, cors);
    if (action === "rescue-list") {
      const r = await db("gns_grade_rescue?status=eq.wait&select=id,student_name,unit,unit_label,stage,exam_code,created_at,reason&order=created_at.asc&limit=50");
      return out({ items: r.ok ? await r.json() : [] }, 200, cors);
    }
    const id = cleanId(body.id);
    if (!/^[0-9a-f-]{36}$/.test(id)) return out({ error: "id 필요" }, 400, cors);
    if (action === "rescue-get") {
      const r = await db(`gns_grade_rescue?id=eq.${id}&select=*`);
      const rows = r.ok ? await r.json() : [];
      if (!Array.isArray(rows) || !rows.length) return out({ error: "없는 시험지" }, 404, cors);
      return out({ item: rows[0] }, 200, cors);
    }
    const res = body.result as Json | undefined;
    const failNote = typeof body.fail === "string" ? body.fail.slice(0, 200) : "";
    if (!failNote && !(res && Array.isArray(res.items))) return out({ error: "result.items 가 필요합니다" }, 400, cors);
    const r = await db(`gns_grade_rescue?id=eq.${id}`, {
      method: "PATCH", headers: { Prefer: "return=minimal" },
      body: JSON.stringify(failNote
        ? { status: "fail", note: failNote, done_at: new Date().toISOString(), images: null }
        : { status: "done", result: res, model: String(body.model ?? "claude").slice(0, 60), note: String(body.note ?? "").slice(0, 200), done_at: new Date().toISOString(), images: null }),
    });
    if (!r.ok) return out({ error: "저장 실패 " + r.status }, 500, cors);
    return out({ ok: true }, 200, cors);
  }

  /* ---------- 🤖 서버 Claude 를 쓸 수 있나 (시험장이 5분마다 묻는다 — 참·거짓과 모델 이름만) ---------- */
  if (action === "engine") {
    const eng = await loadEngine();
    const has = /^sk-ant-/.test(Deno.env.get("ANTHROPIC_API_KEY") ?? "");
    return out({ claude: eng.on && has && !eng.down, on: eng.on, key: has, down: eng.down, model: eng.model }, 200, cors);
  }

  /* ---------- 🤖 Claude 채점 ----------
     서버 비밀값의 키로 부른다. (예전처럼 원장님 PC 브라우저가 키를 실어 보내면 그 키를 쓰고, 저장·기록하지 않는다)
     정답표는 서버에서만 채워 넣는다 (브라우저에 정답이 내려가지 않게). */
  if (action === "claude-grade") {
    const own = String(body.claude_key ?? "");
    const byDevice = /^sk-ant-/.test(own);
    const eng = await loadEngine();
    const ckey = byDevice ? own : (Deno.env.get("ANTHROPIC_API_KEY") ?? "");
    /* 켜기 전에 점검 화면(grade-check.html)에서 원장님 코드로 시험해 볼 수 있다 */
    const scode = Deno.env.get("GNS_STAFF_CODE") ?? "";
    const testing = !!scode && String(body.staff_code ?? "") === scode;
    if (!byDevice) {
      if (!(eng.on || testing) || !/^sk-ant-/.test(ckey)) return out({ error: "NO_CLAUDE · 서버 Claude 채점이 꺼져 있습니다" }, 503, cors);
      if (eng.down && !testing) return out({ error: "NO_CLAUDE · " + eng.down }, 503, cors);
    }
    let cprompt = body.prompt;
    let ckeyObj: Json | null = null;
    if (typeof body.exam_code === "string" && body.exam_code) {
      ckeyObj = await loadKey(cleanId(body.exam_code));
      if (!ckeyObj) return out({ error: "NO_KEY · 이 회차의 정답표가 아직 서버에 없습니다 (" + body.exam_code + ")" }, 404, cors);
      const sides = (Array.isArray(body.sides) ? body.sides : [1, 2]).map(Number).filter((n: number) => n === 1 || n === 2);
      if (typeof cprompt === "string") cprompt = cprompt.replace("{{KEY}}", keyBlock(ckeyObj, sides.length ? sides : [1, 2]));
    }
    if (typeof cprompt !== "string" || cprompt.length > 200_000) return out({ error: "prompt 가 필요합니다" }, 400, cors);
    /* ✍️ 학생 필체 메모 — 클라이언트가 프롬프트에 이미 넣었으면 그대로 두고, 아니면 여기서 붙인다 */
    const chnote = String(body.handwriting_note ?? "").replace(/\s+/g, " ").trim().slice(0, 240);
    if (chnote && !cprompt.includes("이 학생 필체 특징:")) cprompt += `\n· 이 학생 필체 특징: ${chnote} — 이 특징을 감안해 숫자와 수식을 판독하세요`;
    const cimgs = Array.isArray(body.images) ? body.images.map((x) => String(x)).slice(0, 2) : [];
    if (!cimgs.length || !cimgs.every((v) => /^data:image\/(jpeg|png|webp)[;,]/.test(v))) return out({ error: "사진이 없습니다" }, 400, cors);
    if (!byDevice) {
      const n = await usedToday().catch(() => -1);
      if (n < 0) return out({ error: "NO_CLAUDE · 사용량을 확인하지 못했습니다" }, 503, cors);
      if (n >= eng.cap) return out({ error: "NO_CLAUDE · 오늘 서버 Claude 상한(" + eng.cap + "번)을 다 썼습니다" }, 503, cors);
    }
    const cmodel = byDevice && /^claude-[a-z0-9.-]+$/.test(String(body.claude_model ?? "")) ? String(body.claude_model) : eng.model;
    const big = Number(body.n_items) > 24;   /* 문항이 많으면 생각을 줄여 서버 제한 시간 안에 끝낸다 */
    const hwc = body.use_handwriting === false ? "" : hwText(await loadHw(cleanId(body.student_id)).catch(() => null));
    const content: unknown[] = cimgs.map((im) => {
      const m = /^data:([^;,]+)[;,]/.exec(im);
      return { type: "image", source: { type: "base64", media_type: m ? m[1] : "image/jpeg", data: im.replace(/^data:[^,]+,/, "").replace(/\s/g, "") } };
    });
    content.push({ type: "text", text: cprompt + (hwc ? "\n\n" + hwc.replace(/바로 다음 사진은[^\n]*\n?/, "") : "") +
      "\n\n반드시 아래 JSON 스키마를 따르는 JSON 객체 하나만 답한다. 다른 말은 쓰지 않는다. 줄바꿈·들여쓰기 없이 붙여 쓴다.\n" + JSON.stringify(body.schema ?? {}) });
    const t1 = Date.now();
    const log = { kind: ["grade", "regrade", "read"].includes(String(body.kind)) ? String(body.kind) : "grade", model: cmodel, exam_code: body.exam_code ? String(body.exam_code).slice(0, 60) : null };
    try {
      const c = await callClaude(ckey, cmodel, big ? eng.effort_big : eng.effort, content, 135_000);
      if (!byDevice) await logUsage({ ...log, in_tok: c.in_tok, out_tok: c.out_tok, ms: Date.now() - t1, ok: true });
      return out({ primary: c.json, model: cmodel, plan: ckeyObj ? skeleton(ckeyObj) : undefined, second: null, second_model: "" }, 200, cors);
    } catch (err) {
      const msg = String((err as Error)?.message ?? err).slice(0, 180), st = Number((err as ClaudeError)?.status) || 0;
      if (!byDevice) {
        await logUsage({ ...log, ms: Date.now() - t1, ok: false, err: msg });
        if (st === 401 || st === 403) await engineDown("Claude 키가 맞지 않습니다");
        else if (/credit|balance|billing|spend|usage limit/i.test(msg)) await engineDown("Claude API 크레딧이 없습니다");
      }
      return out({ error: /^Claude/.test(msg) ? msg : "Claude " + msg }, 502, cors);
    }
  }

  if (action !== "grade") return out({ error: "알 수 없는 요청" }, 400, cors);

  /* ---------- 채점 (Gemini 전용 · 무료) ---------- */
  const gkey = Deno.env.get("GEMINI_API_KEY") ?? "";
  if (!gkey) return out({ error: "NO_SECRET · Supabase 비밀값 GEMINI_API_KEY 가 아직 없습니다" }, 503, cors);
  let prompt = body.prompt;
  const images = body.images;
  let vkey: Json | null = null;
  if (typeof body.exam_code === "string" && body.exam_code) {
    vkey = await loadKey(cleanId(body.exam_code));
    if (!vkey) return out({ error: "NO_KEY · 이 회차의 정답표가 아직 서버에 없습니다 (" + body.exam_code + ")" }, 404, cors);
    const sides = (Array.isArray(body.sides) ? body.sides : [1, 2]).map(Number).filter((n: number) => n === 1 || n === 2);
    if (typeof prompt === "string") prompt = prompt.replace("{{KEY}}", keyBlock(vkey, sides.length ? sides : [1, 2]));
  }
  if (typeof prompt !== "string" || prompt.length > 200_000) return out({ error: "prompt 가 필요합니다" }, 400, cors);
  if (!Array.isArray(images) || images.length < 1 || images.length > 2) return out({ error: "사진은 1~2장이어야 합니다" }, 400, cors);
  /* ✍️ 학생 필체 메모(handwritingNote) — 클라이언트 프롬프트에 이미 있으면 중복해 넣지 않는다 */
  const hnote = String(body.handwriting_note ?? "").replace(/\s+/g, " ").trim().slice(0, 240);
  const hnoteLine = hnote ? `· 이 학생 필체 특징: ${hnote} — 이 특징을 감안해 숫자와 수식을 판독하세요` : "";
  if (hnoteLine && !prompt.includes("이 학생 필체 특징:")) prompt += "\n" + hnoteLine;
  let readPrompt = typeof body.second_prompt === "string" ? body.second_prompt : "";
  if (hnoteLine && readPrompt && !readPrompt.includes("이 학생 필체 특징:")) readPrompt += "\n" + hnoteLine;
  const imgs = images.map((x) => String(x));
  const model = typeof body.model === "string" && GEMINI_MODELS.includes(body.model) ? body.model : "gemini-3.5-flash";
  const sid = cleanId(body.student_id);
  const hw = body.use_handwriting === false ? null : await loadHw(sid).catch(() => null);
  const hwInfo = hwText(hw);
  const refs = body.use_handwriting === false ? [] : await loadRefs(sid, String(body.unit_label ?? "")).catch(() => []);

  const build = (text: string) => {
    const parts: unknown[] = [{ text }];
    if (hw?.sheet) { parts.push({ text: hwInfo }); parts.push(imgPart(hw.sheet)); }
    else if (hwInfo) parts.push({ text: hwInfo });
    if (refs.length) {
      parts.push({ text: refText(refs) });
      for (const rf of refs) { parts.push(imgPart(rf.photo)); parts.push({ text: refAnswers(rf) }); }
    }
    parts.push({ text: "[채점할 시험지 사진]" });
    for (const im of imgs) parts.push(imgPart(im));
    return parts;
  };

  /* 주 채점: 65초 안에 못 받으면(시간 초과·과부하) 가벼운 모델로 한 번 더 — 둘 합쳐 서버 제한 시간 안에 끝낸다 */
  const t0 = Date.now();
  let usedModel = model;
  let primaryErr = "";
  const primaryP = callGemini(gkey, model, build(prompt), body.schema, 65_000).then((r) => r ?? Promise.reject(new Error("AI 응답을 읽지 못했습니다"))).catch(async (e) => {
    primaryErr = String((e as Error)?.message ?? e).slice(0, 200);
    console.log("primary fail", model, primaryErr);
    if (body.strict === true) throw e;   /* 두 번째 채점용 — 붐비면 가벼운 모델로 바꾸지 않고 없는 셈 친다 */
    const alt = model === "gemini-3.5-flash" ? "gemini-3.5-flash-lite" : "gemini-3.5-flash";
    const left = 108_000 - (Date.now() - t0);
    if (left < 20_000) throw e;
    usedModel = alt;
    return await callGemini(gkey, alt, build(prompt), body.schema, Math.min(45_000, left));
  });

  let secondP: Promise<Json | null> = Promise.resolve(null);
  let secondModel = "";
  if (body.dual !== false && readPrompt) {
    const okey = Deno.env.get("OPENAI_API_KEY");
    const omodel = Deno.env.get("OPENAI_MODEL");
    if (okey && omodel) {
      secondModel = omodel;
      const refImgs = [...(hw?.sheet ? [hw.sheet] : []), ...refs.map((r) => r.photo)];
      const allImgs = [...refImgs, ...imgs];
      const refNote = refImgs.length ? `\n\n${hwInfo}\n${refText(refs)}\n${refs.map(refAnswers).join("\n")}\n(앞의 ${refImgs.length}장은 이 학생의 글씨 견본이고, 마지막 ${imgs.length}장이 이번에 판독할 시험지다.)` : (hwInfo ? "\n\n" + hwInfo : "");
      const text = readPrompt + refNote +
        '\n\nJSON 객체 하나로만 답한다: {"items":[{"no":1,"page":1,"part":"A","student_answer":"...","confidence":0.9}]}';
      secondP = callOpenAI(okey, omodel, text, allImgs, 65_000).catch(() => null);
    } else {
      secondModel = model === "gemini-3.5-flash" ? "gemini-3.5-flash-lite" : "gemini-3.5-flash";
      secondP = callGemini(gkey, secondModel, build(readPrompt), READ_SCHEMA, 65_000).catch(() => null);
    }
  }

  try {
    const [primary, second] = await Promise.all([primaryP, secondP]);
    if (!primary) return out({ error: "AI 응답을 읽지 못했습니다" }, 502, cors);
    return out({
      primary, model: usedModel, primary_error: primaryErr || undefined, plan: vkey ? skeleton(vkey) : undefined,
      second: second && Array.isArray((second as Json).items) ? second : null,
      second_model: second ? secondModel : "",
      hw_used: !!hw?.sheet, hw_notes: hw ? hw.notes.length : 0, refs_used: refs.length,
    }, 200, cors);
  } catch (err) {
    return out({ error: String((err as Error)?.message ?? err).slice(0, 200) }, 502, cors);
  }
});
