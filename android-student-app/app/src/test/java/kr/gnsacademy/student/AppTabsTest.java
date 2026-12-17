package kr.gnsacademy.student;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;
import static org.junit.Assert.assertFalse;

import android.content.Context;
import android.widget.TextView;

import androidx.test.core.app.ApplicationProvider;

import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.Robolectric;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.annotation.Config;

/**
 * v1.2.0 — 탭 4개와 화면 잠금 규칙.
 *
 *   [진도표] [성적표] [3D 진도표] [상점]
 *   · 3D(math-3d.html)는 이제 잠금 없이 열린다.
 *   · 상점은 코인 상점(coin-shop.html) → 캐릭터 상점(shop-proto.html)까지 같은 탭 안에서 쓴다.
 *   · 관리자 화면(report.html·roster.html·exam-zone.html·office.html …)은 여전히 앱에서 열리지 않는다.
 *   · 페이지가 부르는 탭 이동(GnsApp.openTab)이 앱 탭과 같은 곳으로 간다.
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 35)
public class AppTabsTest {

    @Test
    public void 탭마다_여는_화면이_정해져_있다() {
        assertEquals(MainActivity.URL_PROGRESS, MainActivity.urlFor(MainActivity.TAB_PROGRESS));
        assertEquals(MainActivity.URL_REPORT, MainActivity.urlFor(MainActivity.TAB_REPORT));
        assertEquals(MainActivity.URL_3D, MainActivity.urlFor(MainActivity.TAB_3D));
        assertEquals(MainActivity.URL_SHOP, MainActivity.urlFor(MainActivity.TAB_SHOP));

        // 3D 는 실제 하늘섬 화면
        assertTrue(MainActivity.URL_3D.endsWith("/math-3d.html"));
        // 상점 탭은 코인 상점, 캐릭터 상점은 그 탭 안에서 이어진다
        assertTrue(MainActivity.belongsTo(MainActivity.TAB_SHOP, MainActivity.URL_SHOP));
        assertTrue(MainActivity.belongsTo(MainActivity.TAB_SHOP,
                MainActivity.BASE + "shop-proto.html"));
        // 다른 탭 화면은 그 탭 것으로 보지 않는다
        assertFalse(MainActivity.belongsTo(MainActivity.TAB_SHOP, MainActivity.URL_3D));
        assertFalse(MainActivity.belongsTo(MainActivity.TAB_3D, MainActivity.URL_SHOP));
        assertFalse(MainActivity.belongsTo(MainActivity.TAB_PROGRESS, MainActivity.URL_REPORT));
    }

    @Test
    public void 학생_화면_6개만_앱에서_열린다() {
        for (String ok : new String[]{"world.html", "my-report.html", "math-3d.html",
                "coin-shop.html", "shop-proto.html", "privacy.html"}) {
            assertTrue("허용돼야 함: " + ok,
                    MainActivity.isAllowedPath(MainActivity.PATH_PREFIX + ok));
            // 실제 주소는 /Gns-academy/ 처럼 대문자가 섞여도 통과해야 한다
            assertTrue("대소문자 무관: " + ok,
                    MainActivity.isAllowedPath("/Gns-academy/" + ok));
        }
        for (String no : new String[]{"report.html", "roster.html", "exam-zone.html", "office.html",
                "index.html", "pet-proto.html", "battle-proto.html", "defense-proto.html",
                "grade-live.html", "archive.html", "print-room.html"}) {
            assertFalse("막혀야 함: " + no,
                    MainActivity.isAllowedPath(MainActivity.PATH_PREFIX + no));
        }
    }

    @Test
    public void 페이지가_부르는_탭_이동이_앱_탭과_같다() {
        Context ctx = ApplicationProvider.getApplicationContext();
        Prefs.setEndpointOverride(ctx, "http://127.0.0.1:1", "test-key");
        Prefs.setSession(ctx, "tok-test", "s1", "임건민", "m1", System.currentTimeMillis() + 3600_000L);

        MainActivity a = Robolectric.buildActivity(MainActivity.class).setup().get();
        TextView title = a.findViewById(R.id.titleText);

        a.selectTabByName("shop");
        assertEquals("코인 상점", String.valueOf(title.getText()));
        a.selectTabByName("3d");
        assertEquals("3D 진도표", String.valueOf(title.getText()));
        a.selectTabByName("report");
        assertEquals("내 성적표", String.valueOf(title.getText()));
        a.selectTabByName("progress");
        assertEquals("GNS 진도표", String.valueOf(title.getText()));
        // 모르는 이름은 무시 — 지금 탭 그대로
        a.selectTabByName("exam-zone");
        assertEquals("GNS 진도표", String.valueOf(title.getText()));

        Prefs.clearSession(ctx);
        Prefs.clearEndpointOverride(ctx);
    }
}
