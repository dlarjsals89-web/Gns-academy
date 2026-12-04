package com.gnsacademy.examkiosk;

import android.webkit.JavascriptInterface;

/**
 * 시험장 페이지(exam-zone.html)가 부르는 다리.
 * window.GnsNativeWebcam.isConnected() / getWidth() / getHeight() / getLatestFrameBase64()
 */
public class NativeWebcamJs {

    private final UvcWebcam cam;

    public NativeWebcamJs(UvcWebcam cam) {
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
}
