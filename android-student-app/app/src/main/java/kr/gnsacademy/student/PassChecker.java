package kr.gnsacademy.student;

import android.content.Context;

import org.json.JSONArray;
import org.json.JSONObject;

import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Date;
import java.util.List;
import java.util.Locale;
import java.util.concurrent.atomic.AtomicBoolean;

/**
 * 시험 통과를 확인하는 곳 (v1.1.0 — 로그인 세션 토큰으로 내 기록만 받는다).
 *
 *  1) gns_student_pull(p_token) 로 내 학생과 내 시험 기록만 받는다.
 *  2) 그중 지난번에 본 시각(lastAt)보다 뒤에 생긴 '통과(pass=true)' 기록을 찾는다.
 *  3) 있으면 "🎉 통과닷!" 알림을 띄우고, 본 시각을 갱신한다.
 *
 * 겹쳐 돌지 않게 AtomicBoolean + synchronized 로 막는다
 * (앱 켜 둔 동안 1분 확인 · onResume · WorkManager 가 동시에 불러도 한 번만 돈다).
 * 처음 로그인할 때(lastAt == 0)는 지나간 통과 기록으로 알림을 쏟아 내지 않고 기준점만 잡는다.
 */
final class PassChecker {

    static final String STATUS_OK = "ok";
    static final String STATUS_EMPTY = "empty";
    static final String STATUS_ERR = "err";
    static final String STATUS_NOSESSION = "nosession";
    static final String STATUS_AUTH = "auth";
    static final String STATUS_BUSY = "busy";

    private static final Object LOCK = new Object();
    private static final AtomicBoolean RUNNING = new AtomicBoolean(false);

    static final class Result {
        String status = STATUS_OK;
        int newPass = 0;
        int records = 0;
        long baseline = 0L;
        /** 마지막으로 받아 둔 내 데이터에서 달라졌는지 — 화면(진도표·성적표)을 새로 그릴 때 쓴다 */
        boolean changed = false;
        String message = "";

        boolean ok() {
            return STATUS_OK.equals(status) || STATUS_EMPTY.equals(status);
        }
    }

    private PassChecker() {}

    static Result check(Context ctx) {
        if (!RUNNING.compareAndSet(false, true)) {
            Result r = new Result();
            r.status = STATUS_BUSY;
            r.message = "확인 중…";
            return r;
        }
        try {
            synchronized (LOCK) {
                return checkLocked(ctx);
            }
        } finally {
            RUNNING.set(false);
        }
    }

    private static Result checkLocked(Context ctx) {
        Result res = new Result();
        Context c = ctx.getApplicationContext();

        String token = Prefs.token(c);
        if (token.isEmpty() || !Prefs.hasSession(c)) {
            res.status = STATUS_NOSESSION;
            res.message = "다시 로그인해 주세요.";
            return res;
        }

        JSONObject resp;
        try {
            resp = CloudClient.pull(Prefs.url(c), Prefs.key(c), token);
        } catch (Exception e) {
            res.status = STATUS_ERR;
            res.message = "확인 실패 · " + shortMsg(e);
            Prefs.setLastCheck(c, System.currentTimeMillis(), res.message);
            return res;
        }

        if (!resp.optBoolean("ok", false)) {
            String code = resp.optString("error", "");
            String msg = resp.optString("message", "");
            if ("INVALID_TOKEN".equals(code)) {
                Prefs.clearSession(c);
                res.status = STATUS_AUTH;
                res.message = msg.isEmpty() ? "로그인이 끝났어요. 다시 로그인해 주세요." : msg;
                return res;
            }
            if ("NO_DATA".equals(code)) {
                res.status = STATUS_EMPTY;
                res.message = msg.isEmpty() ? "아직 학원 기록이 올라오지 않았습니다." : msg;
                Prefs.setLastCheck(c, System.currentTimeMillis(), res.message);
                return res;
            }
            res.status = STATUS_ERR;
            res.message = msg.isEmpty() ? "확인 실패" : msg;
            Prefs.setLastCheck(c, System.currentTimeMillis(), res.message);
            return res;
        }

        String raw = resp.toString();
        res.changed = !raw.equals(Prefs.cloud(c));
        Prefs.setCloud(c, raw);   // 페이지가 그릴 수 있게 내 데이터만 저장해 둔다

        JSONObject stu = resp.optJSONObject("student");
        String sid = Prefs.studentId(c);
        String sname = Prefs.studentName(c);
        if (stu != null) {
            sid = stu.optString("id", sid).trim();
            sname = stu.optString("name", sname).trim();
        }
        JSONArray records = resp.optJSONArray("records");
        if (records == null) records = new JSONArray();
        List<JSONObject> mine = mine(records, sid, sname);
        long maxAt = maxAt(mine);
        res.records = mine.size();

        long last = Prefs.lastAt(c);
        if (last <= 0L) {
            // 첫 로그인 — 지나간 기록으로 알림을 터뜨리지 않고 기준점만 잡는다.
            // 기록이 아직 하나도 없으면 '지금'을 기준점으로 둔다 (그래야 첫 통과를 놓치지 않는다).
            long baseline = maxAt > 0 ? maxAt : System.currentTimeMillis();
            Prefs.setLastAt(c, baseline);
            res.baseline = baseline;
            res.message = mine.isEmpty()
                    ? ("principal".equals(sid)
                        ? "원장 체험 모드로 로그인되었습니다."
                        : "로그인되었습니다. 이 학생의 시험 기록은 아직 없습니다.")
                    : "로그인되었습니다. 지금까지 시험 기록 " + mine.size() + "건을 기준으로 잡았습니다.";
            Prefs.setLastCheck(c, System.currentTimeMillis(), res.message);
            return res;
        }

        List<JSONObject> fresh = fresh(mine, last);

        if (!fresh.isEmpty()) {
            res.newPass = fresh.size();
            notifyPasses(c, fresh);
            res.message = "새로 통과한 시험 " + fresh.size() + "건 — 알림을 보냈습니다 🎉";
        } else {
            res.message = "새로 통과한 시험이 없습니다.";
        }

        if (maxAt > last) Prefs.setLastAt(c, maxAt);
        Prefs.setLastCheck(c, System.currentTimeMillis(), res.message);
        return res;
    }

