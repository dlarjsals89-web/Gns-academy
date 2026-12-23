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
import android.webkit.WebChromeClient;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.CheckBox;
import android.widget.TextView;
import android.widget.Toast;

import androidx.activity.OnBackPressedCallback;
import androidx.annotation.NonNull;
import androidx.appcompat.app.AlertDialog;
import androidx.appcompat.app.AppCompatActivity;
import androidx.core.content.ContextCompat;
import androidx.core.graphics.Insets;
import androidx.core.view.ViewCompat;
import androidx.core.view.WindowInsetsCompat;

import org.json.JSONObject;

/**
 * GNS 진도표 — 로그인한 학생의 화면 (v1.2.1 · 원장 이름 로그인).
 *
 *   상단 : 앱 이름 · [⚙ 내 정보] (이름/학년 · 알림 설정 · 알림 테스트 · 개인정보처리방침 · 로그아웃)
 *   하단 탭 4개
 *     1) 진도표    world.html      (gns-nav 숨김 · 내 학생 1명 + 내 기록만 주입)
 *     2) 성적표    my-report.html  (읽기 전용 · 내 데이터만)
 *     3) 3D 진도표 math-3d.html    (하늘섬 · 내 진도만 · 원장용 도구는 감춤)
 *     4) 상점      coin-shop.html  (간식·선물 교환 + 내 캐릭터 옷장)
 *                  └ 캐릭터 구매·강화 → shop-proto.html (108 위인 구매·레벨업·★승급, 같은 탭 안에서)
 *
 *  보안
 *     · 앱 안에서는 world.html · my-report.html · math-3d.html · coin-shop.html ·
 *       shop-proto.html · privacy.html 만 연다.
 *       같은 사이트의 관리자 화면(report.html · roster.html · exam-zone.html · office.html …)은 차단.
 *     · 외부 링크는 기기 브라우저로 넘긴다.
 *     · 서버 데이터는 로그인 토큰으로 내 데이터만 받는다 (CloudClient.pull).
 */
public class MainActivity extends AppCompatActivity {

    static final String BASE = "https://dlarjsals89-web.github.io/Gns-academy/";
    static final String URL_PROGRESS = BASE + "world.html";
    static final String URL_REPORT = BASE + "my-report.html";
    static final String URL_3D = BASE + "math-3d.html";
    static final String URL_SHOP = BASE + "coin-shop.html";
    static final String URL_PRIVACY = BASE + "privacy.html";
    static final String SITE_HOST = "dlarjsals89-web.github.io";
    static final String PATH_PREFIX = "/gns-academy/";

    static final int TAB_PROGRESS = 0;
    static final int TAB_REPORT = 1;
    static final int TAB_3D = 2;
    static final int TAB_SHOP = 3;

    private static final int REQ_NOTIF = 4101;

    private WebView web;
    private View errorBox;
    private TextView errorText;
    private TextView titleText;
    private View tabProgress, tabReport, tab3d, tabShop;
    private TextView tabProgressLabel, tabReportLabel, tab3dLabel, tabShopLabel;

    private boolean pageReady = false;
    private String currentUrl = "";
    private int currentTab = TAB_PROGRESS;   // v1.4.0 — 진도표·성적표·하늘섬 세 탭(상점 없음, 원장님 2026-12-22)
    private boolean privacyOpen = false;
    private String prelude = "";

    private final android.os.Handler ticker = new android.os.Handler(android.os.Looper.getMainLooper());
    private final Runnable tick = new Runnable() {
        @Override
        public void run() {
            // 앱을 켜 둔 동안에는 1분마다 확인 — 학원에서 채점이 끝나면 바로 알림이 온다
            refreshNow(false);
            ticker.postDelayed(this, 60_000L);
        }
    };

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        if (!Prefs.hasSession(this)) {
            goLogin(null, true);
            return;
        }

        setContentView(R.layout.activity_main);

