package kr.gnsacademy.student;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertTrue;

import android.content.Context;
import android.view.View;
import android.widget.TextView;

import androidx.test.core.app.ApplicationProvider;

import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.Robolectric;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.annotation.Config;

/**
 * 화면이 실제로 떠 보는지 (테마·레이아웃·리소스가 깨지지 않았는지) 확인한다.
 * 진짜 폰이 없어도 '켜자마자 죽는' 사고는 여기서 잡힌다.
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 35)
public class ScreenTest {

    @Test
    public void 로그인화면이_열린다() {
        Context ctx = ApplicationProvider.getApplicationContext();
        Prefs.clearSession(ctx);

        LoginActivity a = Robolectric.buildActivity(LoginActivity.class).setup().get();
        assertNotNull(a);

        TextView name = a.findViewById(R.id.nameInput);
        assertNotNull(name);
        assertEquals(View.VISIBLE, a.findViewById(R.id.loginBtn).getVisibility());
        assertEquals(View.GONE, a.findViewById(R.id.gradeBox).getVisibility());   // 동명이인일 때만 보인다
        TextView err = a.findViewById(R.id.errorText);
        assertNotNull(err);

        // v1.2.1 — 로그인 화면 안내에 원장 이름 로그인(임건민/원장)을 알린다
        TextView hint = a.findViewById(R.id.loginHint);
        assertNotNull(hint);
        String ht = String.valueOf(hint.getText());
        assertTrue(ht, ht.contains("원장") && ht.contains("임건민") && ht.contains("4자리"));
        TextView ver = a.findViewById(R.id.verText);
        assertNotNull(ver);
        assertTrue(String.valueOf(ver.getText()), String.valueOf(ver.getText()).contains("1.2.1"));
    }

    @Test
    public void 세션이_있으면_메인화면이_열리고_탭_4개가_있다() {
        Context ctx = ApplicationProvider.getApplicationContext();
        Prefs.setEndpointOverride(ctx, "http://127.0.0.1:1", "test-key");   // 검사 중 실제 서버를 부르지 않게
        Prefs.setSession(ctx, "tok-test", "s1", "임건민", "m1", System.currentTimeMillis() + 3600_000L);

        MainActivity a = Robolectric.buildActivity(MainActivity.class).setup().get();
        assertNotNull(a);
        assertNotNull(a.findViewById(R.id.web));
        assertNotNull(a.findViewById(R.id.infoBtn));
        assertNotNull(a.findViewById(R.id.tabProgress));
        assertNotNull(a.findViewById(R.id.tabReport));
        assertNotNull(a.findViewById(R.id.tab3d));
        assertNotNull(a.findViewById(R.id.tabShop));

        // 탭 2 : 성적표는 내 성적표 화면 주소를 연다
        a.findViewById(R.id.tabReport).performClick();
        assertEquals(View.VISIBLE, a.findViewById(R.id.web).getVisibility());
        assertEquals("내 성적표", String.valueOf(((TextView) a.findViewById(R.id.titleText)).getText()));

        // 탭 3 : 3D 는 이제 잠금 없이 math-3d.html 을 연다 (안내 화면·숨김 없음)
        a.findViewById(R.id.tab3d).performClick();
        assertEquals(View.VISIBLE, a.findViewById(R.id.web).getVisibility());
        assertEquals("3D 진도표", String.valueOf(((TextView) a.findViewById(R.id.titleText)).getText()));

        // 탭 4 : 상점은 코인 상점(간식·선물 교환 + 옷장)을 연다
        a.findViewById(R.id.tabShop).performClick();
        assertEquals(View.VISIBLE, a.findViewById(R.id.web).getVisibility());
        assertEquals("코인 상점", String.valueOf(((TextView) a.findViewById(R.id.titleText)).getText()));

        // 탭 1 로 돌아오면 다시 진도표
        a.findViewById(R.id.tabProgress).performClick();
        assertEquals(View.VISIBLE, a.findViewById(R.id.web).getVisibility());
        assertEquals("GNS 진도표", String.valueOf(((TextView) a.findViewById(R.id.titleText)).getText()));

        Prefs.clearSession(ctx);
        Prefs.clearEndpointOverride(ctx);
    }
}
