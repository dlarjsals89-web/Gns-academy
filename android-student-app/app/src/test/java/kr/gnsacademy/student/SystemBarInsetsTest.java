package kr.gnsacademy.student;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNotNull;

import android.content.Context;
import android.view.View;

import androidx.core.graphics.Insets;
import androidx.core.view.ViewCompat;
import androidx.core.view.WindowInsetsCompat;
import androidx.test.core.app.ApplicationProvider;

import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.Robolectric;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.annotation.Config;

/**
 * Android 15/16(targetSdk 36) Edge-to-Edge 화면에서 갤럭시 하단 내비게이션 바(뒤로·홈·최근 앱)와
 * 앱 화면이 겹치지 않도록 시스템 바·컷아웃 인셋이 패딩으로 더해지는지 확인한다.
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 35)
public class SystemBarInsetsTest {

    private static WindowInsetsCompat systemBars(int left, int top, int right, int bottom) {
        return new WindowInsetsCompat.Builder()
                .setInsets(WindowInsetsCompat.Type.systemBars(), Insets.of(left, top, right, bottom))
                .build();
    }

    @Test
    public void 메인화면_상단바는_위쪽_하단탭바는_아래쪽_시스템바_인셋만큼_떨어진다() {
        Context ctx = ApplicationProvider.getApplicationContext();
        Prefs.setEndpointOverride(ctx, "http://127.0.0.1:1", "test-key");   // 검사 중 실제 서버를 부르지 않게
        Prefs.setSession(ctx, "tok-test", "s1", "임건민", "m1", System.currentTimeMillis() + 3600_000L);

        MainActivity a = Robolectric.buildActivity(MainActivity.class).setup().get();

        View topBar = a.findViewById(R.id.topBar);
        View tabbar = a.findViewById(R.id.tabbar);
        assertNotNull(topBar);
        assertNotNull(tabbar);

        int topBaseTop = topBar.getPaddingTop();
        int topBaseLeft = topBar.getPaddingLeft();
        int topBaseRight = topBar.getPaddingRight();
        int tabBaseBottom = tabbar.getPaddingBottom();
        int tabBaseTop = tabbar.getPaddingTop();

        // 갤럭시 3버튼 내비게이션 바: 위 상태바 84px · 아래 내비게이션 바 48px
        View root = a.findViewById(android.R.id.content);
        ViewCompat.dispatchApplyWindowInsets(root, systemBars(0, 84, 0, 48));

        // 상단 바 : 기존 xml 패딩 + 위쪽 인셋 (아래쪽 인셋은 먹지 않는다)
        assertEquals(topBaseTop + 84, topBar.getPaddingTop());
        assertEquals(topBaseLeft, topBar.getPaddingLeft());
        assertEquals(topBaseRight, topBar.getPaddingRight());
        assertEquals(0, topBar.getPaddingBottom());

        // 하단 탭 바 : 기존 xml 패딩 + 아래쪽 인셋 (위쪽 상태바 인셋은 먹지 않는다)
        assertEquals(tabBaseBottom + 48, tabbar.getPaddingBottom());
        assertEquals(tabBaseTop, tabbar.getPaddingTop());
        assertEquals(0, tabbar.getPaddingLeft());
        assertEquals(0, tabbar.getPaddingRight());

        // 회전·측면 내비게이션 바 등으로 인셋이 바뀌면 '원래 패딩 + 새 인셋' 으로 다시 계산한다 (누적 X)
        ViewCompat.dispatchApplyWindowInsets(root, systemBars(30, 0, 12, 24));
        assertEquals(topBaseTop, topBar.getPaddingTop());
        assertEquals(topBaseLeft + 30, topBar.getPaddingLeft());
        assertEquals(topBaseRight + 12, topBar.getPaddingRight());
        assertEquals(tabBaseBottom + 24, tabbar.getPaddingBottom());
        assertEquals(30, tabbar.getPaddingLeft());
        assertEquals(12, tabbar.getPaddingRight());

        // 인셋을 더해도 바(상단 48dp · 하단 탭 58dp)가 찌그러지지 않고 그만큼 높아져야 한다
        ViewCompat.dispatchApplyWindowInsets(root, systemBars(0, 84, 0, 48));
        float d = ctx.getResources().getDisplayMetrics().density;
        root.measure(View.MeasureSpec.makeMeasureSpec(1080, View.MeasureSpec.EXACTLY),
                View.MeasureSpec.makeMeasureSpec(2400, View.MeasureSpec.EXACTLY));
        root.layout(0, 0, 1080, 2400);
        assertEquals(Math.round(48 * d) + 84, topBar.getHeight());
        assertEquals(Math.round(58 * d) + 48, tabbar.getHeight());
        // 하단 탭 바는 화면 맨 아래에 붙고, 그 안의 버튼 영역(58dp)은 내비게이션 바 위에 있다
        assertEquals(2400, tabbar.getBottom());
        assertEquals(Math.round(58 * d), tabbar.getBottom() - tabbar.getTop() - tabbar.getPaddingBottom());

        Prefs.clearSession(ctx);
        Prefs.clearEndpointOverride(ctx);
    }

    @Test
    public void 로그인화면_루트에는_시스템바와_컷아웃_인셋중_큰쪽이_더해진다() {
        Context ctx = ApplicationProvider.getApplicationContext();
        Prefs.clearSession(ctx);

        LoginActivity a = Robolectric.buildActivity(LoginActivity.class).setup().get();
        View root = a.findViewById(R.id.loginRoot);
        assertNotNull(root);

        int baseLeft = root.getPaddingLeft();
        int baseTop = root.getPaddingTop();
        int baseRight = root.getPaddingRight();
        int baseBottom = root.getPaddingBottom();

        WindowInsetsCompat insets = new WindowInsetsCompat.Builder()
                .setInsets(WindowInsetsCompat.Type.systemBars(), Insets.of(0, 84, 0, 48))
                .setInsets(WindowInsetsCompat.Type.displayCutout(), Insets.of(0, 60, 0, 0))
                .build();
        ViewCompat.dispatchApplyWindowInsets(root, insets);

        assertEquals(baseLeft, root.getPaddingLeft());
        assertEquals(baseTop + 84, root.getPaddingTop());   // systemBars(84) 와 cutout(60) 중 큰 쪽
        assertEquals(baseRight, root.getPaddingRight());
        assertEquals(baseBottom + 48, root.getPaddingBottom());

        // 두 번 불려도 누적되지 않는다
        ViewCompat.dispatchApplyWindowInsets(root, insets);
        assertEquals(baseTop + 84, root.getPaddingTop());
        assertEquals(baseBottom + 48, root.getPaddingBottom());
    }
}
