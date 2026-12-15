package kr.gnsacademy.student;

import android.content.Context;
import android.content.SharedPreferences;

/**
 * 앱 설정 저장소 — 연결 정보는 이 폰 안에만 둔다.
 * (저장소·빌드 파일에 anon 키를 넣지 않는다)
 */
final class Prefs {

    private static final String FILE = "gns_app";

    static final String DEFAULT_URL = "https://qwxeaswadydjelnhnfyp.supabase.co";

    private Prefs() {}

    private static SharedPreferences sp(Context c) {
        return c.getApplicationContext().getSharedPreferences(FILE, Context.MODE_PRIVATE);
    }

    static String url(Context c) {
        String v = sp(c).getString("url", DEFAULT_URL);
        return v == null ? "" : v.trim();
    }

    static String key(Context c) {
        String v = sp(c).getString("key", "");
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

    static boolean notifyOn(Context c) {
        return sp(c).getBoolean("notify", true);
    }

    /** 이 학생의 시험 기록 중 마지막으로 '본' 시각(ms). 0 이면 아직 기준점이 없다. */
    static long lastAt(Context c) {
        return sp(c).getLong("lastAt", 0L);
    }

    static long lastCheckAt(Context c) {
        return sp(c).getLong("lastCheckAt", 0L);
    }

    /** 앱이 마지막으로 받아 둔 학원 기록(gns-main 한 줄) — 페이지에 그대로 넘겨 준다 */
    static String cachedRow(Context c) {
        String v = sp(c).getString("row", "");
        return v == null ? "" : v;
    }

    static void setCachedRow(Context c, String json) {
        if (json == null || json.isEmpty()) return;
        sp(c).edit().putString("row", json).apply();
    }

    static String lastResult(Context c) {
        String v = sp(c).getString("lastResult", "");
        return v == null ? "" : v;
    }

    static void setUrl(Context c, String v) {
        sp(c).edit().putString("url", v == null ? "" : v.trim()).apply();
    }

    static void setKey(Context c, String v) {
        sp(c).edit().putString("key", v == null ? "" : v.trim()).apply();
    }

    static void setStudent(Context c, String id, String name) {
        sp(c).edit()
                .putString("sid", id == null ? "" : id.trim())
                .putString("sname", name == null ? "" : name.trim())
                .apply();
    }

    static void setNotifyOn(Context c, boolean on) {
        sp(c).edit().putBoolean("notify", on).apply();
    }

    static void setLastAt(Context c, long at) {
        sp(c).edit().putLong("lastAt", at).apply();
    }

    static void setLastCheck(Context c, long at, String result) {
        sp(c).edit()
                .putLong("lastCheckAt", at)
                .putString("lastResult", result == null ? "" : result)
                .apply();
    }

    static boolean configured(Context c) {
        return !key(c).isEmpty() && !url(c).isEmpty();
    }
}
