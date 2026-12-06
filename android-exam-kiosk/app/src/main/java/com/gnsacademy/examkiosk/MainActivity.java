package com.gnsacademy.examkiosk;

import android.Manifest;
import android.annotation.SuppressLint;
import android.content.ActivityNotFoundException;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.util.Log;
import android.view.View;
import android.view.WindowManager;
import android.webkit.ConsoleMessage;
import android.webkit.PermissionRequest;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.TextView;
import android.widget.Toast;

import androidx.appcompat.app.AppCompatActivity;
import androidx.core.app.ActivityCompat;
import androidx.core.content.ContextCompat;
import androidx.core.view.WindowCompat;
import androidx.core.view.WindowInsetsCompat;
import androidx.core.view.WindowInsetsControllerCompat;

import java.util.ArrayList;
import java.util.List;

/**
 * GNS 시험장 — 일체형 부스 앱.
 *
 * 전체 화면 WebView 가 exam-zone.html 을 직접 열고, USB 웹캠은 이 앱이 직접 열어
 * window.GnsNativeWebcam 으로 프레임을 넘긴다. (크롬·로컬 HTTP 서버를 거치지 않는다)
 *
 * 📡 카메라 송출을 켜 두면 화면이 꺼져도 송출이 이어진다 — 페이지가 켜는 순간
 * RelayService(포그라운드 서비스)가 함께 뜨고, 이 화면이 뒤로 가거나 꺼지는
 * 순간(onStop)부터 서비스가 송출을 맡는다. 다시 앞으로 나오면(onStart) 페이지가 맡는다.
 */
public class MainActivity extends AppCompatActivity {

    private static final String TAG = "GNSExamKiosk";
    private static final String HOME_URL = "https://dlarjsals89-web.github.io/Gns-academy/exam-zone.html";
    private static final String ALLOWED_HOST = "dlarjsals89-web.github.io";
    private static final int REQ_CAMERA = 3101;
    private static final int REQ_FILE = 3102;

    private WebView web;
    private TextView statusText;
    private View statusBar;
    private UvcWebcam cam;

    private ValueCallback<Uri[]> filePathCallback;
    private long lastBackAt = 0L;
    private boolean started = false;

    /**
     * 전원 버튼으로 화면이 꺼지는 순간을 바로 안다 — onStop 이 늦게 오는 기기에서도
     * 네이티브 송출로 바로 넘겨 화면이 꺼지는 순간 송출이 끊기지 않게 한다.
     */
    private final BroadcastReceiver screenReceiver = new BroadcastReceiver() {
        @Override
        public void onReceive(Context context, Intent intent) {
            final String a = intent != null ? intent.getAction() : null;
            if (Intent.ACTION_SCREEN_OFF.equals(a)) {
                RelayService.setVisible(MainActivity.this, false);
            } else if (Intent.ACTION_SCREEN_ON.equals(a)) {
                /* 잠금화면이면 아직 앱이 앞에 있지 않다 — 그때는 onStart 가 이어받는다 */
                if (started) RelayService.setVisible(MainActivity.this, true);
            }
        }
    };

    private final Handler ui = new Handler(Looper.getMainLooper());

