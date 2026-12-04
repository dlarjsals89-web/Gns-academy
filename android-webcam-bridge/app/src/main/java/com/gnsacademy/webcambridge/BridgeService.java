package com.gnsacademy.webcambridge;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.Service;
import android.content.Intent;
import android.content.pm.ServiceInfo;
import android.graphics.ImageFormat;
import android.graphics.Rect;
import android.graphics.YuvImage;
import android.hardware.usb.UsbDevice;
import android.os.Build;
import android.os.Handler;
import android.os.IBinder;
import android.os.Looper;
import android.os.PowerManager;
import android.os.SystemClock;
import android.util.Log;

import androidx.core.app.NotificationCompat;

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
 * 앱을 켜 두면 이 서비스가 USB 웹캠(UVC)을 열고, 프레임을 JPEG 으로 바꿔
 * 127.0.0.1:18765 로 내보낸다. 화면을 꺼 두거나 크롬으로 넘어가도 계속 돈다.
 */
public class BridgeService extends Service implements ICameraHelper.StateCallback {

    private static final String TAG = "GNSBridge";

    public static final int PORT = 18765;
    public static final String ACTION_RESCAN = "com.gnsacademy.webcambridge.RESCAN";

    private static final String CHANNEL_ID = "webcam_bridge";
    private static final int NOTIFICATION_ID = 18765;

    /** JPEG 을 새로 만드는 최소 간격 (약 7fps) — 태블릿 발열을 줄인다 */
    private static final long MIN_JPEG_INTERVAL_MS = 140;
    private static final int JPEG_QUALITY = 80;

    private final BridgeState state = new BridgeState();
    private LocalHttpServer server;
    private ICameraHelper cameraHelper;
    private PowerManager.WakeLock wakeLock;

    private final Handler mainHandler = new Handler(Looper.getMainLooper());
    private volatile long lastJpegAt = 0L;
    private volatile boolean frameCallbackSet = false;
    private volatile int framesSeen = 0;
    private volatile List<Size> candidates = new ArrayList<>();
    private volatile int candidateIndex = 0;

    @Override
    public void onCreate() {
        super.onCreate();
        Log.d(TAG, "onCreate");

        createNotificationChannel();

        server = new LocalHttpServer(PORT, state);
        if (!server.start()) {
            state.message = "포트 " + PORT + " 을 열지 못했습니다. 앱을 완전히 껐다가 다시 실행해 주세요.";
        }

        acquireWakeLock();

        cameraHelper = new CameraHelper();
        cameraHelper.setStateCallback(this);

        // 앱을 켤 때 이미 웹캠이 꽂혀 있으면 조금 뒤에 한 번 더 확인한다
        mainHandler.postDelayed(this::rescan, 1800);
    }

    @Override
    public int onStartCommand(Intent intent, int flags, int startId) {
        startForegroundCompat();
        final String action = intent != null ? intent.getAction() : null;
        if (ACTION_RESCAN.equals(action)) {
            mainHandler.postDelayed(this::rescan, 200);
        }
        return START_STICKY;
    }

    @Override
    public IBinder onBind(Intent intent) {
        return null;
    }

    @Override
    public void onDestroy() {
        Log.d(TAG, "onDestroy");
        mainHandler.removeCallbacksAndMessages(null);
        try {
            if (cameraHelper != null) {
                cameraHelper.release();
                cameraHelper = null;
            }
        } catch (Exception e) {
            Log.w(TAG, "release camera", e);
        }
        if (server != null) {
            server.stop();
            server = null;
        }
        releaseWakeLock();
        super.onDestroy();
    }

    /* ───────────────────────── 카메라 ───────────────────────── */

    private void rescan() {
        if (cameraHelper == null) return;
        try {
            final List<UsbDevice> list = cameraHelper.getDeviceList();
            if (list != null && !list.isEmpty()) {
                state.message = "USB 웹캠 감지 · 연결하는 중…";
                cameraHelper.selectDevice(list.get(0));
            } else {
                state.message = "USB 웹캠이 보이지 않습니다. OTG 젠더에 웹캠을 꽂아 주세요.";
            }
        } catch (Exception e) {
            Log.w(TAG, "rescan", e);
        }
    }

