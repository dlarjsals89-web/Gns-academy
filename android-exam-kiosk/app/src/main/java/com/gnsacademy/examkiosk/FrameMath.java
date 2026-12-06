package com.gnsacademy.examkiosk;

/**
 * 화면이 꺼져도 송출할 때 프레임을 자르고 줄이는 계산 — exam-zone.html 의 rcamGrab / camSaveTf 와 같은 규칙.
 * 안드로이드 API 를 쓰지 않는 순수 계산이라, 기기 없이도 tools/relay-client-check.py 로 그대로 시험한다.
 */
final class FrameMath {

    private FrameMath() {
    }

    /** 1.0 ~ 3.0 (0.1 단위) */
    static double clampZoom(double z) {
        if (Double.isNaN(z)) return 1.0;
        if (z < 1.0) return 1.0;
        if (z > 3.0) return 3.0;
        return Math.round(z * 10.0) / 10.0;
    }

    /** 확대 배율대로 가운데를 잘라 낸 영역 {x, y, w, h} — 페이지 rcamGrab 과 같은 규칙. */
    static int[] cropBox(int sw, int sh, double zoom) {
        final double z = clampZoom(zoom);
        int cw = (int) Math.round(sw / z);
        int ch = (int) Math.round(sh / z);
        if (cw < 8) cw = 8;
        if (ch < 8) ch = 8;
        if (cw > sw) cw = sw;
        if (ch > sh) ch = sh;
        return new int[]{(sw - cw) / 2, (sh - ch) / 2, cw, ch};
    }

    /** 보낼 크기 {w, h} — 긴 쪽을 maxW 로 맞춘다(작으면 그대로). 페이지 rcamGrab 과 같은 규칙. */
    static int[] outSize(int cw, int ch, int maxW) {
        final float sc = Math.min(1f, maxW / (float) Math.max(cw, ch));
        return new int[]{Math.max(2, Math.round(cw * sc)), Math.max(2, Math.round(ch * sc))};
    }

    /** 상하 반전(flipV)·180°(rot180) → {좌우로 뒤집나, 위아래로 뒤집나} — 페이지 camSaveTf 와 같은 규칙. */
    static boolean[] flip(boolean flipV, boolean rot180) {
        return new boolean[]{rot180, flipV != rot180};
    }
}
