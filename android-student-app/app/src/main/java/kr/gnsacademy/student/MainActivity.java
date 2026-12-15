package kr.gnsacademy.student;

import android.Manifest;
import android.annotation.SuppressLint;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.view.View;
import android.webkit.ConsoleMessage;
import android.webkit.CookieManager;
import android.webkit.JavascriptInterface;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.ImageView;
import android.widget.TextView;
import android.widget.Toast;

import androidx.activity.OnBackPressedCallback;
import androidx.activity.result.ActivityResultLauncher;
import androidx.activity.result.contract.ActivityResultContracts;
import androidx.annotation.NonNull;
import androidx.appcompat.app.AppCompatActivity;
import androidx.core.content.ContextCompat;
import androidx.core.splashscreen.SplashScreen;

import org.json.JSONObject;

/**
 * GNS 진도표 — 학생용 앱의 첫 화면.
 *
 * world.html 을 꽉 찬 WebView 로 띄우고, 페이지와는 작은 다리(JS bridge)로 이야기한다.
 *  · 페이지 → 앱 : window.GnsApp.notifyPass(제목, 내용) · openSettings() · syncNow()
 *  · 앱 → 페이지 : 연결 정보(주소·키)와 '내 학생'을 페이지 저장소에 넣어 준다.
 */
public class MainActivity extends AppCompatActivity {

    /** 진도표(3D 여정 지도) — 학원 GitHub Pages */
    static final String HOME = "https://dlarjsals89-web.github.io/Gns-academy/world.html";
    static final String SITE_HOST = "dlarjsals89-web.github.io";

    private static final int REQ_NOTIF = 4101;

    private WebView web;
    private View errorBox;
    private TextView errorText;
    private ImageView chip;

    private ValueCallback<Uri[]> fileCallback;
    private ActivityResultLauncher<Intent> fileLauncher;
    private boolean pageReady = false;
    private String prelude = "";
    private final android.os.Handler ticker = new android.os.Handler(android.os.Looper.getMainLooper());
    private final Runnable tick = new Runnable() {
        @Override
        public void run() {
            // 앱을 켜 둔 동안에는 1분마다 확인 — 학원에서 채점이 끝나면 바로 알림이 온다
            if (Prefs.configured(MainActivity.this) && !Prefs.studentId(MainActivity.this).isEmpty()) {
                new Thread(() -> PassChecker.check(getApplicationContext()), "gns-tick").start();
            }
            ticker.postDelayed(this, 60_000L);
        }
    };

    /* ---------------------------------------------------------------- 페이지에 심는 다리 */

