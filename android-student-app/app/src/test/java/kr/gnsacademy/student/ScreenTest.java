package kr.gnsacademy.student;

import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertTrue;

import android.widget.TextView;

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
    public void 설정화면이_열린다() {
        SetupActivity a = Robolectric.buildActivity(SetupActivity.class).setup().get();
        assertNotNull(a);
        TextView status = a.findViewById(R.id.statusText);
        assertNotNull(status);
        TextView student = a.findViewById(R.id.studentText);
        assertTrue(String.valueOf(student.getText()).contains("연결된 학생"));
    }

    @Test
    public void 메인화면이_열린다() {
        MainActivity a = Robolectric.buildActivity(MainActivity.class).setup().get();
        assertNotNull(a);
        assertNotNull(a.findViewById(R.id.web));
        assertNotNull(a.findViewById(R.id.chip));
    }
}