        web = findViewById(R.id.web);
        errorBox = findViewById(R.id.errorBox);
        errorText = findViewById(R.id.errorText);
        titleText = findViewById(R.id.titleText);
        tabProgress = findViewById(R.id.tabProgress);
        tabReport = findViewById(R.id.tabReport);
        tab3d = findViewById(R.id.tab3d);
        tabShop = findViewById(R.id.tabShop);
        tabProgressLabel = findViewById(R.id.tabProgressLabel);
        tabReportLabel = findViewById(R.id.tabReportLabel);
        tab3dLabel = findViewById(R.id.tab3dLabel);
        tabShopLabel = findViewById(R.id.tabShopLabel);

        applySystemBarInsets();

        setUpWeb();

        findViewById(R.id.infoBtn).setOnClickListener(v -> showInfoDialog());
        findViewById(R.id.retryBtn).setOnClickListener(v -> {
            errorBox.setVisibility(View.GONE);
            web.loadUrl(urlFor(currentTab));
        });
        tabProgress.setOnClickListener(v -> selectTab(TAB_PROGRESS));
        tabReport.setOnClickListener(v -> selectTab(TAB_REPORT));
        tab3d.setOnClickListener(v -> selectTab(TAB_3D));
        tabShop.setOnClickListener(v -> selectTab(TAB_SHOP));

        getOnBackPressedDispatcher().addCallback(this, new OnBackPressedCallback(true) {
            @Override
            public void handleOnBackPressed() {
                if (privacyOpen) {
                    if (web.canGoBack()) web.goBack();
                    else { privacyOpen = false; selectTab(currentTab); }
                    return;
                }
                /* 상점 안에서 캐릭터 상점(shop-proto)까지 들어갔으면 그 화면부터 되돌아온다 */
                if ((currentTab == TAB_SHOP || currentTab == TAB_3D) && web.canGoBack()) {
                    web.goBack();
                    return;
                }
                if (currentTab != TAB_PROGRESS) {
                    selectTab(TAB_PROGRESS);
                    return;
                }
                /* 진도표에 열린 창(퀴즈·단원 상세)이 있으면 그것부터 닫고, 없을 때만 앱을 끝낸다 */
                web.evaluateJavascript("(function(){try{return !!(window.__gnsBack&&window.__gnsBack());}catch(e){return false;}})()",
                        v -> { if (!"true".equals(v)) finish(); });
            }
        });