    @Override
    public void onAttach(UsbDevice device) {
        Log.d(TAG, "onAttach " + device.getDeviceName());
        state.message = "USB 웹캠 감지 · 권한을 확인하는 중…";
        if (cameraHelper != null) cameraHelper.selectDevice(device);
    }

    @Override
    public void onDeviceOpen(UsbDevice device, boolean isFirstOpen) {
        Log.d(TAG, "onDeviceOpen first=" + isFirstOpen);
        if (cameraHelper == null) return;
        state.message = "카메라를 여는 중…";
        candidates = orderSizes(cameraHelper.getSupportedSizeList());
        candidateIndex = 0;
        framesSeen = 0;
        Size size = candidates.isEmpty() ? null : candidates.get(0);
        if (size != null) {
            cameraHelper.openCamera(size);
        } else {
            cameraHelper.openCamera();
        }
    }

    @Override
    public void onCameraOpen(UsbDevice device) {
        Log.d(TAG, "onCameraOpen");
        if (cameraHelper == null) return;

        final Size size = cameraHelper.getPreviewSize();
        if (size != null) {
            state.width = size.width;
            state.height = size.height;
        }

        cameraHelper.startPreview();
        setFrameCallback(size);
        state.connected = true;
        state.message = "연결됨 " + state.width + "×" + state.height + " · 시험장 페이지에서 자동으로 잡힙니다";

        /* 이 크기로 영상이 안 들어오면(카메라마다 지원 포맷이 달라서) 다음 크기로 한 번 더 시도한다 */
        framesSeen = 0;
        mainHandler.removeCallbacks(frameWatchdog);
        mainHandler.postDelayed(frameWatchdog, 4000);
    }

    @Override
    public void onCameraClose(UsbDevice device) {
        Log.d(TAG, "onCameraClose");
        state.connected = false;
        state.jpeg = null;
        state.message = "카메라가 닫혔습니다. 웹캠 다시 찾기를 눌러 주세요.";
        frameCallbackSet = false;
    }

    @Override
    public void onDeviceClose(UsbDevice device) {
        Log.d(TAG, "onDeviceClose");
        state.connected = false;
        state.jpeg = null;
        frameCallbackSet = false;
    }

    @Override
    public void onDetach(UsbDevice device) {
        Log.d(TAG, "onDetach");
        state.connected = false;
        state.jpeg = null;
        state.message = "USB 웹캠이 빠졌습니다. 다시 꽂아 주세요.";
        frameCallbackSet = false;
    }

    @Override
    public void onCancel(UsbDevice device) {
        Log.d(TAG, "onCancel (permission denied)");
        state.message = "USB 권한이 거부되었습니다. 케이블을 뽑았다가 다시 꽂고 ‘허용’을 눌러 주세요.";
        state.connected = false;
        state.jpeg = null;
    }

    @Override
    public void onError(UsbDevice device, CameraException e) {
        Log.w(TAG, "onError code=" + e.getCode(), e);
        state.connected = false;
        state.jpeg = null;
        frameCallbackSet = false;
        if (candidateIndex + 1 < candidates.size()) {
            candidateIndex++;
            reopenWithCandidate();
        } else {
            state.message = "카메라를 열지 못했습니다(코드 " + e.getCode() + "). 케이블을 뽑았다가 다시 꽂아 주세요.";
        }
    }

    /** 4초 동안 프레임이 없으면 다음 크기로 다시 연다 */
    private final Runnable frameWatchdog = new Runnable() {
        @Override
        public void run() {
            if (framesSeen > 0 || cameraHelper == null) return;
            if (candidateIndex + 1 < candidates.size()) {
                Log.w(TAG, "no frames at " + state.width + "x" + state.height + " — trying next size");
                candidateIndex++;
                reopenWithCandidate();
            } else {
                state.message = "웹캠에서 영상이 오지 않습니다. 케이블을 뽑았다 다시 꽂아 주세요.";
            }
        }
    };

