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

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.net.InetAddress;
import java.net.ServerSocket;
import java.net.Socket;
import java.nio.charset.StandardCharsets;

/**
 * 알림이 실제로 뜨는지 끝까지 확인한다.
 *   가짜 Supabase(gns_state 한 줄) → CloudClient → PassChecker → Notification
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 35)
public class NotificationFlowTest {

    private TinyServer server;
    private Context ctx;

    /** 가짜 Supabase — 어떤 GET 이 와도 gns_state 한 줄을 돌려준다 */
    static class TinyServer implements Runnable {
        final ServerSocket socket;
        private volatile String body = "{}";
        private volatile boolean running = true;

        TinyServer() throws IOException {
            socket = new ServerSocket(0, 20, InetAddress.getByName("127.0.0.1"));
        }

        int port() {
            return socket.getLocalPort();
        }

        void set(String rowJson) {
            body = rowJson;
        }

        void start() {
            Thread t = new Thread(this, "fake-supabase");
            t.setDaemon(true);
            t.start();
        }

        @Override
        public void run() {
            while (running) {
                try (Socket s = socket.accept()) {
                    BufferedReader in = new BufferedReader(
                            new InputStreamReader(s.getInputStream(), StandardCharsets.UTF_8));
                    String line;
                    while ((line = in.readLine()) != null && !line.isEmpty()) {
                        // 요청 헤더는 읽고 버린다
                    }
                    byte[] payload = ("[" + body + "]").getBytes(StandardCharsets.UTF_8);
                    String head = "HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: "
                            + payload.length + "\r\nConnection: close\r\n\r\n";
                    OutputStream out = s.getOutputStream();
                    out.write(head.getBytes(StandardCharsets.UTF_8));
                    out.write(payload);
                    out.flush();
                } catch (IOException ignored) {
                    // 소켓이 닫히면 끝
                }
            }
        }

        void stop() {
            running = false;
            try {
                socket.close();
            } catch (IOException ignored) {
            }
        }
    }

    private String url() {
        return "http://127.0.0.1:" + server.port();
    }

    private static String row(String records) {
        return "{\"students\":{\"students\":[{\"id\":\"s1\",\"name\":\"임건민\",\"grade\":\"중1\"}]},"
                + "\"exams\":{\"version\":1,\"records\":[" + records + "]}}";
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
        Prefs.setKey(ctx, "test-anon-key");
        Prefs.setStudent(ctx, "s1", "임건민");
        Prefs.setNotifyOn(ctx, true);
        Prefs.setLastAt(ctx, 0L);
        server = new TinyServer();
        server.start();
        Prefs.setUrl(ctx, url());
    }

    @After
    public void tearDown() {
        if (server != null) server.stop();
        Prefs.setLastAt(ctx, 0L);
        Prefs.setKey(ctx, "");
    }

    @Test
    public void 처음_연결할_때는_지난_합격으로_알림을_쏘지_않는다() {
        server.set(row(record("e1", "calc", 90, true, 1000L, "s1", "임건민")));

        PassChecker.Result r = PassChecker.check(ctx);

        assertTrue(r.ok());
        assertEquals(0, r.newPass);
        assertEquals(0, notifications().length);
        assertEquals(1000L, Prefs.lastAt(ctx));   // 기준점만 잡는다
    }

    @Test
    public void 새로_합격하면_통과닷_알림이_뜬다() {
        server.set(row(record("e1", "calc", 70, false, 2000L, "s1", "임건민") + ","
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
        server.set(row(record("e3", "app", 40, false, 3000L, "s1", "임건민")));
        Prefs.setLastAt(ctx, 1000L);

        PassChecker.Result r = PassChecker.check(ctx);

        assertEquals(0, r.newPass);
        assertEquals(0, notifications().length);
        assertFalse(r.message.contains("알림"));
        assertEquals(3000L, Prefs.lastAt(ctx));   // 본 시각은 앞으로 간다
    }

    @Test
    public void 다른_학생_기록으로는_알림이_없다() {
        server.set(row(record("e4", "calc", 100, true, 3000L, "s2", "홍길동")));
        Prefs.setLastAt(ctx, 1000L);

        PassChecker.Result r = PassChecker.check(ctx);

        assertEquals(0, r.newPass);
        assertEquals(0, notifications().length);
    }

    @Test
    public void 키가_없으면_조용히_실패하고_알림은_없다() {
        Prefs.setKey(ctx, "");

        PassChecker.Result r = PassChecker.check(ctx);

        assertEquals(PassChecker.STATUS_NOKEY, r.status);
        assertEquals(0, notifications().length);
    }
}
