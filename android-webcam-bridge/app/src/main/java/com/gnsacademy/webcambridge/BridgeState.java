package com.gnsacademy.webcambridge;

/**
 * 앱과 로컬 HTTP 서버가 함께 보는 현재 상태.
 * 서비스(카메라 담당)와 서버 스레드가 서로 다른 스레드에서 읽고 쓰므로 값은 모두 volatile.
 */
public class BridgeState {

    /** 최신 JPEG 한 장 (없으면 null) */
    public volatile byte[] jpeg;
    /** JPEG 크기 */
    public volatile int width;
    public volatile int height;
    /** 카메라가 열려서 프레임이 들어오고 있는지 */
    public volatile boolean connected;
    /** 앱 화면에 보여 줄 안내 문구 */
    public volatile String message = "USB 웹캠을 찾는 중…";

    public String healthJson() {
        final byte[] frame = jpeg;
        final boolean live = connected && frame != null;
        final int w = live ? width : 0;
        final int h = live ? height : 0;
        return "{\"ok\":true,\"connected\":" + live + ",\"width\":" + w + ",\"height\":" + h + "}";
    }
}