    private void reopenWithCandidate() {
        if (cameraHelper == null || candidates.isEmpty()) return;
        frameCallbackSet = false;
        state.connected = false;
        state.jpeg = null;
        try {
            cameraHelper.closeCamera();
        } catch (Exception e) {
            Log.w(TAG, "closeCamera", e);
        }
        final Size next = candidates.get(Math.min(candidateIndex, candidates.size() - 1));
        state.message = "카메라 다시 여는 중… (" + next.width + "×" + next.height + ")";
        mainHandler.postDelayed(() -> {
            if (cameraHelper == null) return;
            framesSeen = 0;
            state.width = next.width;
            state.height = next.height;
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
        // 남은 크기는 1600 이하끼리 큰 것부터 뒤에 붙인다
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

    private void setFrameCallback(Size size) {
        if (cameraHelper == null || frameCallbackSet) return;
        final int w = size != null ? size.width : state.width;
        final int h = size != null ? size.height : state.height;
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
                    state.jpeg = out.toByteArray();
                    state.width = w;
                    state.height = h;
                } catch (Exception e) {
                    Log.w(TAG, "frame -> jpeg", e);
                }
            }, UVCCamera.PIXEL_FORMAT_NV21);
            frameCallbackSet = true;
        } catch (Exception e) {
            Log.e(TAG, "setFrameCallback", e);
        }
    }

    /* ───────────────────── 포그라운드 · 알림 ───────────────────── */

    private void createNotificationChannel() {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.O) return;
        final NotificationManager nm = getSystemService(NotificationManager.class);
        if (nm == null) return;
        NotificationChannel ch = nm.getNotificationChannel(CHANNEL_ID);
        if (ch == null) {
            ch = new NotificationChannel(CHANNEL_ID, "웹캠 브릿지", NotificationManager.IMPORTANCE_LOW);
            ch.setShowBadge(false);
            nm.createNotificationChannel(ch);
        }
    }

    private Notification buildNotification() {
        final Intent open = new Intent(this, MainActivity.class);
        open.setFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP);
        final PendingIntent pi = PendingIntent.getActivity(this, 0, open,
                PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);

        return new NotificationCompat.Builder(this, CHANNEL_ID)
                .setSmallIcon(R.drawable.ic_stat_cam)
                .setContentTitle("GNS 웹캠 브릿지 실행 중")
                .setContentText("USB 웹캠 영상을 127.0.0.1:" + PORT + " 로 보내고 있어요")
                .setContentIntent(pi)
                .setOngoing(true)
                .setPriority(NotificationCompat.PRIORITY_LOW)
                .setCategory(NotificationCompat.CATEGORY_SERVICE)
                .build();
    }

    private void startForegroundCompat() {
        final Notification n = buildNotification();
        try {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                startForeground(NOTIFICATION_ID, n, ServiceInfo.FOREGROUND_SERVICE_TYPE_CONNECTED_DEVICE);
            } else {
                startForeground(NOTIFICATION_ID, n);
            }
        } catch (Exception e) {
            // 일부 기기에서 타입 지정이 막히면 일반 포그라운드로 다시 시도한다
            Log.w(TAG, "startForeground typed", e);
            try {
                startForeground(NOTIFICATION_ID, n);
            } catch (Exception e2) {
                Log.e(TAG, "startForeground", e2);
            }
        }
    }

    /* ───────────────────── 전원 ───────────────────── */

    private void acquireWakeLock() {
        try {
            final PowerManager pm = (PowerManager) getSystemService(POWER_SERVICE);
            if (pm == null) return;
            wakeLock = pm.newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "GNSWebcamBridge::camera");
            wakeLock.setReferenceCounted(false);
            wakeLock.acquire();
        } catch (Exception e) {
            Log.w(TAG, "wakelock", e);
        }
    }

    private void releaseWakeLock() {
        try {
            if (wakeLock != null && wakeLock.isHeld()) wakeLock.release();
        } catch (Exception ignored) {
        }
        wakeLock = null;
    }
}