    private static boolean isMine(JSONObject r, String sid, String sname) {
        String rid = r.optString("studentId", "").trim();
        if (!sid.isEmpty() && !rid.isEmpty() && rid.equals(sid)) return true;
        String rname = r.optString("name", "").trim();
        if (!sname.isEmpty() && !rname.isEmpty() && rname.equals(sname)) return true;
        return false;
    }

    /** 이 학생의 시험 기록만 (데모 기록은 뺀다). 순서는 서버가 준 그대로. */
    static List<JSONObject> mine(JSONArray records, String sid, String sname) {
        List<JSONObject> out = new ArrayList<>();
        String s = sid == null ? "" : sid.trim();
        String n = sname == null ? "" : sname.trim();
        if (records == null) return out;
        for (int i = 0; i < records.length(); i++) {
            JSONObject r = records.optJSONObject(i);
            if (r == null) continue;
            if (r.optBoolean("demo", false)) continue;
            if (!isMine(r, s, n)) continue;
            out.add(r);
        }
        return out;
    }

    /** 기록 중 가장 나중 시각 — 처음 로그인할 때의 기준점 */
    static long maxAt(List<JSONObject> mine) {
        long max = 0L;
        if (mine == null) return max;
        for (JSONObject r : mine) {
            long at = r.optLong("at", 0L);
            if (at > max) max = at;
        }
        return max;
    }

    /** lastAt 뒤에 새로 생긴 '통과' 기록 — 오래된 것부터 */
    static List<JSONObject> fresh(List<JSONObject> mine, long lastAt) {
        List<JSONObject> out = new ArrayList<>();
        if (mine == null) return out;
        for (JSONObject r : mine) {
            long at = r.optLong("at", 0L);
            if (at > lastAt && r.optBoolean("pass", false) && !r.optBoolean("partial", false)) {
                out.add(r);
            }
        }
        out.sort((a, b) -> Long.compare(a.optLong("at", 0), b.optLong("at", 0)));
        return out;
    }

    private static void notifyPasses(Context c, List<JSONObject> fresh) {
        if (!Prefs.notifyOn(c)) return;

        StringBuilder body = new StringBuilder();
        int shown = 0;
        for (JSONObject r : fresh) {
            if (shown >= 4) break;
            if (shown > 0) body.append('\n');
            body.append(line(c, r));
            shown++;
        }
        String title = fresh.size() == 1
                ? "🎉 통과닷!"
                : "🎉 통과닷! ×" + fresh.size();
        Notifier.pass(c, title, body.toString());
    }

    /** "「일차방정식」 계산력 합격! · 92점" */
    static String line(Context c, JSONObject r) {
        String unitId = r.optString("unit", "");
        String stageId = r.optString("stage", "");
        String unit = UnitNames.name(c, unitId);
        String stage = UnitNames.stage(stageId);
        int score = (int) Math.round(r.optDouble("score", 0));
        StringBuilder sb = new StringBuilder();
        sb.append('「').append(unit).append('」');
        if (!stage.isEmpty()) sb.append(' ').append(stage);
        sb.append(" 합격!");
        if (score > 0) sb.append(" · ").append(score).append("점");
        return sb.toString();
    }

    static String shortMsg(Throwable e) {
        String m = e == null ? "" : String.valueOf(e.getMessage());
        if (m.length() > 90) m = m.substring(0, 90) + "…";
        return m;
    }

    static String timeLabel(long ms) {
        if (ms <= 0) return "아직 없음";
        return new SimpleDateFormat("M월 d일 a h:mm", Locale.KOREAN).format(new Date(ms));
    }
}
