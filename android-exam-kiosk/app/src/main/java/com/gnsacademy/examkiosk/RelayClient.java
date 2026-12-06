package com.gnsacademy.examkiosk;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.net.URLEncoder;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;
import java.util.TimeZone;

/**
 * Supabase(gns_state 표) 한 줄을 읽고 쓰는 최소 REST 클라이언트.
 *
 * exam-zone.html 의 rcamGetRow / rcamPutRow 와 같은 규칙을 쓴다 —
 *   읽기: GET /rest/v1/gns_state?id=eq.{행}&select=students,updated_at[&updated_at=gt.{마지막}]
 *   쓰기: POST /rest/v1/gns_state?on_conflict=id  (Prefer: resolution=merge-duplicates,return=minimal)
 *          Body: { id, students, exams: {}, updated_at }
 *
 * 안드로이드 API(서비스·비트맵)를 쓰지 않는 순수 Java 라, 화면·서비스와 상관없이 그대로 시험해 볼 수 있다.
 */
final class RelayClient {

    static final String TABLE = "gns_state";

    private final String baseUrl;
    private final String apiKey;

    RelayClient(String url, String key) {
        this.baseUrl = trimSlash(url);
        this.apiKey = key == null ? "" : key.trim();
    }

    boolean configured() {
        return !baseUrl.isEmpty() && !apiKey.isEmpty();
    }

    String baseUrl() {
        return baseUrl;
    }

    /** gns-remote-cam-{자리} / -pv / -ctl */
    static String rowId(int seat, String kind) {
        return "gns-remote-cam-" + (seat > 0 ? seat : 1) + (kind == null ? "" : kind);
    }

    /** 행 하나 읽기 — 없거나 since 이후로 바뀐 것이 없으면 null. 응답은 {students, updated_at}. */
    JSONObject getRow(String id, String since) throws Exception {
        final StringBuilder u = new StringBuilder(baseUrl)
                .append("/rest/v1/").append(TABLE)
                .append("?id=eq.").append(enc(id))
                .append("&select=students,updated_at");
        if (since != null && !since.isEmpty()) u.append("&updated_at=gt.").append(enc(since));

        final HttpURLConnection c = open(u.toString(), "GET");
        try {
            final int code = c.getResponseCode();
            final String text = readAll(code >= 400 ? c.getErrorStream() : c.getInputStream());
            if (code < 200 || code >= 300) throw new Exception("HTTP " + code + " " + shorten(text));
            final JSONArray arr = new JSONArray(text);
            if (arr.length() == 0) return null;
            return arr.getJSONObject(0);
        } finally {
            c.disconnect();
        }
    }

    /** 행 하나 덮어쓰기(없으면 만든다) — students 칸에 넘긴 JSON 을 그대로 넣는다. */
    void putRow(String id, JSONObject students) throws Exception {
        final JSONObject body = new JSONObject();
        body.put("id", id);
        body.put("students", students == null ? new JSONObject() : students);
        body.put("exams", new JSONObject());
        body.put("updated_at", isoNow());

        final HttpURLConnection c = open(baseUrl + "/rest/v1/" + TABLE + "?on_conflict=id", "POST");
        try {
            c.setRequestProperty("Prefer", "resolution=merge-duplicates,return=minimal");
            final byte[] bytes = body.toString().getBytes("UTF-8");
            c.setFixedLengthStreamingMode(bytes.length);
            final OutputStream out = c.getOutputStream();
            try {
                out.write(bytes);
                out.flush();
            } finally {
                try {
                    out.close();
                } catch (Throwable ignored) {
                }
            }
            final int code = c.getResponseCode();
            if (code < 200 || code >= 300) {
                throw new Exception("HTTP " + code + " " + shorten(readAll(c.getErrorStream())));
            }
        } finally {
            c.disconnect();
        }
    }

    private HttpURLConnection open(String url, String method) throws Exception {
        final HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
        c.setRequestMethod(method);
        c.setConnectTimeout(9000);
        c.setReadTimeout(12000);
        c.setUseCaches(false);
        c.setRequestProperty("apikey", apiKey);
        c.setRequestProperty("Authorization", "Bearer " + apiKey);
        c.setRequestProperty("Content-Type", "application/json");
        c.setRequestProperty("Accept", "application/json");
        if ("POST".equals(method)) c.setDoOutput(true);
        return c;
    }

    static String readAll(InputStream in) {
        if (in == null) return "";
        try {
            final ByteArrayOutputStream out = new ByteArrayOutputStream();
            final byte[] buf = new byte[4096];
            int n;
            while ((n = in.read(buf)) > 0) out.write(buf, 0, n);
            return new String(out.toByteArray(), "UTF-8");
        } catch (Throwable t) {
            return "";
        } finally {
            try {
                in.close();
            } catch (Throwable ignored) {
            }
        }
    }

    static String isoNow() {
        final SimpleDateFormat f = new SimpleDateFormat("yyyy-MM-dd'T'HH:mm:ss.SSS'Z'", Locale.US);
        f.setTimeZone(TimeZone.getTimeZone("UTC"));
        return f.format(new Date());
    }

    static String enc(String s) {
        try {
            return URLEncoder.encode(s == null ? "" : s, "UTF-8");
        } catch (Throwable t) {
            return "";
        }
    }

    static String shorten(String s) {
        final String t = (s == null ? "" : s).replaceAll("\\s+", " ").trim();
        return t.length() > 70 ? t.substring(0, 70) : t;
    }

    static String trimSlash(String s) {
        String v = s == null ? "" : s.trim();
        while (v.endsWith("/")) v = v.substring(0, v.length() - 1);
        return v;
    }
}
