package com.gnsacademy.examkiosk;

import android.graphics.ImageFormat;
import android.graphics.Rect;
import android.graphics.YuvImage;
import android.hardware.usb.UsbDevice;
import android.os.Handler;
import android.os.Looper;
import android.os.SystemClock;
import android.util.Base64;
import android.util.Log;

import com.herohan.uvcapp.CameraException;
import com.herohan.uvcapp.CameraHelper;
import com.herohan.uvcapp.ICameraHelper;
import com.serenegiant.usb.Size;
import com.serenegiant.usb.UVCCamera;

import java.io.ByteArrayOutputStream;
import java.nio.ByteBuffer;
import java.util.ArrayList;
import java.util.List;

/**
 * USB 웹캠(UVC)을 직접 열어 최신 프레임을 JPEG(data URL)로 들고 있는다.
 * 웹 페이지는 window.GnsNativeWebcam 으로 이 최신 사진을 그대로 받아 쓴다.
 *
 * · USB 를 꽂으면 라이브러리가 권한을 요청하고(‘허용’ 창), 허용되면 자동으로 연다.
 * · 1280×960 → 1280×720 → 1024×768 → 640×480 순으로 시도하고,
 *   그 크기로 영상이 안 들어오면 4초 뒤 다음 크기로 다시 연다.
 */
public class UvcWebcam implements ICameraHelper.StateCallback {

    private static final String TAG = "GNSExamKiosk";

    /** JPEG 을 새로 만드는 최소 간격 — 180ms 마다 물어가는 페이지에 맞춰 약 8fps 까지 */
    private static final long MIN_JPEG_INTERVAL_MS = 120;
    private static final int JPEG_QUALITY = 78;

    public interface Listener {
        void onWebcamStatus(String text, boolean connected);
    }

    private final Listener listener;
    private final Handler main = new Handler(Looper.getMainLooper());

    private CameraHelper cameraHelper;
    private volatile boolean running = false;

    private final Object frameLock = new Object();
    private volatile String latestDataUrl = null;
    private volatile int width = 0;
    private volatile int height = 0;
    private volatile boolean connected = false;
    private volatile String status = "USB 웹캠을 찾는 중…";

    private volatile long lastJpegAt = 0L;
    private volatile boolean frameCallbackSet = false;
    private volatile int framesSeen = 0;
    private volatile List<Size> candidates = new ArrayList<>();
    private volatile int candidateIndex = 0;

    public UvcWebcam(Listener listener) {
        this.listener = listener;
    }

    /* ───────────────────────── 수명 ───────────────────────── */

    public void start() {
        if (running) return;
        running = true;
        cameraHelper = new CameraHelper();
        cameraHelper.setStateCallback(this);
        setStatus("USB 웹캠을 찾는 중…", false);
        main.postDelayed(this::rescan, 1200);
        main.post(rescanLoop);
    }

    public void stop() {
        running = false;
        main.removeCallbacksAndMessages(null);
        try {
            if (cameraHelper != null) {
                cameraHelper.release();
                cameraHelper = null;
            }
        } catch (Exception e) {
            Log.w(TAG, "release camera", e);
        }
        connected = false;
        frameCallbackSet = false;
        synchronized (frameLock) {
            latestDataUrl = null;
        }
    }

    /** ‘웹캠 다시 찾기’ — 케이블을 뽑았다 꽂은 뒤 눌러 주면 된다. */
    public void rescan() {
        if (cameraHelper == null || !running) return;
        try {
            final List<UsbDevice> list = cameraHelper.getDeviceList();
            if (list != null && !list.isEmpty()) {
                setStatus("USB 웹캠 감지 · 연결하는 중…", false);
                cameraHelper.selectDevice(list.get(0));
            } else {
                setStatus("USB 웹캠이 보이지 않습니다 · OTG 젠더에 웹캠을 꽂아 주세요", false);
            }
        } catch (Exception e) {
            Log.w(TAG, "rescan", e);
        }
    }