        Notifier.ensureChannel(this);
        askNotificationPermission();
        selectTab(TAB_PROGRESS);
    }

    /* ---------------------------------------------------------------- 시스템 바 인셋 */

    /**
     * Android 15/16(targetSdk 36)은 화면을 시스템 바 뒤까지 꽉 채우는 Edge-to-Edge 가 기본이라
     * 그냥 두면 상단 상태바·하단 내비게이션 바(갤럭시 뒤로/홈/최근 앱 버튼 포함)·노치가
     * 앱의 상단 바·하단 탭 바와 겹친다.
     *
     *   · 상단 바(topBar) : 원래 패딩 + 위쪽(top) 인셋
     *   · 하단 탭 바(tabbar) : 원래 패딩 + 아래쪽(bottom) 인셋
     *   · 좌우(left·right) 인셋은 가로 회전·측면 내비게이션 바까지 대비해 둘 다에 더한다.
     *
     * 인셋은 기기(제스처 내비게이션·3버튼 내비게이션·노치 유무)마다 다르므로
     * 값을 박지 않고 폰이 알려 주는 인셋을 매번 '원래 패딩 + 인셋' 으로 다시 계산한다.
     */
    private void applySystemBarInsets() {
        final View topBar = findViewById(R.id.topBar);
        final int topLeft = topBar.getPaddingLeft();
        final int topTop = topBar.getPaddingTop();
        final int topRight = topBar.getPaddingRight();
        final int topBottom = topBar.getPaddingBottom();
        ViewCompat.setOnApplyWindowInsetsListener(topBar, (v, windowInsets) -> {
            Insets bars = windowInsets.getInsets(
                    WindowInsetsCompat.Type.systemBars() | WindowInsetsCompat.Type.displayCutout());
            v.setPadding(topLeft + bars.left, topTop + bars.top,
                    topRight + bars.right, topBottom);
            return windowInsets;
        });

        final View bottomTabs = findViewById(R.id.tabbar);
        final int tabLeft = bottomTabs.getPaddingLeft();
        final int tabTop = bottomTabs.getPaddingTop();
        final int tabRight = bottomTabs.getPaddingRight();
        final int tabBottom = bottomTabs.getPaddingBottom();
        ViewCompat.setOnApplyWindowInsetsListener(bottomTabs, (v, windowInsets) -> {
            Insets bars = windowInsets.getInsets(
                    WindowInsetsCompat.Type.systemBars() | WindowInsetsCompat.Type.displayCutout());
            v.setPadding(tabLeft + bars.left, tabTop,
                    tabRight + bars.right, tabBottom + bars.bottom);
            return windowInsets;
        });
    }

    /* ---------------------------------------------------------------- 탭 */

    static String urlFor(int tab) {
        switch (tab) {
            case TAB_REPORT: return URL_REPORT;
            case TAB_3D: return URL_3D;
            case TAB_PROGRESS: return URL_PROGRESS;
            default: return URL_REPORT;
        }
    }

    /** 이 주소가 그 탭의 화면인가 (상점 탭은 코인 상점·캐릭터 상점 둘 다) */
    static boolean belongsTo(int tab, String url) {
        if (url == null) return false;
        String u = url.toLowerCase(java.util.Locale.US);
        switch (tab) {
            case TAB_REPORT: return u.contains("my-report.html");
            case TAB_3D: return u.contains("math-3d.html");
            case TAB_SHOP: return u.contains("coin-shop.html") || u.contains("shop-proto.html");
            default: return u.contains("world.html");
        }
    }

    private void selectTab(int tab) {
        currentTab = tab;
        privacyOpen = false;
        errorBox.setVisibility(View.GONE);
        paintTabs();
        String target = urlFor(tab);
        if (tab == TAB_REPORT) {
            // 성적표는 열 때마다 새로 그려 최신 기록을 보여 준다
            web.loadUrl(target);
        } else if (!belongsTo(tab, currentUrl)) {
            web.loadUrl(target);
        }
    }

    /** 페이지 안에서 부른 탭 이동 (inject.js 의 GnsApp.openTab) */
    void selectTabByName(String name) {
        String n = name == null ? "" : name.trim().toLowerCase(java.util.Locale.US);
        switch (n) {
            case "3d": case "math-3d": selectTab(TAB_3D); break;
            case "progress": case "world": selectTab(TAB_PROGRESS); break;
            case "report": case "my-report": selectTab(TAB_REPORT); break;
            default: selectTab(TAB_REPORT); break;   /* 상점·모르는 이름 → 성적표 */
        }
    }

    private void openPrivacy() {
        privacyOpen = true;
        web.loadUrl(URL_PRIVACY);
    }

    private void paintTabs() {
        int on = ContextCompat.getColor(this, R.color.gns_teal_light);
        int off = ContextCompat.getColor(this, R.color.gns_tab_dim);
        tabProgressLabel.setTextColor(currentTab == TAB_PROGRESS ? on : off);
        tabReportLabel.setTextColor(currentTab == TAB_REPORT ? on : off);
        tab3dLabel.setTextColor(currentTab == TAB_3D ? on : off);
        tabShopLabel.setTextColor(currentTab == TAB_SHOP ? on : off);
        titleText.setText(currentTab == TAB_3D ? "하늘섬" : currentTab == TAB_PROGRESS ? "진도표" : "성적표");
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
        s.setUserAgentString(s.getUserAgentString() + " GNSStudent/1.4.2");

        CookieManager.getInstance().setAcceptCookie(true);
        CookieManager.getInstance().setAcceptThirdPartyCookies(web, false);

        web.setBackgroundColor(ContextCompat.getColor(this, R.color.gns_navy));
        web.setOverScrollMode(View.OVER_SCROLL_NEVER);
        web.addJavascriptInterface(new Bridge(), "GnsNative");

        web.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                return handleUrl(request.getUrl());
            }

            @Override
            @SuppressWarnings("deprecation")
            public boolean shouldOverrideUrlLoading(WebView view, String url) {
                return handleUrl(Uri.parse(url));
            }

            @Override
            public void onPageStarted(WebView view, String url, android.graphics.Bitmap favicon) {
                currentUrl = url == null ? "" : url;
                privacyOpen = currentUrl.contains("privacy.html");
                errorBox.setVisibility(View.GONE);
            }

            @Override
            public void onPageFinished(WebView view, String url) {
                currentUrl = url == null ? "" : url;
                privacyOpen = currentUrl.contains("privacy.html");
                pageReady = true;
                errorBox.setVisibility(View.GONE);
                if (privacyOpen) return;
                /* 탭 첫 화면에서는 이전 탭의 기록을 지운다 — 뒤로가기가 다른 탭으로 튀지 않게.
                   (상점 안에서 캐릭터 상점으로 들어간 기록은 남겨 두어 '뒤로'로 코인 상점에 돌아온다) */
                if (isTabRoot(currentUrl)) view.clearHistory();
                injectPrelude();
                // 페이지가 자기 데이터를 다 읽은 뒤 한 번 더 맞춰 준다
                view.postDelayed(MainActivity.this::injectPrelude, 2500);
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
            public boolean onConsoleMessage(ConsoleMessage cm) {
                return true;   // 페이지 로그는 조용히 넘긴다
            }
        });
    }

    private static boolean isTabRoot(String url) {
        return belongsTo(TAB_PROGRESS, url) || belongsTo(TAB_REPORT, url)
                || belongsTo(TAB_3D, url) || isShopRoot(url);
    }

    private static boolean isShopRoot(String url) {
        return url != null && url.toLowerCase(java.util.Locale.US).contains("coin-shop.html");
    }

    /** 앱 안에서 열어도 되는 주소인지 — 학생 화면만 허용 */
    private boolean handleUrl(Uri uri) {
        if (uri == null) return true;
        String scheme = uri.getScheme() == null ? "" : uri.getScheme().toLowerCase();
        if (scheme.equals("about") || scheme.equals("javascript") || scheme.equals("data")) return false;
        String host = uri.getHost() == null ? "" : uri.getHost();
        if (SITE_HOST.equalsIgnoreCase(host)) {
            if (isAllowedPath(uri.getPath())) return false;
            Toast.makeText(this, "앱에서는 이 화면을 열 수 없어요", Toast.LENGTH_SHORT).show();
            return true;
        }
        openOutside(uri);
        return true;
    }

    static boolean isAllowedPath(String path) {
        if (path == null) return false;
        String p = path.toLowerCase(java.util.Locale.US);
        return p.equals(PATH_PREFIX + "world.html")
                || p.equals(PATH_PREFIX + "my-report.html")
                || p.equals(PATH_PREFIX + "math-3d.html")
                || p.equals(PATH_PREFIX + "privacy.html");
    }

    private void openOutside(Uri uri) {
        try {
            startActivity(new Intent(Intent.ACTION_VIEW, uri));
        } catch (ActivityNotFoundException e) {
            Toast.makeText(this, "이 링크를 열 수 있는 앱이 없습니다", Toast.LENGTH_SHORT).show();
        }
    }

    /* ---------------------------------------------------------------- 페이지에 심는 다리 */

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

    private void injectPrelude() {
        if (!pageReady || isFinishing() || isDestroyed()) return;
        if (currentUrl == null || currentUrl.isEmpty()) return;
        if (currentUrl.contains("privacy.html")) return;
        if (web.getVisibility() != View.VISIBLE) return;
        web.evaluateJavascript(loadPrelude(), value -> {
            if (value == null) return;
            boolean reload = value.contains("reload");
            boolean changed = value.contains("changed");
            if (reload || (changed && currentUrl != null && currentUrl.contains("my-report.html"))) {
                web.postDelayed(() -> {
                    if (!isFinishing() && !isDestroyed()) web.reload();
                }, 350);
            }
        });
    }

    private class Bridge {

        @JavascriptInterface
        public String getConfig() {
            JSONObject o = new JSONObject();
            try {
                o.put("sid", Prefs.studentId(MainActivity.this));
                o.put("name", Prefs.studentName(MainActivity.this));
                o.put("grade", Prefs.studentGrade(MainActivity.this));
                o.put("notify", Prefs.notifyOn(MainActivity.this));
                o.put("app", true);
                o.put("version", "1.4.2");
            } catch (Exception ignored) {
            }
            return o.toString();
        }

        /** 📷 성적표 '내 시험지 사진' — 서버가 이 토큰으로 본인 확인 후 본인 사진만 내준다 (우리 사이트 화면에서만 부른다) */
        @JavascriptInterface
        public String getToken() {
            return Prefs.token(MainActivity.this);
        }

        /** gns_student_pull 응답 그대로 — 내 학생 1명 + 내 시험 기록만 */
        @JavascriptInterface
        public String getCloud() {
            return Prefs.cloud(MainActivity.this);
        }

        @JavascriptInterface
        public void notifyPass(String title, String body) {
            Notifier.pass(MainActivity.this, title, body);
        }

        @JavascriptInterface
        public void openSettings() {
            runOnUiThread(MainActivity.this::showInfoDialog);
        }

        @JavascriptInterface
        public void requestSync() {
            refreshNow(true);
        }

        /** 페이지 → 앱 탭 이동 (진도표·성적표·3D·상점) */
        @JavascriptInterface
        public void openTab(String name) {
            runOnUiThread(() -> selectTabByName(name));
        }

        @JavascriptInterface
        public void toast(String msg) {
            runOnUiThread(() -> Toast.makeText(MainActivity.this, msg, Toast.LENGTH_SHORT).show());
        }
    }

    /* ---------------------------------------------------------------- 내 정보 · 알림 설정 · 로그아웃 */

    private void showInfoDialog() {
        if (isFinishing() || isDestroyed()) return;
        View v = getLayoutInflater().inflate(R.layout.dialog_info, null);
        TextView who = v.findViewById(R.id.infoWho);
        TextView sub = v.findViewById(R.id.infoSub);
        CheckBox notify = v.findViewById(R.id.infoNotify);
        TextView sync = v.findViewById(R.id.infoSync);

        String name = Prefs.studentName(this);
        String grade = UnitNames.grade(Prefs.studentGrade(this));
        who.setText(name + (grade.isEmpty() ? "" : " · " + grade));
        sub.setText("지엔에스영어수학학원 · GNS 진도표 v1.4.2 · 내 기기에만 로그인 정보가 저장돼요");

        notify.setChecked(Prefs.notifyOn(this));
        notify.setOnCheckedChangeListener((b, on) -> {
            Prefs.setNotifyOn(this, on);
            if (on) {
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU && !Notifier.allowed(this)) {
                    requestPermissions(new String[]{Manifest.permission.POST_NOTIFICATIONS}, REQ_NOTIF);
                }
                PassWorker.schedule(this);
                refreshNow(false);
            }
        });

        long last = Prefs.lastCheckAt(this);
        String res = Prefs.lastResult(this);
        sync.setText("마지막 확인: " + PassChecker.timeLabel(last) + (res.isEmpty() ? "" : "\n" + res));

        v.findViewById(R.id.infoTest).setOnClickListener(view -> testNotification());
        v.findViewById(R.id.infoPrivacy).setOnClickListener(view -> openPrivacy());

        new AlertDialog.Builder(this)
                .setView(v)
                .setPositiveButton("닫기", null)
                .setNeutralButton("로그아웃", (d, w) -> confirmLogout())
                .show();
    }

    private void testNotification() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU && !Notifier.allowed(this)) {
            requestPermissions(new String[]{Manifest.permission.POST_NOTIFICATIONS}, REQ_NOTIF);
            return;
        }
        Notifier.pass(this, "🎉 통과닷! (테스트)",
                "「일차방정식」 계산력 합격! · 92점\n이렇게 알림이 옵니다.");
        Toast.makeText(this, "알림을 보냈습니다 — 화면 위에서 확인해 보세요", Toast.LENGTH_SHORT).show();
    }

    private void confirmLogout() {
        new AlertDialog.Builder(this)
                .setTitle("로그아웃")
                .setMessage("이 폰에 저장된 내 진도·성적 정보가 지워집니다.\n다시 들어오려면 이름과 4자리 비밀번호가 필요해요.")
                .setPositiveButton("로그아웃", (d, w) -> doLogout())
                .setNegativeButton("취소", null)
                .show();
    }

    private void doLogout() {
        String token = Prefs.token(this);
        String url = Prefs.url(this);
        String key = Prefs.key(this);
        Prefs.clearSession(this);
        PassWorker.cancel(this);
        if (!token.isEmpty()) {
            new Thread(() -> CloudClient.logout(url, key, token), "gns-logout").start();
        }
        goLogin(null, false);
    }

    private void goLogin(String msg, boolean clearSession) {
        if (clearSession) Prefs.clearSession(this);
        PassWorker.cancel(this);
        Intent i = new Intent(this, LoginActivity.class);
        if (msg != null && !msg.isEmpty()) i.putExtra(LoginActivity.EXTRA_MSG, msg);
        i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TASK);
        startActivity(i);
        finish();
    }

    /* ---------------------------------------------------------------- 확인 · 갱신 */

    private void refreshNow(boolean user) {
        if (!Prefs.hasSession(this)) return;
        new Thread(() -> {
            PassChecker.Result r = PassChecker.check(getApplicationContext());
            runOnUiThread(() -> onCheckResult(r, user));
        }, "gns-check").start();
    }

    private void onCheckResult(PassChecker.Result r, boolean user) {
        if (isFinishing() || isDestroyed()) return;
        if (PassChecker.STATUS_AUTH.equals(r.status) || PassChecker.STATUS_NOSESSION.equals(r.status)) {
            goLogin(r.message, true);
            return;
        }
        if (user && !PassChecker.STATUS_BUSY.equals(r.status)) {
            Toast.makeText(this, r.message, Toast.LENGTH_SHORT).show();
        }
        if (r.changed) injectPrelude();
    }

    /* ---------------------------------------------------------------- 알림 권한 */

    private void askNotificationPermission() {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.TIRAMISU) return;
        if (Notifier.allowed(this)) return;
        if (Prefs.askedNotif(this)) return;
        Prefs.setAskedNotif(this, true);
        requestPermissions(new String[]{Manifest.permission.POST_NOTIFICATIONS}, REQ_NOTIF);
    }

    @Override
    public void onRequestPermissionsResult(int requestCode, @NonNull String[] permissions, @NonNull int[] grantResults) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults);
        if (requestCode == REQ_NOTIF && grantResults.length > 0
                && grantResults[0] == PackageManager.PERMISSION_GRANTED) {
            Toast.makeText(this, "알림이 켜졌어요. 시험에 통과하면 바로 알려 드릴게요!", Toast.LENGTH_SHORT).show();
        }
    }

    /* ---------------------------------------------------------------- 생명주기 */

    @Override
    protected void onResume() {
        super.onResume();
        if (!Prefs.hasSession(this)) {
            goLogin(null, true);
            return;
        }
        refreshNow(false);
        ticker.removeCallbacks(tick);
        ticker.postDelayed(tick, 60_000L);
    }

    @Override
    protected void onPause() {
        ticker.removeCallbacks(tick);
        super.onPause();
    }

    @Override
    protected void onDestroy() {
        ticker.removeCallbacks(tick);
        if (web != null) {
            web.destroy();
        }
        super.onDestroy();
    }
}
