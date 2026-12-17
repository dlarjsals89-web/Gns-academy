package kr.gnsacademy.student;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;
import static org.robolectric.Shadows.shadowOf;

import android.Manifest;
import android.app.Application;
import android.app.Notification;
import android.app.NotificationManager;
import android.content.Context;

import androidx.test.core.app.ApplicationProvider;

import org.junit.After;
import org.junit.Before;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.annotation.Config;

/**
 * 알림이 실제로 뜨는지 끝까지 확인한다.
 *   가짜 Supabase RPC(gns_student_pull) → CloudClient → PassChecker → Notification
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 35)
public class NotificationFlowTest {

    private RpcServer server;
    private Context ctx;

    private String pullResponse(String records) {
        return "{\"ok\":true,\"student\":{\"id\":\"s1\",\"name\":\"임건민\",\"grade\":\"m1\"},"
                + "\"records\":[" + records + "],"
                + "\"updated_at\":\"2026-12-16T00:00:00Z\"}";
    }

    private static String record(String id, String stage, int score, boolean pass, long at,
                                 String studentId, String name) {
        return "{\"id\":\"" + id + "\",\"unit\":\"m1-lineq\",\"stage\":\"" + stage + "\","
                + "\"score\":" + score + ",\"pass\":" + pass + ",\"at\":" + at + ","
                + "\"studentId\":\"" + studentId + "\",\"name\":\"" + name + "\"}";
    }

    private Notification[] notifications() {
        NotificationManager nm = (NotificationManager) ctx.getSystemService(Context.NOTIFICATION_SERVICE);
        return shadowOf(nm).getAllNotifications().toArray(new Notification[0]);
    }

    @Before
    public void setUp() throws Exception {
        ctx = ApplicationProvider.getApplicationContext();
        shadowOf((Application) ctx).grantPermissions(Manifest.permission.POST_NOTIFICATIONS);

        server = new RpcServer();
        server.start();

        Prefs.clearSession(ctx);
        Prefs.setEndpointOverride(ctx, server.url(), "test-anon-key");
        Prefs.setSession(ctx, "tok-1", "s1", "임건민", "m1", System.currentTimeMillis() + 3600_000L);
        Prefs.setNotifyOn(ctx, true);
        Prefs.setLastAt(ctx, 0L);
    }

    @After
    public void tearDown() {
        if (server != null) server.stop();
        Prefs.clearSession(ctx);
        Prefs.clearEndpointOverride(ctx);
    }

    @Test
    public void 처음_로그인_후_확인할_때는_지난_합격으로_알림을_쏘지_않는다() throws Exception {
        server.setResponse(200, pullResponse(record("e1", "calc", 90, true, 1000L, "s1", "임건민")));

        PassChecker.Result r = PassChecker.check(ctx);

        assertTrue(r.ok());
        assertEquals(0, r.newPass);
        assertEquals(0, notifications().length);
        assertEquals(1000L, Prefs.lastAt(ctx));   // 기준점만 잡는다
        assertTrue(r.changed);                    // 받아 둔 데이터가 바뀌었다 (화면 갱신용)
        assertTrue(Prefs.cloud(ctx).contains("\"records\""));
        assertEquals("/rest/v1/rpc/gns_student_pull", server.lastPath());
        assertEquals("tok-1", new org.json.JSONObject(server.lastBody()).optString("p_token"));
    }

    @Test
    public void 새로_합격하면_통과닷_알림이_뜬다() {
        server.setResponse(200, pullResponse(
                record("e1", "calc", 70, false, 2000L, "s1", "임건민") + ","
                        + record("e2", "calc", 92, true, 3000L, "s1", "임건민")));
        Prefs.setLastAt(ctx, 1000L);

        PassChecker.Result r = PassChecker.check(ctx);

        assertEquals(1, r.newPass);
        Notification[] ns = notifications();
        assertEquals(1, ns.length);
        String title = ns[0].extras.getString(Notification.EXTRA_TITLE);
        CharSequence text = ns[0].extras.getCharSequence(Notification.EXTRA_TEXT);
        assertEquals("🎉 통과닷!", title);
        assertTrue(String.valueOf(text), String.valueOf(text).contains("일차방정식"));
        assertTrue(String.valueOf(text), String.valueOf(text).contains("계산력"));
        assertTrue(String.valueOf(text), String.valueOf(text).contains("92점"));
        assertEquals(3000L, Prefs.lastAt(ctx));
    }

    @Test
    public void 불합격만_있으면_알림이_없다() {
        server.setResponse(200, pullResponse(record("e3", "app", 40, false, 3000L, "s1", "임건민")));
        Prefs.setLastAt(ctx, 1000L);

        PassChecker.Result r = PassChecker.check(ctx);

        assertEquals(0, r.newPass);
        assertEquals(0, notifications().length);
        assertFalse(r.message.contains("알림"));
        assertEquals(3000L, Prefs.lastAt(ctx));   // 본 시각은 앞으로 간다
    }

    @Test
    public void 다른_학생_기록으로는_알림이_없다() {
        server.setResponse(200, pullResponse(record("e4", "calc", 100, true, 3000L, "s2", "홍길동")));
        Prefs.setLastAt(ctx, 1000L);

        PassChecker.Result r = PassChecker.check(ctx);

        assertEquals(0, r.newPass);
        assertEquals(0, notifications().length);
    }

    @Test
    public void 원장_체험_로그인은_기록없이_열리고_알림이_없다() {
        Prefs.setSession(ctx, "tok-p", "principal", "임건민 (원장)", "전체", System.currentTimeMillis() + 3600_000L);
        Prefs.setLastAt(ctx, 0L);
        server.setResponse(200, "{\"ok\":true,\"principal\":true,"
                + "\"student\":{\"id\":\"principal\",\"name\":\"임건민 (원장)\",\"grade\":\"전체\","
                + "\"statuses\":{},\"conquest\":{}},\"records\":[],"
                + "\"updated_at\":\"2026-12-17T00:00:00Z\"}");

        PassChecker.Result r = PassChecker.check(ctx);

        assertTrue(r.ok());
        assertEquals(0, r.newPass);
        assertEquals(0, notifications().length);
        assertEquals("원장 체험 모드로 로그인되었습니다.", r.message);
        assertTrue(Prefs.cloud(ctx).contains("\"principal\""));
        assertTrue(Prefs.cloud(ctx).contains("\"records\":[]"));
    }

    @Test
    public void 세션이_없으면_조용히_실패하고_알림은_없다() {
        Prefs.clearSession(ctx);

        PassChecker.Result r = PassChecker.check(ctx);

        assertEquals(PassChecker.STATUS_NOSESSION, r.status);
        assertEquals(0, notifications().length);
        assertEquals("", server.lastPath());   // 서버를 부르지 않는다
    }

    @Test
    public void 토큰이_만료되면_세션을_지우고_다시_로그인하게_한다() {
        server.setResponse(200, "{\"ok\":false,\"error\":\"INVALID_TOKEN\",\"message\":\"로그인이 끝났어요. 다시 로그인해 주세요.\"}");

        PassChecker.Result r = PassChecker.check(ctx);

        assertEquals(PassChecker.STATUS_AUTH, r.status);
        assertEquals("", Prefs.token(ctx));
        assertEquals("", Prefs.cloud(ctx));
        assertEquals(0, notifications().length);
    }
}
