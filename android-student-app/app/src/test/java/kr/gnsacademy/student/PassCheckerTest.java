package kr.gnsacademy.student;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;

import org.json.JSONArray;
import org.json.JSONObject;
import org.junit.Test;

import java.util.List;

/**
 * '누가 새로 통과했나' 를 고르는 규칙 검사 — 알림이 엉뚱하게 울리지 않게 하는 부분.
 * Android 없이 도는 순수 로직이라 JVM 테스트로 돌린다.
 */
public class PassCheckerTest {

    private static JSONArray records() throws Exception {
        JSONArray a = new JSONArray();
        a.put(new JSONObject("{\"id\":\"a1\",\"unit\":\"m1-lineq\",\"stage\":\"calc\",\"score\":90,\"pass\":true,\"at\":1000,\"studentId\":\"s1\",\"name\":\"임건민\"}"));
        a.put(new JSONObject("{\"id\":\"a2\",\"unit\":\"m1-lineq\",\"stage\":\"app\",\"score\":40,\"pass\":false,\"at\":2000,\"studentId\":\"s1\",\"name\":\"임건민\"}"));
        a.put(new JSONObject("{\"id\":\"a3\",\"unit\":\"m1-prime\",\"stage\":\"concept\",\"score\":100,\"pass\":true,\"at\":3000,\"studentId\":\"s1\",\"name\":\"임건민\"}"));
        a.put(new JSONObject("{\"id\":\"a4\",\"unit\":\"m1-prime\",\"stage\":\"concept\",\"score\":100,\"pass\":true,\"at\":3500,\"studentId\":\"s2\",\"name\":\"홍길동\"}"));
        a.put(new JSONObject("{\"id\":\"a5\",\"unit\":\"m1-prime\",\"stage\":\"concept\",\"score\":100,\"pass\":true,\"at\":4000,\"studentId\":\"s1\",\"name\":\"임건민\",\"demo\":true}"));
        a.put(new JSONObject("{\"id\":\"a6\",\"unit\":\"m1-prime\",\"stage\":\"calc\",\"score\":85,\"pass\":true,\"at\":5000,\"studentId\":\"s1\",\"name\":\"임건민\",\"partial\":true}"));
        return a;
    }

    @Test
    public void 내_기록만_골라낸다() throws Exception {
        List<JSONObject> mine = PassChecker.mine(records(), "s1", "임건민");
        StringBuilder ids = new StringBuilder();
        for (JSONObject r : mine) ids.append(r.optString("id")).append(',');
        // a4(다른 학생), a5(데모) 는 빠진다
        assertEquals("a1,a2,a3,a6,", ids.toString());
    }

    @Test
    public void 학생_id가_없으면_이름으로_찾는다() throws Exception {
        List<JSONObject> mine = PassChecker.mine(records(), "", "홍길동");
        assertEquals(1, mine.size());
        assertEquals("a4", mine.get(0).optString("id"));
    }

    @Test
    public void 처음_연결하면_지난_기록으로_알림을_쏘지_않는다() throws Exception {
        List<JSONObject> mine = PassChecker.mine(records(), "s1", "임건민");
        long baseline = PassChecker.maxAt(mine);
        assertEquals(5000L, baseline);
        // 기준점을 잡은 직후에는 새 통과가 없다
        assertEquals(0, PassChecker.fresh(mine, baseline).size());
    }

    @Test
    public void 새로_통과한_것만_오래된_순서로() throws Exception {
        List<JSONObject> mine = PassChecker.mine(records(), "s1", "임건민");
        // 기준점 1500 → a1 은 이미 본 기록, a2 는 불합격, a3 통과, a6 은 부분 채점
        List<JSONObject> fresh = PassChecker.fresh(mine, 1500L);
        assertEquals(1, fresh.size());
        assertEquals("a3", fresh.get(0).optString("id"));

        // 기준점 0 이면 통과한 a1, a3 만 (a6 partial 제외)
        List<JSONObject> fromZero = PassChecker.fresh(mine, 0L);
        assertEquals(2, fromZero.size());
        assertEquals("a1", fromZero.get(0).optString("id"));
        assertEquals("a3", fromZero.get(1).optString("id"));
    }

    @Test
    public void 알림_문구는_단원_이름과_점수로_만든다() throws Exception {
        JSONObject r = new JSONObject("{\"unit\":\"m1-lineq\",\"stage\":\"calc\",\"score\":92.4,\"pass\":true,\"at\":1}");
        String line = PassChecker.line(null, r);
        // UnitNames 는 Context(assets) 를 쓰지만, 없으면 unit id 로 대신한다
        assertTrue(line.contains("계산력"));
        assertTrue(line.contains("92점"));
    }

    @Test
    public void 단계_이름표() {
        assertEquals("개념·서술형", UnitNames.stage("concept"));
        assertEquals("계산력", UnitNames.stage("calc"));
        assertEquals("응용·심화", UnitNames.stage("app"));
        assertEquals("", UnitNames.stage(""));
    }
}
