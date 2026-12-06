package com.gnsacademy.examkiosk;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.Service;
import android.content.Context;
import android.content.Intent;
import android.content.pm.ServiceInfo;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Matrix;
import android.os.Build;
import android.os.IBinder;
import android.os.PowerManager;
import android.util.Base64;
import android.util.Log;

import androidx.core.content.ContextCompat;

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
 * 📡 화면이 꺼져도 송출되는 카메라 중계 (포그라운드 서비스).
 *
 * 화면이 꺼지면 WebView 의 JS 타이머가 멈춰 페이지 송출이 끊긴다.
 * 그래서 페이지가 ‘📡 카메라 송출’을 켜면 이 서비스가 미리 켜져 있다가,
 * 앱이 뒤로 가거나 화면이 꺼지는 순간(onStop)부터 **네이티브 Java 로 직접**
 * Supabase(gns_state)에 프리뷰를 올리고 촬영 요청(shoot)을 받아 고화질 사진을 올린다.
 *
 *   gns-remote-cam-{자리}      ← 고화질 촬영본 (img · reqId · shotTs · camReady)
 *   gns-remote-cam-{자리}-pv   ← 640px 프리뷰 (preview · ts · zoom · camReady)
 *   gns-remote-cam-{자리}-ctl  ← 태블릿: viewerPing · shoot{cmd,reqId,ts} · zoom
 *
 * 앱 화면이 다시 앞으로 나오면(onStart) 이 서비스는 잠시 쉬고, 페이지(WebView)가 다시 송출을 맡는다.
 * (같은 행을 두 곳에서 동시에 덮어쓰지 않도록 송출 주인을 한 번에 하나만 둔다)
 */
public class RelayService extends Service {

    private static final String TAG = "GNSExamKiosk";

    public static final String ACTION_START = "com.gnsacademy.examkiosk.relay.START";
    public static final String ACTION_OPTS = "com.gnsacademy.examkiosk.relay.OPTS";
    public static final String ACTION_VISIBLE = "com.gnsacademy.examkiosk.relay.VISIBLE";
    public static final String ACTION_STOP = "com.gnsacademy.examkiosk.relay.STOP";

    private static final String TABLE = "gns_state";
    private static final String CHANNEL = "gns_relay";
    private static final int NOTIF_ID = 7251;

    private static final long VIEWER_ACTIVE_MS = 15000L;
    private static final long PREVIEW_MS = 1000L;
    private static final long SHOT_MAX_W = 1600;
    private static final long PREVIEW_MAX_W = 640;

    /** MainActivity 가 만든 USB 웹캠을 서비스가 같이 본다. */
    private static volatile UvcWebcam camera;
    private static volatile boolean running = false;

    private volatile boolean alive = false;
    private volatile boolean visible = true;
    private volatile String baseUrl = "";
    private volatile String apiKey = "";
    private volatile int seat = 1;
    private volatile double zoom = 1.0;
    private volatile boolean flipV = false;
    private volatile boolean rot180 = false;

    private volatile String ctlAt = "";
    private volatile long peerAt = 0L;
    private volatile String lastReq = "";
    private volatile String pendingShot = null;
    private volatile long lastPreviewAt = 0L;
    private volatile boolean sending = false;
    private volatile boolean lastViewer = false;
    private volatile String lastError = null;
    private volatile long lastNotifAt = 0L;

    private Thread worker;
    private PowerManager.WakeLock wake;

    /* ───────────────────── 바깥(앱·페이지)에서 부르는 입구 ───────────────────── */

    public static void bindCamera(UvcWebcam cam) {
        camera = cam;
    }

    public static boolean isRunning() {
        return running;
    }

    /** 페이지의 📡 카메라 송출이 켜질 때 — 앱이 화면에 보이는 동안 부르므로 포그라운드 서비스 시작이 허용된다. */
    public static boolean start(Context ctx, String url, String key, int seat,
                                double zoom, boolean flipV, boolean rot180) {
        if (ctx == null || url == null || key == null) return false;
        final String u = url.trim();
        final String k = key.trim();
        if (u.isEmpty() || k.isEmpty()) return false;
        final Intent i = new Intent(ctx, RelayService.class)
                .setAction(ACTION_START)
                .putExtra("url", u)
                .putExtra("key", k)
                .putExtra("seat", seat)
                .putExtra("zoom", zoom)
                .putExtra("flipV", flipV)
                .putExtra("rot180", rot180);
        try {
            ContextCompat.startForegroundService(ctx, i);
            return true;
        } catch (Throwable t) {
            Log.w(TAG, "relay start", t);
            return false;
        }
    }