    /** 꽂기만 하고 앱을 다시 열지 않아도 잡히도록, 연결 전에는 가끔 다시 찾는다. */
    private final Runnable rescanLoop = new Runnable() {
        @Override
        public void run() {
            if (!running) return;
            if (!connected) rescan();
            main.postDelayed(this, 6000);
        }
    };

    /* ───────────────────── 페이지가 쓰는 값 ───────────────────── */

    public boolean isConnected() {
        return connected && latestDataUrl != null;
    }

    public int getWidth() {
        return width;
    }

    public int getHeight() {
        return height;
    }

    /** "data:image/jpeg;base64,…" — 아직 사진이 없으면 null */
    public String getLatestFrameBase64() {
        return latestDataUrl;
    }

    public String getStatus() {
        return status;
    }

    private void setStatus(String text, boolean isConnected) {
        status = text;
        connected = isConnected;
        if (listener != null) {
            main.post(() -> listener.onWebcamStatus(text, isConnected));
        }
    }

    /* ───────────────────── UVC 콜백 ───────────────────── */

    @Override
    public void onAttach(UsbDevice device) {
        Log.d(TAG, "onAttach " + device.getDeviceName());
        setStatus("USB 웹캠 감지 · 권한을 확인하는 중…", false);
        if (cameraHelper != null) cameraHelper.selectDevice(device);
    }

    @Override
    public void onDeviceOpen(UsbDevice device, boolean isFirstOpen) {
        Log.d(TAG, "onDeviceOpen first=" + isFirstOpen);
        if (cameraHelper == null) return;
        setStatus("카메라를 여는 중…", false);
        candidates = orderSizes(cameraHelper.getSupportedSizeList());
        candidateIndex = 0;
        framesSeen = 0;
        final Size size = candidates.isEmpty() ? null : candidates.get(0);
        if (size != null) cameraHelper.openCamera(size);
        else cameraHelper.openCamera();
    }

    @Override
    public void onCameraOpen(UsbDevice device) {
        Log.d(TAG, "onCameraOpen");
        if (cameraHelper == null) return;
        final Size size = cameraHelper.getPreviewSize();
        if (size != null) {
            width = size.width;
            height = size.height;
        }
        cameraHelper.startPreview();
        setFrameCallback(size);
        framesSeen = 0;
        setStatus("웹캠 연결됨 " + width + "×" + height + " · 페이지에서 자동으로 잡힙니다", true);

        /* 이 크기로 영상이 안 들어오면(카메라마다 지원 포맷이 다르다) 다음 크기로 다시 연다 */
        main.removeCallbacks(frameWatchdog);
        main.postDelayed(frameWatchdog, 4000);
    }

    @Override
    public void onCameraClose(UsbDevice device) {
        Log.d(TAG, "onCameraClose");
        clearFrames();
        setStatus("카메라가 닫혔습니다 · ‘웹캠 다시 찾기’를 눌러 주세요", false);
    }

    @Override
    public void onDeviceClose(UsbDevice device) {
        Log.d(TAG, "onDeviceClose");
        clearFrames();
        setStatus("USB 웹캠 연결이 닫혔습니다", false);
    }

    @Override
    public void onDetach(UsbDevice device) {
        Log.d(TAG, "onDetach");
        clearFrames();
        setStatus("USB 웹캠이 빠졌습니다 · 다시 꽂아 주세요", false);
    }

    @Override
    public void onCancel(UsbDevice device) {
        Log.d(TAG, "onCancel (permission denied)");
        clearFrames();
        setStatus("USB 권한이 거부되었습니다 · 케이블을 뽑았다 다시 꽂고 ‘허용’을 눌러 주세요", false);
    }

    @Override
    public void onError(UsbDevice device, CameraException e) {
        Log.w(TAG, "onError code=" + e.getCode(), e);
        clearFrames();
        if (candidateIndex + 1 < candidates.size()) {
            candidateIndex++;
            reopenWithCandidate();
        } else {
            setStatus("카메라를 열지 못했습니다(코드 " + e.getCode() + ") · 케이블을 뽑았다 다시 꽂아 주세요", false);
        }
    }

    private void clearFrames() {
        synchronized (frameLock) {
            latestDataUrl = null;
        }
        frameCallbackSet = false;
    }

