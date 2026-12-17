package kr.gnsacademy.student;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;
import static org.junit.Assert.fail;

import org.json.JSONObject;
import org.junit.After;
import org.junit.Before;
import org.junit.Test;

import java.io.IOException;

/**
 * 서버 RPC(로그인·내 데이터·로그아웃)를 올바른 주소·본문으로 부르는지 확인한다.
 * Android 없이 도는 JVM 검사 — 가짜 로컬 서버를 상대로 실제 HTTP 요청을 보낸다.
 */
public class CloudClientTest {

    private RpcServer server;

    @Before
    public void setUp() throws Exception {
        server = new RpcServer();
        server.start();
    }

    @After
    public void tearDown() {
        if (server != null) server.stop();
    }

    @Test
    public void 로그인은_gns_student_login_RPC로_이름과_PIN을_보낸다() throws Exception {
        server.setResponse(200, "{\"ok\":true,\"token\":\"t0k\",\"sid\":\"s1\",\"name\":\"임건민\","
                + "\"grade\":\"m1\",\"expiresAt\":\"2027-01-15T00:00:00Z\",\"expiresIn\":2592000}");

        JSONObject res = CloudClient.login(server.url(), "test-key", " 임건민 ", "1234", null);

        assertTrue(res.optBoolean("ok"));
        assertEquals("t0k", res.optString("token"));
        assertEquals("s1", res.optString("sid"));
        assertEquals("m1", res.optString("grade"));
        assertEquals(2592000L, res.optLong("expiresIn"));

        assertEquals("/rest/v1/rpc/gns_student_login", server.lastPath());
        assertEquals("test-key", server.lastApikey());
        JSONObject body = new JSONObject(server.lastBody());
        assertEquals("임건민", body.optString("p_name"));
        assertEquals("1234", body.optString("p_pin"));
        assertTrue(body.isNull("p_grade"));
    }

    @Test
    public void 동명이인_학년을_보내면_p_grade에_들어간다() throws Exception {
        server.setResponse(200, "{\"ok\":true,\"token\":\"t\",\"sid\":\"s2\",\"name\":\"김민수\",\"grade\":\"m2\"}");

        JSONObject res = CloudClient.login(server.url(), "k", "김민수", "0000", "m2");

        assertTrue(res.optBoolean("ok"));
        assertEquals("m2", new JSONObject(server.lastBody()).optString("p_grade"));
    }

    @Test
    public void 원장_이름_로그인_응답을_그대로_받는다() throws Exception {
        server.setResponse(200, "{\"ok\":true,\"token\":\"tok-p\",\"sid\":\"principal\","
                + "\"name\":\"임건민 (원장)\",\"grade\":\"전체\",\"principal\":true,\"expiresIn\":2592000}");

        JSONObject res = CloudClient.login(server.url(), "k", "원장", "9393", null);

        assertTrue(res.optBoolean("ok"));
        assertEquals("principal", res.optString("sid"));
        assertEquals("임건민 (원장)", res.optString("name"));
        assertEquals("전체", res.optString("grade"));
        assertTrue(res.optBoolean("principal"));
        JSONObject body = new JSONObject(server.lastBody());
        assertEquals("원장", body.optString("p_name"));
        assertEquals("9393", body.optString("p_pin"));
    }

    @Test
    public void 로그인_실패_응답은_그대로_돌려준다() throws Exception {
        server.setResponse(200, "{\"ok\":false,\"error\":\"WRONG_PIN\",\"message\":\"비밀번호가 맞지 않아요.\",\"remaining\":3}");

        JSONObject res = CloudClient.login(server.url(), "k", "임건민", "9999", null);

        assertFalse(res.optBoolean("ok"));
        assertEquals("WRONG_PIN", res.optString("error"));
        assertEquals(3, res.optInt("remaining"));
    }

    @Test
    public void 내_데이터_받기는_gns_student_pull_RPC로_토큰을_보낸다() throws Exception {
        server.setResponse(200, "{\"ok\":true,\"student\":{\"id\":\"s1\",\"name\":\"임건민\"},\"records\":[],\"updated_at\":\"2026-12-16T00:00:00Z\"}");

        JSONObject res = CloudClient.pull(server.url(), "k", "tok-123");

        assertTrue(res.optBoolean("ok"));
        assertEquals("s1", res.optJSONObject("student").optString("id"));
        assertEquals("/rest/v1/rpc/gns_student_pull", server.lastPath());
        assertEquals("tok-123", new JSONObject(server.lastBody()).optString("p_token"));
    }

    @Test
    public void 로그아웃은_gns_student_logout_RPC를_부른다() throws Exception {
        server.setResponse(200, "{\"ok\":true}");

        CloudClient.logout(server.url(), "k", "tok-123");

        assertEquals("/rest/v1/rpc/gns_student_logout", server.lastPath());
        assertEquals("tok-123", new JSONObject(server.lastBody()).optString("p_token"));
    }

    @Test
    public void 서버에_함수가_없으면_404_안내를_준다() {
        server.setResponse(404, "{\"message\":\"Could not find the function\"}");

        try {
            CloudClient.login(server.url(), "k", "임건민", "1234", null);
            fail("IOException 이 나야 한다");
        } catch (IOException e) {
            assertTrue(String.valueOf(e.getMessage()), String.valueOf(e.getMessage()).contains("404"));
        }
    }

    @Test
    public void 키가_비어_있으면_요청하지_않고_안내한다() {
        try {
            CloudClient.pull(server.url(), "", "tok");
            fail("IOException 이 나야 한다");
        } catch (IOException e) {
            assertTrue(String.valueOf(e.getMessage()).contains("서버 설정"));
        }
        assertEquals("", server.lastPath());
    }
}
