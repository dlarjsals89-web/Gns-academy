package com.gnsacademy.examkiosk;

import org.json.JSONObject;

/**
 * 화면이 꺼져도 송출(RelayService)이 쓰는 Supabase 통신(RelayClient)을 안드로이드 없이 그대로 시험한다.
 * tools/relay-client-check.py 가 RelayClient.java 와 이 파일을 함께 컴파일해 가짜 Supabase 서버에 붙여 본다.
 *
 * 사용: java -cp <out>:json.jar com.gnsacademy.examkiosk.RelayClientProbe <supabase URL> <anon key>
 */
public class RelayClientProbe {

    public static void main(String[] a) throws Exception {
        final String base = a[0];
        final String key = a[1];
        final RelayClient c = new RelayClient(base, key);

        /* 1) 아직 없는 행(3번 자리) — 예외 없이 null */
        print("ctl_empty", c.getRow(RelayClient.rowId(3, "-ctl"), ""));

        /* 2) 프리뷰 올리기 → 그대로 읽힌다 */
        final JSONObject d = new JSONObject();
        d.put("v", 1);
        d.put("seat", 1);
        d.put("preview", "data:image/jpeg;base64,QUJD");
        d.put("ts", 1234567890123L);
        d.put("camReady", true);
        d.put("zoom", 1.5);
        c.putRow(RelayClient.rowId(1, "-pv"), d);
        final JSONObject pv = c.getRow(RelayClient.rowId(1, "-pv"), "");
        print("pv", pv);

        /* 3) 같은 updated_at 이후로는 아무것도 안 온다 (트래픽 절약용 since) */
        final String at = pv == null ? "" : pv.optString("updated_at");
        System.out.println("pv_since_null=" + (c.getRow(RelayClient.rowId(1, "-pv"), at) == null));

        /* 4) 태블릿이 써 둔 ctl(보고 있음 + 촬영 요청)을 그대로 읽는다 */
        print("ctl", c.getRow(RelayClient.rowId(1, "-ctl"), ""));

        /* 5) 고화질 촬영본 행 */
        final JSONObject s = new JSONObject();
        s.put("v", 1);
        s.put("seat", 1);
        s.put("img", "data:image/jpeg;base64,REVG");
        s.put("reqId", "rabc123");
        s.put("shotTs", 1234567890999L);
        s.put("camReady", true);
        c.putRow(RelayClient.rowId(1, ""), s);
        print("shot", c.getRow(RelayClient.rowId(1, ""), ""));

        /* 6) 자리마다 행이 갈린다 */
        final JSONObject s2 = new JSONObject();
        s2.put("seat", 2);
        s2.put("preview", "data:image/jpeg;base64,SEVJ");
        c.putRow(RelayClient.rowId(2, "-pv"), s2);
        print("seat2", c.getRow(RelayClient.rowId(2, "-pv"), ""));
        final JSONObject pv1 = c.getRow(RelayClient.rowId(1, "-pv"), "");
        System.out.println("seat1_untouched=" + (pv1 == null ? "null"
                : pv1.optJSONObject("students").optString("preview")));

        /* 7) 서버가 없으면 빨리 실패한다 (화면이 꺼진 채 매달리지 않게) */
        try {
            new RelayClient("http://127.0.0.1:1", key).getRow(RelayClient.rowId(1, "-ctlx"), "");
            System.out.println("err=none");
        } catch (Throwable t) {
            System.out.println("err=" + t.getClass().getSimpleName());
        }
        /* 8) 프레임 자르기·줄이기 — 페이지 rcamGrab 과 같은 값이어야 한다 */
        final int[][] cases = {{1280, 960, 1, 640}, {1280, 960, 2, 640}, {1280, 960, 3, 1600},
                               {1600, 1200, 2, 1600}, {1280, 960, 1, 1600}};
        for (int[] cs : cases) {
            final int[] b = FrameMath.cropBox(cs[0], cs[1], cs[2]);
            final int[] o = FrameMath.outSize(b[2], b[3], cs[3]);
            System.out.println("math:" + cs[0] + "," + cs[1] + "," + cs[2] + "," + cs[3] + ","
                    + b[0] + "," + b[1] + "," + b[2] + "," + b[3] + "," + o[0] + "," + o[1]);
        }

        /* 9) 상하 반전 / 180° 조합 — 페이지 camSaveTf 와 같은 규칙 */
        final boolean[][] flips = {{false, false}, {true, false}, {false, true}, {true, true}};
        for (boolean[] f : flips) {
            final boolean[] r = FrameMath.flip(f[0], f[1]);
            System.out.println("flip:" + (f[0] ? 1 : 0) + "," + (f[1] ? 1 : 0) + "," + (r[0] ? 1 : 0) + "," + (r[1] ? 1 : 0));
        }
        System.out.println("done");
    }

    private static void print(String name, JSONObject row) {
        System.out.println(name + "=" + (row == null ? "null" : row.toString()));
    }
}
