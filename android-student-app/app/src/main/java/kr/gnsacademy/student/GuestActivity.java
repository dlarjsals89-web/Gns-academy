package kr.gnsacademy.student;

import android.annotation.SuppressLint;
import android.content.Intent;
import android.graphics.Color;
import android.net.Uri;
import android.os.Bundle;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.TextView;

import androidx.activity.OnBackPressedCallback;
import androidx.appcompat.app.AppCompatActivity;
import androidx.core.content.ContextCompat;
import androidx.core.graphics.Insets;
import androidx.core.view.ViewCompat;
import androidx.core.view.WindowInsetsCompat;

/**
 * 체험판 — 로그인(PIN) 없이 누구나 진도표를 둘러보고 개념 퀴즈를 푼다.
 *  · 사이트의 world.html?guest=1 을 연다: 학생 기록은 읽지도 쓰지도 않고, 퀴즈 통과 기록은 이 폰에만 남는다.
 *  · 학생 세션·통과 알림(PassWorker)과는 완전히 따로 — 로그인 정보는 건드리지 않는다.
 *  · world.html 밖으로 나가는 링크는 열지 않는다 (상담 문의 같은 외부 링크만 브라우저로).
 */
public class GuestActivity extends AppCompatActivity {

    static final String URL_GUEST = MainActivity.BASE + "world.html?guest=1";
    private WebView web;

    @SuppressLint("SetJavaScriptEnabled")
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        final int navy = ContextCompat.getColor(this, R.color.gns_navy);
        final float dp = getResources().getDisplayMetrics().density;

        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setBackgroundColor(navy);

        LinearLayout bar = new LinearLayout(this);
        bar.setOrientation(LinearLayout.HORIZONTAL);
        bar.setGravity(Gravity.CENTER_VERTICAL);
        bar.setBackgroundColor(ContextCompat.getColor(this, R.color.gns_tab_bg));
        final int padH = (int) (14 * dp), padV = (int) (8 * dp);
        bar.setPadding(padH, padV, padH, padV);

        TextView title = new TextView(this);
        title.setText("🎮 GNS 진도표 체험판");
        title.setTextColor(Color.WHITE);
        title.setTextSize(16);
        title.setTypeface(title.getTypeface(), android.graphics.Typeface.BOLD);
        bar.addView(title, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));

        Button login = new Button(this);
        login.setText("학생 로그인");
        login.setAllCaps(false);
        login.setTextColor(Color.WHITE);
        login.setBackgroundTintList(ContextCompat.getColorStateList(this, R.color.gns_teal));
        login.setOnClickListener(v -> goLogin());
        bar.addView(login, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.WRAP_CONTENT, (int) (40 * dp)));

        root.addView(bar, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));

        web = new WebView(this);
        root.addView(web, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f));
        setContentView(root);

        /* Edge-to-Edge: 상단 바·웹 화면이 상태바/내비게이션 바와 겹치지 않게 */
        ViewCompat.setOnApplyWindowInsetsListener(root, (v, insets) -> {
            Insets b = insets.getInsets(WindowInsetsCompat.Type.systemBars() | WindowInsetsCompat.Type.displayCutout());
            bar.setPadding(padH + b.left, padV + b.top, padH + b.right, padV);
            web.setPadding(0, 0, 0, 0);
            ((LinearLayout.LayoutParams) web.getLayoutParams()).bottomMargin = b.bottom;
            web.requestLayout();
            return insets;
        });

        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setUseWideViewPort(true);
        s.setLoadWithOverviewMode(true);
        s.setSupportZoom(false);
        s.setBuiltInZoomControls(false);
        s.setDisplayZoomControls(false);
        s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        s.setJavaScriptCanOpenWindowsAutomatically(false);
        s.setUserAgentString(s.getUserAgentString() + " GNSStudent/1.3.1 GNSGuest");
        web.setBackgroundColor(navy);
        web.setOverScrollMode(View.OVER_SCROLL_NEVER);

        web.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                Uri u = request.getUrl();
                String url = u.toString();
                if (url.startsWith(MainActivity.BASE + "world.html")) {
                    /* 체험판 안에서는 항상 guest=1 로 — 다른 주소로 바뀌어도 학생 화면이 열리지 않게 */
                    if (!url.contains("guest=1")) { view.loadUrl(URL_GUEST); return true; }
                    return false;
                }
                if (url.startsWith(MainActivity.BASE + "math-3d.html")) {
                    /* 🏝️ 체험판 3D 하늘섬 — 퀴즈 통과 단원만 건물이 올라간다 (항상 guest=1 로) */
                    if (!url.contains("guest=1")) { view.loadUrl(MainActivity.BASE + "math-3d.html?guest=1"); return true; }
                    return false;
                }
                if (url.startsWith(MainActivity.BASE)) return true;   /* 다른 사이트 화면(시험장·성적표 등)은 막음 */
                try { startActivity(new Intent(Intent.ACTION_VIEW, u)); } catch (Exception ignored) { }
                return true;
            }
        });

        getOnBackPressedDispatcher().addCallback(this, new OnBackPressedCallback(true) {
            @Override
            public void handleOnBackPressed() {
                if (web.canGoBack()) web.goBack();
                else goLogin();
            }
        });

        if (savedInstanceState != null) web.restoreState(savedInstanceState);
        else web.loadUrl(URL_GUEST);
    }

    @Override
    protected void onSaveInstanceState(Bundle outState) {
        super.onSaveInstanceState(outState);
        if (web != null) web.saveState(outState);
    }

    private void goLogin() {
        Intent i = new Intent(this, LoginActivity.class);
        i.addFlags(Intent.FLAG_ACTIVITY_CLEAR_TOP | Intent.FLAG_ACTIVITY_SINGLE_TOP);
        startActivity(i);
        finish();
    }

    @Override
    protected void onDestroy() {
        if (web != null) { web.stopLoading(); web.destroy(); web = null; }
        super.onDestroy();
    }
}