    /** assets/inject.js — 페이지와 이야기하는 스크립트 (앱이 마지막에 받은 진도를 페이지에 더해 준다) */
    private String loadPrelude() {
        if (!prelude.isEmpty()) return prelude;
        try (java.io.InputStream in = getAssets().open("inject.js")) {
            java.io.ByteArrayOutputStream bos = new java.io.ByteArrayOutputStream();
            byte[] buf = new byte[8192];
            int n;
            while ((n = in.read(buf)) > 0) bos.write(buf, 0, n);
            prelude = bos.toString("UTF-8");
        } catch (Exception e) {
            prelude = "(function(){return 'err';})()";
        }
        return prelude;
    }

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        SplashScreen.installSplashScreen(this);
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);

        web = findViewById(R.id.web);
        errorBox = findViewById(R.id.errorBox);
        errorText = findViewById(R.id.errorText);
        chip = findViewById(R.id.chip);

        fileLauncher = registerForActivityResult(
                new ActivityResultContracts.StartActivityForResult(),
                result -> {
                    if (fileCallback == null) return;
                    Uri[] uris = null;
                    if (result.getResultCode() == RESULT_OK && result.getData() != null) {
                        if (result.getData().getClipData() != null) {
                            int n = result.getData().getClipData().getItemCount();
                            uris = new Uri[n];
                            for (int i = 0; i < n; i++) {
                                uris[i] = result.getData().getClipData().getItemAt(i).getUri();
                            }
                        } else if (result.getData().getData() != null) {
                            uris = new Uri[]{result.getData().getData()};
                        }
                    }
                    fileCallback.onReceiveValue(uris);
                    fileCallback = null;
                });

        setUpWeb();

        chip.setOnClickListener(v -> startActivity(new Intent(this, SetupActivity.class)));
        findViewById(R.id.retryBtn).setOnClickListener(v -> {
            errorBox.setVisibility(View.GONE);
            web.loadUrl(HOME);
        });

        getOnBackPressedDispatcher().addCallback(this, new OnBackPressedCallback(true) {
            @Override
            public void handleOnBackPressed() {
                if (web.canGoBack()) {
                    web.goBack();
                } else {
                    finish();
                }
            }
        });

        Notifier.ensureChannel(this);
        askNotificationPermission();

        // 아직 연결 전이면 설정 화면을 먼저 보여 준다
        if (!Prefs.configured(this)) {
            startActivity(new Intent(this, SetupActivity.class));
        }
    }

    /* ---------------------------------------------------------------- WebView 준비 */

    @SuppressLint("SetJavaScriptEnabled")
    private void setUpWeb() {
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setDatabaseEnabled(true);
        s.setUseWideViewPort(true);
        s.setLoadWithOverviewMode(true);
        s.setBuiltInZoomControls(false);
        s.setDisplayZoomControls(false);
        s.setSupportZoom(false);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setCacheMode(WebSettings.LOAD_DEFAULT);
        s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        s.setJavaScriptCanOpenWindowsAutomatically(false);
        s.setUserAgentString(s.getUserAgentString() + " GNSStudent/1.0.0");

        CookieManager.getInstance().setAcceptCookie(true);
        CookieManager.getInstance().setAcceptThirdPartyCookies(web, true);

        web.setBackgroundColor(ContextCompat.getColor(this, R.color.gns_navy));
        web.setOverScrollMode(View.OVER_SCROLL_NEVER);
        web.addJavascriptInterface(new Bridge(), "GnsNative");

        web.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                Uri uri = request.getUrl();
                if (uri == null) return false;
                String host = uri.getHost() == null ? "" : uri.getHost();
                if (SITE_HOST.equalsIgnoreCase(host)) return false;   // 학원 페이지는 앱 안에서
                openOutside(uri);
                return true;
            }

            @Override
            public void onPageFinished(WebView view, String url) {
                pageReady = true;
                errorBox.setVisibility(View.GONE);
                injectPrelude();
                // 페이지가 클라우드에서 명단을 받아 온 뒤에 '내 학생'을 한 번 더 맞춘다
                view.postDelayed(MainActivity.this::injectPrelude, 4500);
            }

            @Override
            public void onReceivedError(WebView view, WebResourceRequest request, WebResourceError error) {
                if (request.isForMainFrame()) {
                    errorBox.setVisibility(View.VISIBLE);
                    errorText.setText("인터넷 상태를 확인한 뒤 다시 눌러 주세요.\n(" + error.getDescription() + ")");
                }
            }
        });

        web.setWebChromeClient(new WebChromeClient() {
            @Override
            public boolean onShowFileChooser(WebView webView, ValueCallback<Uri[]> callback,
                                             FileChooserParams params) {
                if (fileCallback != null) fileCallback.onReceiveValue(null);
                fileCallback = callback;
                try {
                    fileLauncher.launch(params.createIntent());
                } catch (ActivityNotFoundException e) {
                    fileCallback = null;
                    return false;
                }
                return true;
            }

            @Override
            public boolean onConsoleMessage(ConsoleMessage cm) {
                return true;   // 페이지 로그는 조용히 넘긴다
            }
        });

        web.loadUrl(HOME);
    }

    private void injectPrelude() {
        if (!pageReady || isFinishing() || isDestroyed()) return;
        web.evaluateJavascript(loadPrelude(), value -> {
            if (value != null && value.contains("reload")) {
                web.postDelayed(() -> {
                    if (!isFinishing() && !isDestroyed()) web.reload();
                }, 350);
            }
        });
    }

    private void openOutside(Uri uri) {
        try {
            startActivity(new Intent(Intent.ACTION_VIEW, uri));
        } catch (ActivityNotFoundException e) {
            Toast.makeText(this, "이 링크를 열 수 있는 앱이 없습니다", Toast.LENGTH_SHORT).show();
        }
    }

    /* ---------------------------------------------------------------- 페이지와의 다리 */

    private class Bridge {

        @JavascriptInterface
        public String getConfig() {
            JSONObject o = new JSONObject();
            try {
                o.put("url", Prefs.url(MainActivity.this));
                o.put("sid", Prefs.studentId(MainActivity.this));
                o.put("name", Prefs.studentName(MainActivity.this));
                o.put("notify", Prefs.notifyOn(MainActivity.this));
            } catch (Exception ignored) {
            }
            return o.toString();
        }

        /** 앱이 마지막으로 받아 둔 학원 기록 — 페이지가 이것을 자기 저장소에 더해 진도표를 그린다 */
        @JavascriptInterface
        public String getCloud() {
            return Prefs.cachedRow(MainActivity.this);
        }

        /** 페이지에 이미 넣어 둔 연결 정보·학생을 앱이 비어 있을 때만 받아 온다 */
        @JavascriptInterface
        public void report(String url, String key, String sid, String name) {
            if (key != null && !key.trim().isEmpty() && Prefs.key(MainActivity.this).isEmpty()) {
                if (url != null && !url.trim().isEmpty()) Prefs.setUrl(MainActivity.this, CloudClient.norm(url));
                Prefs.setKey(MainActivity.this, key);
            }
            if (sid != null && !sid.trim().isEmpty() && Prefs.studentId(MainActivity.this).isEmpty()) {
                Prefs.setStudent(MainActivity.this, sid, name);
                PassWorker.schedule(MainActivity.this);
            }
        }

        @JavascriptInterface
        public void notifyPass(String title, String body) {
            Notifier.pass(MainActivity.this, title, body);
        }

        @JavascriptInterface
        public void openSettings() {
            runOnUiThread(() -> startActivity(new Intent(MainActivity.this, SetupActivity.class)));
        }

        @JavascriptInterface
        public void requestSync() {
            PassWorker.runNow(MainActivity.this);
        }

        @JavascriptInterface
        public void toast(String msg) {
            runOnUiThread(() -> Toast.makeText(MainActivity.this, msg, Toast.LENGTH_SHORT).show());
        }
    }

    /* ---------------------------------------------------------------- 알림 권한 */

    private void askNotificationPermission() {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.TIRAMISU) return;
        if (ContextCompat.checkSelfPermission(this, Manifest.permission.POST_NOTIFICATIONS)
                == PackageManager.PERMISSION_GRANTED) return;
        if (!Prefs.configured(this)) return;       // 첫 실행은 설정 화면에서 물어본다
        if (Prefs.lastCheckAt(this) > 0) return;   // 이미 한 번 물어봤으면 조용히
        requestPermissions(new String[]{Manifest.permission.POST_NOTIFICATIONS}, REQ_NOTIF);
    }

    /* ---------------------------------------------------------------- 생명주기 */

    @Override
    protected void onResume() {
        super.onResume();
        if (Prefs.configured(this) && !Prefs.studentId(this).isEmpty()) {
            PassWorker.runNow(this);
        }
        syncCloudAsync();
        ticker.removeCallbacks(tick);
        ticker.postDelayed(tick, 60_000L);
    }

    /** 학원 기록을 읽어 두었다가 페이지에 넘긴다 (읽기 전용 — 학생 폰은 학원 기록을 고치지 않는다) */
    private void syncCloudAsync() {
        if (!Prefs.configured(this) || getApplicationContext() == null) return;
        new Thread(() -> {
            boolean got = false;
            try {
                JSONObject row = CloudClient.fetchState(Prefs.url(getApplicationContext()), Prefs.key(getApplicationContext()));
                if (row != null) {
                    Prefs.setCachedRow(getApplicationContext(), row.toString());
                    got = true;
                }
            } catch (Exception ignored) {
            }
            if (got && !isFinishing() && !isDestroyed()) {
                runOnUiThread(this::injectPrelude);
            }
        }, "gns-cloud").start();
    }

    @Override
    protected void onPause() {
        ticker.removeCallbacks(tick);
        super.onPause();
    }

    @Override
    protected void onDestroy() {
        if (web != null) {
            web.destroy();
        }
        super.onDestroy();
    }
}