    /* ───────────────────── 크기 재시도 ───────────────────── */

    private final Runnable frameWatchdog = new Runnable() {
        @Override
        public void run() {
            if (framesSeen > 0 || cameraHelper == null) return;
            if (candidateIndex + 1 < candidates.size()) {
                Log.w(TAG, "no frames at " + width + "x" + height + " — trying next size");
                candidateIndex++;
                reopenWithCandidate();
            } else {
                setStatus("웹캠에서 영상이 오지 않습니다 · 케이블을 뽑았다 다시 꽂아 주세요", false);
            }
        }
    };

    private void reopenWithCandidate() {
        if (cameraHelper == null || candidates.isEmpty()) return;
        frameCallbackSet = false;
        synchronized (frameLock) {
            latestDataUrl = null;
        }
        connected = false;
        try {
            cameraHelper.closeCamera();
        } catch (Exception e) {
            Log.w(TAG, "closeCamera", e);
        }
        final Size next = candidates.get(Math.min(candidateIndex, candidates.size() - 1));
        setStatus("카메라 다시 여는 중… (" + next.width + "×" + next.height + ")", false);
        main.postDelayed(() -> {
            if (cameraHelper == null || !running) return;
            framesSeen = 0;
            width = next.width;
            height = next.height;
            cameraHelper.openCamera(next);
        }, 700);
    }

    /** 4:3 · 720p 정도가 스캔 품질과 발열의 균형이 좋다. 앞에서부터 차례로 시도한다. */
    private List<Size> orderSizes(List<Size> sizes) {
        final List<Size> out = new ArrayList<>();
        if (sizes == null || sizes.isEmpty()) return out;
        final int[][] wanted = {{1280, 960}, {1280, 720}, {1024, 768}, {960, 720}, {800, 600}, {640, 480}};
        for (int[] want : wanted) {
            for (Size s : sizes) {
                if (s.width == want[0] && s.height == want[1] && !out.contains(s)) out.add(s);
            }
        }
        final List<Size> rest = new ArrayList<>();
        for (Size s : sizes) {
            if (s.width > 1600 || s.height > 1200 || out.contains(s)) continue;
            rest.add(s);
        }
        rest.sort((a, b) -> Long.compare((long) b.width * b.height, (long) a.width * a.height));
        out.addAll(rest);
        if (out.isEmpty()) out.add(sizes.get(0));
        return out;
    }

    /* ───────────────────── 프레임 → JPEG ───────────────────── */

    private void setFrameCallback(Size size) {
        if (cameraHelper == null || frameCallbackSet) return;
        final int w = size != null ? size.width : width;
        final int h = size != null ? size.height : height;
        if (w <= 0 || h <= 0) return;
        try {
            cameraHelper.setFrameCallback(frame -> {
                framesSeen++;
                final long now = SystemClock.elapsedRealtime();
                if (now - lastJpegAt < MIN_JPEG_INTERVAL_MS) return;
                lastJpegAt = now;
                try {
                    final int need = w * h * 3 / 2;
                    final ByteBuffer buf = frame.duplicate();
                    if (buf.remaining() < need) return;
                    final byte[] nv21 = new byte[need];
                    buf.get(nv21, 0, need);

                    final YuvImage yuv = new YuvImage(nv21, ImageFormat.NV21, w, h, null);
                    final ByteArrayOutputStream out = new ByteArrayOutputStream(need / 2);
                    yuv.compressToJpeg(new Rect(0, 0, w, h), JPEG_QUALITY, out);
                    final String dataUrl = "data:image/jpeg;base64,"
                            + Base64.encodeToString(out.toByteArray(), Base64.NO_WRAP);
                    synchronized (frameLock) {
                        latestDataUrl = dataUrl;
                    }
                    width = w;
                    height = h;
                } catch (Throwable t) {
                    Log.w(TAG, "frame -> jpeg", t);
                }
            }, UVCCamera.PIXEL_FORMAT_NV21);
            frameCallbackSet = true;
        } catch (Exception e) {
            Log.e(TAG, "setFrameCallback", e);
        }
    }
}
