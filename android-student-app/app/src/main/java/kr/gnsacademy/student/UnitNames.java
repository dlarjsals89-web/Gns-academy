package kr.gnsacademy.student;

import android.content.Context;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.Map;

/**
 * 단원 이름표 — exam-zone.html 의 window.__GNS_UNITS__ 를 그대로 assets/units.json 에 담아 두었다.
 * 알림 문구에 "「일차방정식」 계산력 합격!" 처럼 사람이 읽는 이름을 쓰기 위한 것.
 */
final class UnitNames {

    private static Map<String, String[]> map;   // id -> {name, tierLabel}

    private UnitNames() {}

    private static synchronized void load(Context c) {
        if (map != null) return;
        Map<String, String[]> m = new HashMap<>();
        try (InputStream in = c.getAssets().open("units.json")) {
            ByteArrayOutputStream bos = new ByteArrayOutputStream();
            byte[] buf = new byte[4096];
            int n;
            while ((n = in.read(buf)) > 0) bos.write(buf, 0, n);
            JSONArray arr = new JSONArray(new String(bos.toByteArray(), StandardCharsets.UTF_8));
            for (int i = 0; i < arr.length(); i++) {
                JSONObject u = arr.optJSONObject(i);
                if (u == null) continue;
                m.put(u.optString("id"), new String[]{
                        u.optString("name", "").trim(),
                        u.optString("tierLabel", "").trim()
                });
            }
        } catch (Exception ignored) {
            // 이름표를 못 읽어도 알림은 뜬다 — 단원 id 로 대신한다
        }
        map = m;
    }

    /** 단원 id → "일차방정식" (모르면 id 그대로) */
    static String name(Context c, String unitId) {
        load(c);
        String[] v = map == null ? null : map.get(unitId == null ? "" : unitId);
        if (v == null || v[0].isEmpty()) return unitId == null ? "" : unitId;
        return v[0];
    }

    /** 단원 id → "중1" 같은 학년/과목 표시 */
    static String tier(Context c, String unitId) {
        load(c);
        String[] v = map == null ? null : map.get(unitId == null ? "" : unitId);
        return v == null ? "" : v[1];
    }

    /** 시험 단계 — exam-zone.html 의 STAGE_DEF 와 같은 이름 */
    static String stage(String stageId) {
        if (stageId == null) return "";
        switch (stageId) {
            case "concept":
                return "개념·서술형";
            case "calc":
                return "계산력";
            case "app":
                return "응용·심화";
            default:
                return stageId;
        }
    }
}
