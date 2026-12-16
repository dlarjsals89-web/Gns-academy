package kr.gnsacademy.student;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.SocketTimeoutException;
import java.net.URL;
import java.net.UnknownHostException;
import java.nio.charset.StandardCharsets;

/**
 * Supabase RPC 클라이언트 — 학생 앱이 부르는 서버 함수 3개.
 *
 *   gns_student_login(p_name, p_pin, p_grade)  이름 + 4자리 PIN 확인 → 세션 토큰
 *   gns_student_pull(p_token)                  내 학생 1명(pin·memo 제외) + 내 시험 기록만
 *   gns_student_logout(p_token)                세션 삭제
 *
 * 서버 쪽 SQL 은 저장소 루트의 supabase-student-login.sql (Supabase SQL Editor 에서 한 번 실행).
 * 앱은 학원 기록을 고치지 않는다 — 로그인·조회·로그아웃 RPC 뿐이다.
 */
final class CloudClient {

    private CloudClient() {}

    static String norm(String base) {
        String b = base == null ? "" : base.trim();
        while (b.endsWith("/")) b = b.substring(0, b.length() - 1);
        if (!b.isEmpty() && !b.startsWith("http")) b = "https://" + b;
        return b;
    }

    /** 로그인 — 성공이면 {ok:true, token, sid, name, grade, expiresAt, expiresIn}, 아니면 {ok:false, error, message} */
    static JSONObject login(String baseUrl, String key, String name, String pin, String grade) throws IOException {
        JSONObject args = new JSONObject();
        try {
            args.put("p_name", name == null ? "" : name.trim());
            args.put("p_pin", pin == null ? "" : pin.trim());
            if (grade != null && !grade.trim().isEmpty()) args.put("p_grade", grade.trim());
            else args.put("p_grade", JSONObject.NULL);
        } catch (JSONException e) {
            throw new IOException("요청을 만들지 못했습니다");
        }
        return rpc(baseUrl, key, "gns_student_login", args);
    }

    /** 내 데이터만 받기 — {ok:true, student, records, updated_at} 또는 {ok:false, error, message} */
    static JSONObject pull(String baseUrl, String key, String token) throws IOException {
        JSONObject args = new JSONObject();
        try {
            args.put("p_token", token == null ? "" : token.trim());
        } catch (JSONException ignored) {
        }
        return rpc(baseUrl, key, "gns_student_pull", args);
    }

    /** 로그아웃 — 서버 세션 삭제 (실패해도 앱은 조용히 넘어간다) */
    static void logout(String baseUrl, String key, String token) {
        try {
            JSONObject args = new JSONObject();
            args.put("p_token", token == null ? "" : token.trim());
            rpc(baseUrl, key, "gns_student_logout", args);
        } catch (Exception ignored) {
        }
    }

    private static JSONObject rpc(String baseUrl, String key, String fn, JSONObject args) throws IOException {
        String base = norm(baseUrl);
        if (base.isEmpty()) throw new IOException("서버 주소가 설정되지 않았습니다");
        if (key == null || key.trim().isEmpty()) {
            throw new IOException("앱에 서버 설정이 없습니다 — 학원에 문의해 주세요");
        }

        HttpURLConnection con = null;
        try {
            con = (HttpURLConnection) new URL(base + "/rest/v1/rpc/" + fn).openConnection();
            con.setRequestMethod("POST");
            con.setConnectTimeout(12000);
            con.setReadTimeout(18000);
            con.setDoOutput(true);
            con.setRequestProperty("apikey", key.trim());
            con.setRequestProperty("Authorization", "Bearer " + key.trim());
            con.setRequestProperty("Content-Type", "application/json; charset=utf-8");
            con.setRequestProperty("Accept", "application/json");
            con.setRequestProperty("Cache-Control", "no-cache");

            byte[] body = (args == null ? "{}" : args.toString()).getBytes(StandardCharsets.UTF_8);
            con.setFixedLengthStreamingMode(body.length);
            try (OutputStream os = con.getOutputStream()) {
                os.write(body);
            }

            int code = con.getResponseCode();
            if (code == 404) {
                throw new IOException("서버 로그인 기능이 아직 준비되지 않았습니다 — 학원에 문의해 주세요 (HTTP 404)");
            }
            if (code == 401 || code == 403) {
                throw new IOException("서버 키가 맞지 않습니다 (HTTP " + code + ")");
            }
            if (code >= 400) {
                String err = "";
                try {
                    InputStream es = con.getErrorStream();
                    if (es != null) err = read(es);
                } catch (Exception ignored) {
                }
                String m = "";
                try {
                    m = new JSONObject(err).optString("message", "");
                } catch (Exception ignored) {
                    m = err;
                }
                if (m != null && m.length() > 120) m = m.substring(0, 120) + "…";
                throw new IOException("서버 오류 (HTTP " + code + ")" + (m == null || m.isEmpty() ? "" : " · " + m));
            }

            String text = read(con.getInputStream());
            String t = text == null ? "" : text.trim();
            if (t.isEmpty()) return new JSONObject();
            /* jsonb 하나를 돌려주면 JSON 객체, 때에 따라 배열로 감싸 올 수 있어 둘 다 받는다 */
            if (t.startsWith("[")) {
                JSONArray arr = new JSONArray(t);
                JSONObject first = arr.length() > 0 ? arr.optJSONObject(0) : null;
                return first == null ? new JSONObject() : first;
            }
            return new JSONObject(t);
        } catch (JSONException e) {
            throw new IOException("서버 응답을 읽지 못했습니다: " + e.getMessage());
        } catch (SocketTimeoutException e) {
            throw new IOException("서버 응답이 늦어요. 잠시 후 다시 해 주세요");
        } catch (UnknownHostException e) {
            throw new IOException("인터넷 연결을 확인해 주세요");
        } finally {
            if (con != null) con.disconnect();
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
}
