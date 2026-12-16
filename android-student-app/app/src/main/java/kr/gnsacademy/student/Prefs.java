package kr.gnsacademy.student;

import android.content.Context;
import android.content.SharedPreferences;

/**
 * 앱 저장소 — 이 폰 안에만 둔다.
 *
 * 서버 주소와 공개(anon/publishable) 키는 빌드할 때 BuildConfig 로 들어온다
 * (local.properties 또는 환경변수 GNS_SB_URL · GNS_SB_KEY · 저장소에는 키 값을 남기지 않는다).
 * 학생은 서버 키를 볼 필요가 없다 — 로그인 화면에서 이름과 4자리 비밀번호만 넣는다.
 */
final class Prefs {

    private static final String FILE = "gns_app";

    /** 빌드 설정이 비어 있을 때만 쓰는 기본 주소 (공개 프로젝트 주소) */
    static final String FALLBACK_URL = "https://qwxeaswadydjelnhnfyp.supabase.co";

    private Prefs() {}

    private static SharedPreferences sp(Context c) {
        return c.getApplicationContext().getSharedPreferences(FILE, Context.MODE_PRIVATE);
    }

    /* ------------------------------------------------------------ 서버 주소 · 키 */

    static String url(Context c) {
        String o = sp(c).getString("urlOverride", "");
        if (o != null && !o.trim().isEmpty()) return CloudClient.norm(o);
        String b = "";
        try {
            b = BuildConfig.GNS_SB_URL;
        } catch (Throwable ignored) {
        }
        if (b == null || b.trim().isEmpty()) b = FALLBACK_URL;
        return CloudClient.norm(b);
    }

    static String key(Context c) {
        String o = sp(c).getString("keyOverride", "");
        if (o != null && !o.trim().isEmpty()) return o.trim();
        String b = "";
        try {
            b = BuildConfig.GNS_SB_KEY;
        } catch (Throwable ignored) {
        }
        return b == null ? "" : b.trim();
    }

    /** 검사(JVM 테스트)에서 가짜 로컬 서버를 가리킬 때만 쓴다. 앱 화면에는 노출하지 않는다. */
    static void setEndpointOverride(Context c, String url, String key) {
        sp(c).edit()
                .putString("urlOverride", url == null ? "" : url.trim())
                .putString("keyOverride", key == null ? "" : key.trim())
                .apply();
    }

    static void clearEndpointOverride(Context c) {
        sp(c).edit().remove("urlOverride").remove("keyOverride").apply();
    }

    /* ------------------------------------------------------------ 로그인 세션 */

    static String token(Context c) {
        String v = sp(c).getString("token", "");
        return v == null ? "" : v.trim();
    }

    static String studentId(Context c) {
        String v = sp(c).getString("sid", "");
        return v == null ? "" : v.trim();
    }

    static String studentName(Context c) {
        String v = sp(c).getString("sname", "");
        return v == null ? "" : v.trim();
    }

    static String studentGrade(Context c) {
        String v = sp(c).getString("sgrade", "");
        return v == null ? "" : v.trim();
    }

    /** 세션 만료 시각(ms). 0 이면 만료 정보 없음(서버가 판단). */
    static long expiresAt(Context c) {
        return sp(c).getLong("expiresAt", 0L);
    }

    static void setSession(Context c, String token, String sid, String name, String grade, long expiresAtMs) {
        sp(c).edit()
                .putString("token", token == null ? "" : token.trim())
                .putString("sid", sid == null ? "" : sid.trim())
                .putString("sname", name == null ? "" : name.trim())
                .putString("sgrade", grade == null ? "" : grade.trim())
                .putLong("expiresAt", expiresAtMs)
                .apply();
    }

    static boolean hasSession(Context c) {
        if (token(c).isEmpty()) return false;
        long exp = expiresAt(c);
        return exp <= 0L || exp > System.currentTimeMillis();
    }

    /** 로그아웃 — 토큰 · 내 데이터 사본 · 알림 기준 시각까지 이 폰에서 지운다 */
    static void clearSession(Context c) {
        sp(c).edit()
                .remove("token").remove("sid").remove("sname").remove("sgrade").remove("expiresAt")
                .remove("cloud").remove("lastAt").remove("lastCheckAt").remove("lastResult")
                .apply();
    }

    /* ------------------------------------------------------------ 내 데이터 사본 */

    /** gns_student_pull 응답 JSON 그대로 (내 학생 1명 + 내 기록만). 페이지에 넘겨 준다. */
    static String cloud(Context c) {
        String v = sp(c).getString("cloud", "");
        return v == null ? "" : v;
    }

    static void setCloud(Context c, String json) {
        if (json == null || json.isEmpty()) return;
        sp(c).edit().putString("cloud", json).apply();
    }

    /* ------------------------------------------------------------ 알림 */

    static boolean notifyOn(Context c) {
        return sp(c).getBoolean("notify", true);
    }

    static void setNotifyOn(Context c, boolean on) {
        sp(c).edit().putBoolean("notify", on).apply();
    }

    /** 이 학생의 시험 기록 중 마지막으로 '본' 시각(ms). 0 이면 아직 기준점이 없다. */
    static long lastAt(Context c) {
        return sp(c).getLong("lastAt", 0L);
    }

    static void setLastAt(Context c, long at) {
        sp(c).edit().putLong("lastAt", at).apply();
    }

    static long lastCheckAt(Context c) {
        return sp(c).getLong("lastCheckAt", 0L);
    }

    static String lastResult(Context c) {
        String v = sp(c).getString("lastResult", "");
        return v == null ? "" : v;
    }

    static void setLastCheck(Context c, long at, String result) {
        sp(c).edit()
                .putLong("lastCheckAt", at)
                .putString("lastResult", result == null ? "" : result)
                .apply();
    }

    static boolean askedNotif(Context c) {
        return sp(c).getBoolean("askedNotif", false);
    }

    static void setAskedNotif(Context c, boolean asked) {
        sp(c).edit().putBoolean("askedNotif", asked).apply();
    }
}