    @SuppressLint("SetJavaScriptEnabled")
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);

        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        hideSystemBars();

        web = findViewById(R.id.webView);
        statusText = findViewById(R.id.statusText);
        statusBar = findViewById(R.id.statusBar);

        cam = new UvcWebcam((text, connected) -> paintStatus(text, connected));
        RelayService.bindCamera(cam);

        setupWebView();
        setupStatusBar();
        askPermissions();
        registerScreenReceiver();

        cam.start();
        web.loadUrl(HOME_URL);
    }

    /* ───────────────────────── WebView ───────────────────────── */

    @SuppressLint("SetJavaScriptEnabled")
    private void setupWebView() {
        final WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setDatabaseEnabled(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setUseWideViewPort(true);
        s.setLoadWithOverviewMode(true);
        s.setSupportZoom(false);
        s.setBuiltInZoomControls(false);
        s.setDisplayZoomControls(false);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        s.setJavaScriptCanOpenWindowsAutomatically(false);
        s.setMixedContentMode(WebSettings.MIXED_CONTENT_COMPATIBILITY_MODE);
        s.setUserAgentString(s.getUserAgentString() + " GNSExamKiosk/1.0");

        web.setBackgroundColor(0xFF0A0E14);
        web.setOverScrollMode(View.OVER_SCROLL_NEVER);

        /* 페이지가 부르는 USB 웹캠 다리 */
        web.addJavascriptInterface(new NativeWebcamJs(this, cam), "GnsNativeWebcam");

        web.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                final Uri u = request.getUrl();
                final String host = u.getHost();
                if (host != null && host.equalsIgnoreCase(ALLOWED_HOST)) return false;
                if (host == null) return false; // about:blank 등 페이지 내부 처리
                Toast.makeText(MainActivity.this, "이 앱에서는 학원 시험장 사이트만 열립니다", Toast.LENGTH_SHORT).show();
                return true;
            }

            @Override
            public void onPageFinished(WebView view, String url) {
                Log.d(TAG, "onPageFinished " + url);
            }

            @Override
            public void onReceivedError(WebView view, WebResourceRequest request, WebResourceError error) {
                if (request != null && request.isForMainFrame()) {
                    Toast.makeText(MainActivity.this,
                            "인터넷 연결을 확인하고 위쪽 🔄 를 눌러 주세요", Toast.LENGTH_LONG).show();
                }
            }
        });

        web.setWebChromeClient(new WebChromeClient() {
            @Override
            public void onPermissionRequest(final PermissionRequest request) {
                // 내장 카메라로 여는 예비 경로 — 페이지가 요청하면 그대로 허용한다
                runOnUiThread(() -> {
                    try {
                        request.grant(request.getResources());
                    } catch (Exception e) {
                        Log.w(TAG, "grant permission", e);
                    }
                });
            }

            @Override
            public boolean onShowFileChooser(WebView view, ValueCallback<Uri[]> callback,
                                             FileChooserParams params) {
                if (filePathCallback != null) filePathCallback.onReceiveValue(null);
                filePathCallback = callback;
                try {
                    final Intent i = new Intent(Intent.ACTION_GET_CONTENT);
                    i.addCategory(Intent.CATEGORY_OPENABLE);
                    i.setType("image/*");
                    if (params != null && params.getMode() == FileChooserParams.MODE_OPEN_MULTIPLE) {
                        i.putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true);
                    }
                    startActivityForResult(Intent.createChooser(i, "사진 고르기"), REQ_FILE);
                    return true;
                } catch (ActivityNotFoundException e) {
                    filePathCallback = null;
                    Toast.makeText(MainActivity.this, "사진을 고를 앱을 찾지 못했습니다", Toast.LENGTH_LONG).show();
                    return false;
                }
            }

            @Override
            public boolean onConsoleMessage(ConsoleMessage m) {
                Log.d(TAG, "console " + m.message());
                return true;
            }
        });
    }

    @Override
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        if (requestCode == REQ_FILE) {
            Uri[] results = null;
            if (resultCode == RESULT_OK && data != null) {
                if (data.getClipData() != null) {
                    final int n = data.getClipData().getItemCount();
                    results = new Uri[n];
                    for (int i = 0; i < n; i++) results[i] = data.getClipData().getItemAt(i).getUri();
                } else if (data.getData() != null) {
                    results = new Uri[]{data.getData()};
                }
            }
            if (filePathCallback != null) {
                filePathCallback.onReceiveValue(results);
                filePathCallback = null;
            }
            return;
        }
        super.onActivityResult(requestCode, resultCode, data);
    }

    /* ─────────────────── 작은 상태 바 (웹캠 + 새로고침) ─────────────────── */

    private void setupStatusBar() {
        findViewById(R.id.btnReload).setOnClickListener(v -> {
            web.reload();
            toast("새로고침");
        });
        findViewById(R.id.btnRescan).setOnClickListener(v -> {
            cam.rescan();
            toast("웹캠을 다시 찾습니다");
        });
    }

    private void paintStatus(String text, boolean connected) {
        if (statusText == null) return;
        statusText.setText("🎥 " + text);
        statusText.setTextColor(connected ? 0xFF61E08A : 0xFFF2C14E);
    }

    /* ───────────────────── 화면 · 권한 ───────────────────── */

    private void hideSystemBars() {
        final WindowInsetsControllerCompat ctl =
                WindowCompat.getInsetsController(getWindow(), getWindow().getDecorView());
        if (ctl != null) {
            ctl.hide(WindowInsetsCompat.Type.systemBars());
            ctl.setSystemBarsBehavior(WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
        }
    }

    private void askPermissions() {
        final List<String> need = new ArrayList<>();
        if (ContextCompat.checkSelfPermission(this, Manifest.permission.CAMERA)
                != PackageManager.PERMISSION_GRANTED) {
            need.add(Manifest.permission.CAMERA);
        }
        /* 안드로이드 13+ — 화면이 꺼져도 송출 중임을 알리는 상시 알림을 띄우려면 필요하다 */
        if (Build.VERSION.SDK_INT >= 33
                && ContextCompat.checkSelfPermission(this, Manifest.permission.POST_NOTIFICATIONS)
                != PackageManager.PERMISSION_GRANTED) {
            need.add(Manifest.permission.POST_NOTIFICATIONS);
        }
        if (need.isEmpty()) return;
        ActivityCompat.requestPermissions(this, need.toArray(new String[0]), REQ_CAMERA);
    }

    @Override
    protected void onResume() {
        super.onResume();
        hideSystemBars();
    }

    /**
     * 화면이 다시 앞으로 나오면 페이지(WebView)가 송출을 맡는다.
     * 화면이 꺼지거나 앱이 뒤로 가면(onStop) 네이티브 서비스가 맡는다 — 화면이 꺼져도 송출이 끊기지 않는다.
     */
    @Override
    protected void onStart() {
        super.onStart();
        started = true;
        RelayService.setVisible(this, true);
    }

    @Override
    protected void onStop() {
        started = false;
        RelayService.setVisible(this, false);
        super.onStop();
    }

    private void registerScreenReceiver() {
        try {
            final IntentFilter f = new IntentFilter();
            f.addAction(Intent.ACTION_SCREEN_OFF);
            f.addAction(Intent.ACTION_SCREEN_ON);
            ContextCompat.registerReceiver(this, screenReceiver, f, ContextCompat.RECEIVER_NOT_EXPORTED);
        } catch (Throwable t) {
            Log.w(TAG, "screen receiver", t);
        }
    }

    private void unregisterScreenReceiver() {
        try {
            unregisterReceiver(screenReceiver);
        } catch (Throwable ignored) {
        }
    }

    @Override
    public void onWindowFocusChanged(boolean hasFocus) {
        super.onWindowFocusChanged(hasFocus);
        if (hasFocus) hideSystemBars();
    }

    /** 뒤로가기는 페이지 안에서만 — 두 번 누르면 앱을 닫는다 */
    @Override
    public void onBackPressed() {
        if (web != null && web.canGoBack()) {
            web.goBack();
            return;
        }
        final long now = System.currentTimeMillis();
        if (now - lastBackAt < 2000) {
            super.onBackPressed();
            return;
        }
        lastBackAt = now;
        toast("한 번 더 누르면 앱을 닫습니다");
    }

    @Override
    protected void onDestroy() {
        unregisterScreenReceiver();
        if (!isChangingConfigurations() && RelayService.isRunning()) RelayService.stop(this);
        RelayService.bindCamera(null);
        if (cam != null) cam.stop();
        if (web != null) {
            web.removeAllViews();
            web.destroy();
            web = null;
        }
        super.onDestroy();
    }

    private void toast(String msg) {
        Toast.makeText(this, msg, Toast.LENGTH_SHORT).show();
    }
}