    /** 자리·배율·상하반전이 바뀌었을 때 (이미 켜져 있는 서비스에만 의미가 있다) */
    public static void updateOpts(Context ctx, int seat, double zoom, boolean flipV, boolean rot180) {
        if (ctx == null || !running) return;
        final Intent i = new Intent(ctx, RelayService.class)
                .setAction(ACTION_OPTS)
                .putExtra("seat", seat)
                .putExtra("zoom", zoom)
                .putExtra("flipV", flipV)
                .putExtra("rot180", rot180);
        try {
            ctx.startService(i);
        } catch (Throwable t) {
            Log.w(TAG, "relay opts", t);
        }
    }

    /** 앱 화면이 앞으로 나오면(켜짐) / 뒤로 가면(꺼짐) 송출 주인을 바꾼다. */
    public static void setVisible(Context ctx, boolean on) {
        if (ctx == null || !running) return;
        final Intent i = new Intent(ctx, RelayService.class)
                .setAction(ACTION_VISIBLE)
                .putExtra("visible", on);
        try {
            ctx.startService(i);
        } catch (Throwable t) {
            Log.w(TAG, "relay visible", t);
        }
    }

    public static void stop(Context ctx) {
        if (ctx == null) return;
        final Intent i = new Intent(ctx, RelayService.class).setAction(ACTION_STOP);
        try {
            ctx.startService(i);
        } catch (Throwable t) {
            Log.w(TAG, "relay stop", t);
        }
    }

    /* ───────────────────────── 서비스 수명 ───────────────────────── */

    @Override
    public IBinder onBind(Intent intent) {
        return null;
    }

    @Override
    public int onStartCommand(Intent intent, int flags, int startId) {
        final String action = intent != null ? intent.getAction() : null;

        if (ACTION_STOP.equals(action)) {
            shutdown();
            return START_NOT_STICKY;
        }

        if (ACTION_START.equals(action) && intent != null) {
            baseUrl = trimSlash(intent.getStringExtra("url"));
            apiKey = safe(intent.getStringExtra("key"));
            seat = intent.getIntExtra("seat", 1);
            zoom = clampZoom(intent.getDoubleExtra("zoom", 1.0));
            flipV = intent.getBooleanExtra("flipV", false);
            rot180 = intent.getBooleanExtra("rot180", false);
            ctlAt = "";
            lastReq = "";
            pendingShot = null;
            peerAt = 0L;
            lastPreviewAt = 0L;
            lastError = null;
            visible = true;
            alive = true;
            running = true;
            startAsForeground();
            ensureWorker();
            paintNotification(true);
            return START_NOT_STICKY;
        }

        if (ACTION_OPTS.equals(action) && intent != null) {
            seat = intent.getIntExtra("seat", seat);
            zoom = clampZoom(intent.getDoubleExtra("zoom", zoom));
            flipV = intent.getBooleanExtra("flipV", flipV);
            rot180 = intent.getBooleanExtra("rot180", rot180);
            return START_NOT_STICKY;
        }

        if (ACTION_VISIBLE.equals(action) && intent != null) {
            final boolean on = intent.getBooleanExtra("visible", true);
            if (on != visible) {
                visible = on;
                if (on) releaseWake();
                else acquireWake();
                paintNotification(true);
            }
            return START_NOT_STICKY;
        }

        /* 시스템이 되살린 빈 인텐트 — 설정이 없으니 스스로 내려간다 */
        if (!alive) stopSelf();
        return START_NOT_STICKY;
    }

    private void startAsForeground() {
        ensureChannel();
        try {
            if (Build.VERSION.SDK_INT >= 29) {
                startForeground(NOTIF_ID, buildNotif(),
                        ServiceInfo.FOREGROUND_SERVICE_TYPE_CONNECTED_DEVICE);
            } else {
                startForeground(NOTIF_ID, buildNotif());
            }
        } catch (Throwable t) {
            Log.w(TAG, "startForeground", t);
            try {
                startForeground(NOTIF_ID, buildNotif());
            } catch (Throwable t2) {
                Log.w(TAG, "startForeground fallback", t2);
                shutdown();
            }
        }
    }

