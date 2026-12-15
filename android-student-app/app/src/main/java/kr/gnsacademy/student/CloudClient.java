package kr.gnsacademy.student;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;

/**
 * Supabase 읽기 전용 클라이언트.
 *
 * 학원 데이터는 gns_state 표의 한 줄(id = 'gns-main')에 JSON 으로 들어 있다.
 *   students : { students:[{id,name,grade,…}], selected }
 *   exams    : { records:[{id,unit,stage,score,pass,at,studentId,name,…}] }
 *
 * 앱은 **읽기만** 한다. 학생 폰이 학원 기록을 덮어쓰지 않게 하기 위해서다.
 */
final class CloudClient {

    private CloudClient() {}

    static String norm(String base) {
        String b = base == null ? "" : base.trim();
        while (b.endsWith("/")) b = b.substring(0, b.length() - 1);
        if (!b.isEmpty() && !b.startsWith("http")) b = "https://" + b;
        return b;
    }

    /** gns-main 한 줄을 읽어 온다. 표가 비어 있으면 null. */
    static JSONObject fetchState(String baseUrl, String key) throws IOException {
        String base = norm(baseUrl);
        if (base.isEmpty()) throw new IOException("Supabase 주소가 비어 있습니다");
        if (key == null || key.trim().isEmpty()) throw new IOException("anon 키가 비어 있습니다");

        String url = base + "/rest/v1/gns_state?id=eq.gns-main&select=students,exams,updated_at";
        HttpURLConnection con = (HttpURLConnection) new URL(url).openConnection();
        try {
            con.setRequestMethod("GET");
            con.setConnectTimeout(12000);
            con.setReadTimeout(18000);
            con.setRequestProperty("apikey", key.trim());
            con.setRequestProperty("Authorization", "Bearer " + key.trim());
            con.setRequestProperty("Accept", "application/json");
            con.setRequestProperty("Cache-Control", "no-cache");

            int code = con.getResponseCode();
            if (code == 401 || code == 403) {
                throw new IOException("키가 맞지 않거나 표(RLS)가 막았습니다 (HTTP " + code + ")");
            }
            if (code == 404) {
                throw new IOException("gns_state 표를 찾지 못했습니다 (HTTP 404)");
            }
            if (code >= 400) {
                throw new IOException("서버 오류 (HTTP " + code + ")");
            }
            String body = read(con.getInputStream());
            JSONArray arr = new JSONArray(body);
            if (arr.length() == 0) return null;
            return arr.optJSONObject(0);
        } catch (org.json.JSONException e) {
            throw new IOException("서버 응답을 읽지 못했습니다: " + e.getMessage());
        } finally {
            con.disconnect();
        }
    }

    private static String read(InputStream in) throws IOException {
        StringBuilder sb = new StringBuilder();
        try (BufferedReader br = new BufferedReader(new InputStreamReader(in, StandardCharsets.UTF_8))) {
            char[] buf = new char[4096];
            int n;
            while ((n = br.read(buf)) > 0) sb.append(buf, 0, n);
        }
        return sb.toString();
    }

    /** 학생 명부 — [{id,name,grade}…] */
    static List<Student> students(JSONObject row) {
        List<Student> out = new ArrayList<>();
        if (row == null) return out;
        JSONObject st = row.optJSONObject("students");
        JSONArray arr = st == null ? null : st.optJSONArray("students");
        if (arr == null) return out;
        for (int i = 0; i < arr.length(); i++) {
            JSONObject s = arr.optJSONObject(i);
            if (s == null) continue;
            String id = s.optString("id", "").trim();
            if (id.isEmpty()) continue;
            if (s.optBoolean("demo", false)) continue;
            out.add(new Student(id, s.optString("name", "").trim(), s.optString("grade", "").trim()));
        }
        return out;
    }

    /** 시험 기록 배열 — 없으면 빈 배열 */
    static JSONArray records(JSONObject row) {
        if (row == null) return new JSONArray();
        JSONObject ex = row.optJSONObject("exams");
        JSONArray arr = ex == null ? null : ex.optJSONArray("records");
        return arr == null ? new JSONArray() : arr;
    }

    static final class Student {
        final String id;
        final String name;
        final String grade;

        Student(String id, String name, String grade) {
            this.id = id;
            this.name = name;
            this.grade = grade;
        }

        String label() {
            if (grade == null || grade.isEmpty()) return name;
            return name + " · " + grade;
        }
    }
}
