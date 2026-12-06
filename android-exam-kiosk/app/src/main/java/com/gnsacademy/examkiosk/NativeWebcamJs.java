package com.gnsacademy.examkiosk;

import android.content.Context;
import android.util.Log;
import android.webkit.JavascriptInterface;

/**
 * 시험장 페이지(exam-zone.html)가 부르는 다리.
 *
 * · 화면에 보이는 웹캠  : isConnected() / getWidth() / getHeight() / getLatestFrameBase64()
 * · 화면이 꺼져도 송출 : startBackgroundRelay(url, key, seat, zoom, flipV, rot180)
 *                        updateRelayOpts(seat, zoom, flipV, rot180) / stopBackgroundRelay()
 *
 * 백그라운드 송출은 앱 안의 포그라운드 서비스(RelayService)가 맡는다 —
 * 화면이 꺼져 WebView 의 타이머가 멈춰도 계속 Supabase 에 올라간다.
 */
public class NativeWebcamJs {

    private static final String TAG = "GNSExamKiosk";

    private final Context ctx;
    private final UvcWebcam cam;

    public NativeWebcamJs(Context ctx, UvcWebcam cam) {
        this.ctx = ctx != null ? ctx.getApplicationContext() : null;
        this.cam = cam;
    }

    @JavascriptInterface
    public boolean isConnected() {
        return cam != null && cam.isConnected();
    }

    @JavascriptInterface
    public int getWidth() {
        return cam != null ? cam.getWidth() : 0;
    }

    @JavascriptInterface
    public int getHeight() {
        return cam != null ? cam.getHeight() : 0;
    }

    /** "data:image/jpeg;base64,…" 최신 프레임 · 아직 없으면 null */
    @JavascriptInterface
    public String getLatestFrameBase64() {
        try {
            return cam != null ? cam.getLatestFrameBase64() : null;
        } catch (Throwable t) {
            return null;
        }
    }

    /** 화면 안내 문구용 (없어도 페이지는 동작한다) */
    @JavascriptInterface
    public String getStatus() {
        return cam != null ? cam.getStatus() : "";
    }

    /* ───────────── 화면이 꺼져도 송출 (네이티브 백그라운드 중계) ───────────── */

    /**
     * 📡 카메라 송출이 켜질 때 페이지가 부른다. 앱이 화면에 보이는 동안 불러야 한다
     * (안드로이드 12+ 는 뒤에 있는 앱이 포그라운드 서비스를 새로 시작하는 것을 막는다).
     *
     * @return 시작 요청을 넣었으면 true
     */
    @JavascriptInterface
    public boolean startBackgroundRelay(String supabaseUrl, String supabaseKey,
                                        double seat, double zoom, boolean flipV, boolean rot180) {
        if (ctx == null) return false;
        try {
            final boolean ok = RelayService.start(ctx, supabaseUrl, supabaseKey,
                    (int) Math.round(seat), zoom, flipV, rot180);
            Log.d(TAG, "startBackgroundRelay seat=" + (int) Math.round(seat)
                    + " zoom=" + zoom + " flipV=" + flipV + " rot180=" + rot180 + " → " + ok);
            return ok;
        } catch (Throwable t) {
            Log.w(TAG, "startBackgroundRelay", t);
            return false;
        }
    }

    /** 자리·배율·상하 반전이 바뀌었을 때 (송출을 끄지 않고 값만 갱신) */
    @JavascriptInterface
    public void updateRelayOpts(double seat, double zoom, boolean flipV, boolean rot180) {
        if (ctx == null) return;
        try {
            RelayService.updateOpts(ctx, (int) Math.round(seat), zoom, flipV, rot180);
        } catch (Throwable t) {
            Log.w(TAG, "updateRelayOpts", t);
        }
    }

    /** 송출을 닫으면 부른다 — 상시 알림과 절전 방지를 함께 내린다. */
    @JavascriptInterface
    public void stopBackgroundRelay() {
        if (ctx == null) return;
        try {
            RelayService.stop(ctx);
        } catch (Throwable t) {
            Log.w(TAG, "stopBackgroundRelay", t);
        }
    }

    /** 지금 네이티브 송출이 돌고 있는지 (페이지가 상태 문구에 쓸 수 있다) */
    @JavascriptInterface
    public boolean isBackgroundRelayRunning() {
        return RelayService.isRunning();
    }
}