    private void shutdown() {
        alive = false;
        running = false;
        if (worker != null) {
            worker.interrupt();
            worker = null;
        }
        releaseWake();
        try {
            stopForeground(true);
        } catch (Throwable t) {
            Log.w(TAG, "stopForeground", t);
        }
        stopSelf();
    }

    @Override
    public void onDestroy() {
        alive = false;
        running = false;
        if (worker != null) {
            worker.interrupt();
            worker = null;
        }
        releaseWake();
        super.onDestroy();
    }

    /* ───────────────────────── 송출 일꾼 ───────────────────────── */

    private void ensureWorker() {
        if (worker != null && worker.isAlive()) return;
        worker = new Thread(new Runnable() {
            @Override
            public void run() {
                loop();
            }
        }, "gns-relay");
        worker.start();
    }

    private void loop() {
        while (alive) {
            try {
                if (visible) {
                    /* 앱 화면이 켜져 있으면 페이지가 송출을 맡는다 — 여기서는 쉰다 */
                    for (int i = 0; i < 8 && alive; i++) sleep(120);
                    continue;
                }
                tick();
            } catch (Throwable t) {
                Log.w(TAG, "relay tick", t);
            }
            sleep(visible ? 200 : 700);
        }
    }

    private void tick() {
        final long now = System.currentTimeMillis();
        if (baseUrl.isEmpty() || apiKey.isEmpty()) return;

        try {
            pollCtl();
        } catch (Throwable t) {
            noteFail("명령 확인 실패", t);
        }

        final boolean viewer = peerAt > 0 && (now - peerAt) < VIEWER_ACTIVE_MS;

        final String shot = takePendingShot();
        if (shot != null) {
            try {
                sendShot(shot);
            } catch (Throwable t) {
                noteFail("촬영 전송 실패", t);
            }
        }

        if (viewer && !sending && System.currentTimeMillis() - lastPreviewAt >= PREVIEW_MS) {
            try {
                sendPreview();
            } catch (Throwable t) {
                noteFail("미리보기 전송 실패", t);
            }
        }

        if (viewer != lastViewer) {
            lastViewer = viewer;
            paintNotification(true);
        }
    }

    private String takePendingShot() {
        synchronized (this) {
            final String s = pendingShot;
            pendingShot = null;
            return s;
        }
    }

