package com.gnsacademy.webcambridge;

import android.Manifest;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.provider.Settings;
import android.widget.Button;
import android.widget.ImageView;
import android.widget.TextView;
import android.widget.Toast;

import androidx.appcompat.app.AppCompatActivity;
import androidx.core.app.ActivityCompat;
import androidx.core.content.ContextCompat;

import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/**
 * 브릿지 앱 화면.
 * 서비스가 127.0.0.1:18765 로 내보내는 상태·미리보기를 그대로 읽어서 보여 준다
 * (그래서 이 화면에 보이는 것이 곧 시험장 페이지가 받는 것과 같다).
 */
public class MainActivity extends AppCompatActivity {

    private static final String EXAM_URL = "https://dlarjsals89-web.github.io/Gns-academy/exam-zone.html";
    private static final String BASE = "http://127.0.0.1:" + BridgeService.PORT;
    private static final int REQ_NOTIF = 1201;

    private TextView statusText;
    private ImageView preview;
    private TextView previewHint;

    private final Handler ui = new Handler(Looper.getMainLooper());
    private final ExecutorService net = Executors.newSingleThreadExecutor();
    private volatile boolean polling = false;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);

        statusText = findViewById(R.id.statusText);
        preview = findViewById(R.id.preview);
        previewHint = findViewById(R.id.previewHint);

        findViewById(R.id.btnOpenExam).setOnClickListener(v -> openExam());
        findViewById(R.id.btnRescan).setOnClickListener(v -> {
            final Intent i = new Intent(this, BridgeService.class);
            i.setAction(BridgeService.ACTION_RESCAN);
            startBridgeService(i);
            Toast.makeText(this, "웹캠을 다시 찾습니다", Toast.LENGTH_SHORT).show();
        });
        final Button battery = findViewById(R.id.btnBattery);
        battery.setOnClickListener(v -> openBatterySettings());

        askNotificationPermission();
        startBridgeService(new Intent(this, BridgeService.class));
    }

    @Override
    protected void onResume() {
        super.onResume();
        polling = true;
        ui.post(pollTask);
    }

    @Override
    protected void onPause() {
        polling = false;
        ui.removeCallbacks(pollTask);
        super.onPause();
    }

    @Override
    protected void onDestroy() {
        net.shutdownNow();
        super.onDestroy();
    }

    /* ─────────────── 서비스 ─────────────── */

    private void startBridgeService(Intent intent) {
        try {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                startForegroundService(intent);
            } else {
                startService(intent);
            }
        } catch (Exception e) {
            Toast.makeText(this, "브릿지를 시작하지 못했습니다: " + e.getClass().getSimpleName(), Toast.LENGTH_LONG).show();
        }
    }

    private void askNotificationPermission() {
        if (Build.VERSION.SDK_INT < 33) return;
        if (ContextCompat.checkSelfPermission(this, Manifest.permission.POST_NOTIFICATIONS)
                == PackageManager.PERMISSION_GRANTED) return;
        ActivityCompat.requestPermissions(this, new String[]{Manifest.permission.POST_NOTIFICATIONS}, REQ_NOTIF);
    }

    private void openExam() {
        try {
            startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(EXAM_URL)));
        } catch (Exception e) {
            Toast.makeText(this, "브라우저를 열지 못했습니다", Toast.LENGTH_LONG).show();
        }
    }

    private void openBatterySettings() {
        try {
            final Intent i = new Intent(Settings.ACTION_IGNORE_BATTERY_OPTIMIZATION_SETTINGS);
            i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
            startActivity(i);
            Toast.makeText(this, "목록에서 ‘GNS 웹캠 브릿지’를 찾아 ‘허용’으로 바꿔 주세요", Toast.LENGTH_LONG).show();
        } catch (Exception e) {
            try {
                startActivity(new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS,
                        Uri.parse("package:" + getPackageName())));
            } catch (Exception ignored) {
                Toast.makeText(this, "설정을 열지 못했습니다", Toast.LENGTH_SHORT).show();
            }
        }
    }

    /* ─────────────── 상태·미리보기 폴링 ─────────────── */

    private final Runnable pollTask = new Runnable() {
        @Override
        public void run() {
            if (!polling) return;
            net.execute(() -> {
                final String health = getText(BASE + "/health?t=" + System.currentTimeMillis());
                final boolean ok = health != null;
                final boolean connected = ok && health.contains("\"connected\":true");
                final String size = parseSize(health);

                Bitmap bmp = null;
                if (connected) {
                    final byte[] jpg = getBytes(BASE + "/shot.jpg?t=" + System.currentTimeMillis());
                    if (jpg != null) bmp = decode(jpg);
                }
                final Bitmap image = bmp;

                ui.post(() -> {
                    if (statusText == null) return;
                    if (!ok) {
                        statusText.setText("브릿지가 아직 준비 중입니다…");
                        statusText.setTextColor(0xFFF2A93B);
                    } else if (connected) {
                        statusText.setText("🟢 연결됨" + (size != null ? " " + size : "") + " · 시험장에서 자동 인식");
                        statusText.setTextColor(0xFF4CAF50);
                    } else {
                        statusText.setText("🟡 웹캠을 찾는 중 · OTG 젠더에 웹캠을 꽂고 권한을 허용해 주세요");
                        statusText.setTextColor(0xFFF2A93B);
                    }
                    if (image != null) {
                        preview.setImageBitmap(image);
                        previewHint.setVisibility(ImageView.GONE);
                    }
                    if (polling) ui.postDelayed(this, 700);
                });
                if (!polling) return;
            });
        }
    };

    private static String parseSize(String health) {
        if (health == null) return null;
        final String w = between(health, "\"width\":", ",");
        final String h = between(health, "\"height\":", "}");
        if (w == null || h == null) return null;
        try {
            final int wi = Integer.parseInt(w.trim());
            final int hi = Integer.parseInt(h.trim());
            if (wi <= 0 || hi <= 0) return null;
            return wi + "×" + hi;
        } catch (NumberFormatException e) {
            return null;
        }
    }

    private static String between(String s, String start, String end) {
        final int a = s.indexOf(start);
        if (a < 0) return null;
        final int b = s.indexOf(end, a + start.length());
        if (b < 0) return null;
        return s.substring(a + start.length(), b);
    }

    private static Bitmap decode(byte[] data) {
        try {
            final BitmapFactory.Options bounds = new BitmapFactory.Options();
            bounds.inJustDecodeBounds = true;
            BitmapFactory.decodeByteArray(data, 0, data.length, bounds);
            int sample = 1;
            while (bounds.outWidth / (sample * 2) >= 640) sample *= 2;
            final BitmapFactory.Options opts = new BitmapFactory.Options();
            opts.inSampleSize = sample;
            return BitmapFactory.decodeByteArray(data, 0, data.length, opts);
        } catch (Exception e) {
            return null;
        }
    }

    private static String getText(String url) {
        final byte[] b = getBytes(url);
        if (b == null) return null;
        try {
            return new String(b, "UTF-8");
        } catch (Exception e) {
            return null;
        }
    }

    private static byte[] getBytes(String url) {
        HttpURLConnection c = null;
        try {
            c = (HttpURLConnection) new URL(url).openConnection();
            c.setConnectTimeout(700);
            c.setReadTimeout(1500);
            c.setUseCaches(false);
            final int code = c.getResponseCode();
            if (code < 200 || code >= 300) return null;
            final InputStream in = c.getInputStream();
            final ByteArrayOutputStream out = new ByteArrayOutputStream(64 * 1024);
            final byte[] buf = new byte[16 * 1024];
            int n;
            while ((n = in.read(buf)) > 0) out.write(buf, 0, n);
            in.close();
            return out.toByteArray();
        } catch (Exception e) {
            return null;
        } finally {
            if (c != null) c.disconnect();
        }
    }
}