    private void sleep(long ms) {
        try {
            Thread.sleep(ms);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }

    /* ───────────────────── 태블릿 명령(ctl) 받기 ───────────────────── */

    private void pollCtl() throws Exception {
        final JSONObject row = getRow(rowId("-ctl"), ctlAt);
        if (row == null) return;
        ctlAt = row.optString("updated_at", "");
        final JSONObject d = row.optJSONObject("students");
        if (d == null) return;

        if (d.has("viewerPing")) peerAt = d.optLong("viewerPing", 0L);

        if (d.has("zoom")) {
            final double z = d.optDouble("zoom", zoom);
            if (z >= 1.0 && z <= 3.0) zoom = clampZoom(z);
        }

        final JSONObject sh = d.optJSONObject("shoot");
        if (sh != null && "shoot".equals(sh.optString("cmd"))) {
            final String rid = safe(sh.optString("reqId", ""));
            if (!rid.isEmpty() && !rid.equals(lastReq)) {
                lastReq = rid;
                synchronized (this) {
                    pendingShot = rid;
                }
            }
        }
    }

    /* ───────────────────── Supabase 올리기 ───────────────────── */

    private void sendPreview() {
        sending = true;
        try {
            final byte[] jpeg = grabJpeg(640, 55);
            if (jpeg == null) {
                noteFail("웹캠 화면이 아직 없습니다", null);
                return;
            }
            final JSONObject d = new JSONObject();
            d.put("v", 1);
            d.put("seat", seat);
            d.put("preview", dataUrl(jpeg));
            d.put("ts", System.currentTimeMillis());
            d.put("camReady", true);
            d.put("zoom", zoom);
            putRow(rowId("-pv"), d);
            lastPreviewAt = System.currentTimeMillis();
            if (lastError != null) {
                lastError = null;
                paintNotification(true);
            }
        } catch (Throwable t) {
            noteFail("미리보기 전송 실패", t);
        } finally {
            sending = false;
        }
    }

    private void sendShot(String reqId) {
        sending = true;
        try {
            final byte[] jpeg = grabJpeg(1600, 85);
            if (jpeg == null) {
                noteFail("웹캠 화면이 아직 없습니다", null);
                return;
            }
            final JSONObject d = new JSONObject();
            d.put("v", 1);
            d.put("seat", seat);
            d.put("img", dataUrl(jpeg));
            d.put("reqId", reqId);
            d.put("shotTs", System.currentTimeMillis());
            d.put("camReady", true);
            putRow(rowId(""), d);
            if (lastError != null) {
                lastError = null;
            }
            paintNotification(true);
        } catch (Throwable t) {
            noteFail("촬영 전송 실패", t);
        } finally {
            sending = false;
        }
    }

    private String rowId(String kind) {
        return "gns-remote-cam-" + seat + (kind == null ? "" : kind);
    }

    private static String dataUrl(byte[] jpeg) {
        return "data:image/jpeg;base64," + Base64.encodeToString(jpeg, Base64.NO_WRAP);
    }

    private JSONObject getRow(String id, String since) throws Exception {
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

    private void putRow(String id, JSONObject students) throws Exception {
        final JSONObject body = new JSONObject();
        body.put("id", id);
        body.put("students", students);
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

    private static String readAll(InputStream in) {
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

    private static String isoNow() {
        final SimpleDateFormat f = new SimpleDateFormat("yyyy-MM-dd'T'HH:mm:ss.SSS'Z'", Locale.US);
        f.setTimeZone(TimeZone.getTimeZone("UTC"));
        return f.format(new Date());
    }

    private static String enc(String s) {
        try {
            return URLEncoder.encode(s == null ? "" : s, "UTF-8");
        } catch (Throwable t) {
            return "";
        }
    }

    private static String shorten(String s) {
        final String t = (s == null ? "" : s).replaceAll("\\s+", " ").trim();
        return t.length() > 70 ? t.substring(0, 70) : t;
    }

    private static String trimSlash(String s) {
        String v = s == null ? "" : s.trim();
        while (v.endsWith("/")) v = v.substring(0, v.length() - 1);
        return v;
    }

    private static String safe(String s) {
        return s == null ? "" : s;
    }

    private static double clampZoom(double z) {
        if (Double.isNaN(z)) return 1.0;
        if (z < 1.0) return 1.0;
        if (z > 3.0) return 3.0;
        return Math.round(z * 10.0) / 10.0;
    }

    /* ───────────────────── 프레임 → 확대·반전 JPEG ───────────────────── */

    private byte[] grabJpeg(int maxW, int quality) {
        final UvcWebcam cam = camera;
        if (cam == null) return null;

        String du;
        try {
            du = cam.getLatestFrameBase64();
        } catch (Throwable t) {
            return null;
        }
        if (du == null || du.length() < 128) return null;

        final int comma = du.indexOf(',');
        final String b64 = comma >= 0 ? du.substring(comma + 1) : du;
        byte[] raw;
        try {
            raw = Base64.decode(b64, Base64.DEFAULT);
        } catch (Throwable t) {
            return null;
        }
        Bitmap src;
        try {
            src = BitmapFactory.decodeByteArray(raw, 0, raw.length);
        } catch (Throwable t) {
            return null;
        }
        if (src == null) return null;

        Bitmap frame = null;
        boolean frameIsSrc = true;
        try {
            final int sw = src.getWidth(), sh = src.getHeight();
            if (sw < 8 || sh < 8) return null;

            final double z = clampZoom(zoom);
            int cw = (int) Math.round(sw / z);
            int ch = (int) Math.round(sh / z);
            if (cw < 8) cw = 8;
            if (ch < 8) ch = 8;
            if (cw > sw) cw = sw;
            if (ch > sh) ch = sh;
            final int cx = (sw - cw) / 2;
            final int cy = (sh - ch) / 2;

            /* 페이지(camSaveTf)와 같은 규칙 — rot180 은 180° 회전, flipV 는 상하 반전, 둘 다면 좌우 반전 */
            final boolean flipX = rot180;
            final boolean flipY = flipV != rot180;

            if (!flipX && !flipY) {
                frame = Bitmap.createBitmap(src, cx, cy, cw, ch);
            } else {
                final Matrix m = new Matrix();
                m.postScale(flipX ? -1f : 1f, flipY ? -1f : 1f, cw / 2f, ch / 2f);
                frame = Bitmap.createBitmap(src, cx, cy, cw, ch, m, true);
            }
            frameIsSrc = (frame == src);

            final float sc = Math.min(1f, maxW / (float) Math.max(cw, ch));
            final int tw = Math.max(2, Math.round(cw * sc));
            final int th = Math.max(2, Math.round(ch * sc));
            if (tw != frame.getWidth() || th != frame.getHeight()) {
                final Bitmap scaled = Bitmap.createScaledBitmap(frame, tw, th, true);
                if (scaled != frame) {
                    if (!frameIsSrc) frame.recycle();
                    frame = scaled;
                    frameIsSrc = false;
                }
            }

            final ByteArrayOutputStream out = new ByteArrayOutputStream(Math.max(16384, tw * th / 4));
            frame.compress(Bitmap.CompressFormat.JPEG, quality, out);
            return out.toByteArray();
        } catch (Throwable t) {
            Log.w(TAG, "grabJpeg", t);
            return null;
        } finally {
            if (frame != null && !frameIsSrc && !frame.isRecycled()) frame.recycle();
            if (!src.isRecycled()) src.recycle();
        }
    }

    /* ───────────────────── 상시 알림 ───────────────────── */

    private void ensureChannel() {
        if (Build.VERSION.SDK_INT < 26) return;
        final NotificationManager nm = (NotificationManager) getSystemService(Context.NOTIFICATION_SERVICE);
        if (nm == null) return;
        if (nm.getNotificationChannel(CHANNEL) != null) return;
        final NotificationChannel ch = new NotificationChannel(
                CHANNEL, "카메라 송출", NotificationManager.IMPORTANCE_LOW);
        ch.setDescription("화면이 꺼져도 USB 웹캠 송출을 유지합니다");
        ch.setShowBadge(false);
        nm.createNotificationChannel(ch);
    }

    private Notification buildNotif() {
        final Intent open = new Intent(this, MainActivity.class)
                .addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP | Intent.FLAG_ACTIVITY_NEW_TASK);
        final PendingIntent pi = PendingIntent.getActivity(
                this, 0, open, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);

        final Notification.Builder b = Build.VERSION.SDK_INT >= 26
                ? new Notification.Builder(this, CHANNEL)
                : new Notification.Builder(this);

        b.setSmallIcon(R.drawable.ic_relay)
                .setContentTitle("📡 GNS 원격 카메라 송출 중")
                .setContentText(notifText())
                .setOngoing(true)
                .setOnlyAlertOnce(true)
                .setShowWhen(false)
                .setContentIntent(pi);
        if (Build.VERSION.SDK_INT >= 21) b.setCategory(Notification.CATEGORY_SERVICE);
        return b.build();
    }

    private String notifText() {
        final String where = seat + "번 자리";
        String t = visible
                ? where + " · 화면을 꺼도 계속 송출됩니다"
                : where + " · 화면 꺼짐, 송출 유지 중";
        if (lastError != null) t = t + " · ⚠️ " + lastError;
        return t;
    }

    private void paintNotification(boolean force) {
        final long now = System.currentTimeMillis();
        if (!force && now - lastNotifAt < 5000L) return;
        lastNotifAt = now;
        try {
            final NotificationManager nm = (NotificationManager) getSystemService(Context.NOTIFICATION_SERVICE);
            if (nm != null) nm.notify(NOTIF_ID, buildNotif());
        } catch (Throwable t) {
            Log.w(TAG, "notify", t);
        }
    }

    private void noteFail(String what, Throwable t) {
        final String detail = t == null ? "" : shorten(String.valueOf(t.getMessage()));
        lastError = detail.isEmpty() ? what : what + "(" + detail + ")";
        Log.w(TAG, "relay: " + lastError, t);
        paintNotification(false);
    }

    /* ───────────────────── 절전 방지 ───────────────────── */

    private void acquireWake() {
        if (wake != null && wake.isHeld()) return;
        try {
            final PowerManager pm = (PowerManager) getSystemService(Context.POWER_SERVICE);
            if (pm == null) return;
            if (wake == null) {
                wake = pm.newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "GNSExamKiosk:relay");
                wake.setReferenceCounted(false);
            }
            wake.acquire();
        } catch (Throwable t) {
            Log.w(TAG, "wake acquire", t);
        }
    }

    private void releaseWake() {
        try {
            if (wake != null && wake.isHeld()) wake.release();
        } catch (Throwable t) {
            Log.w(TAG, "wake release", t);
        }
        wake = null;
    }
}
