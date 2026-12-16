package kr.gnsacademy.student;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.InetAddress;
import java.net.ServerSocket;
import java.net.Socket;
import java.nio.charset.StandardCharsets;

/**
 * 검사용 가짜 Supabase RPC 서버.
 *   POST /rest/v1/rpc/… 요청을 받아 정해 둔 JSON 을 돌려준다.
 *   마지막 요청 경로와 본문을 기억해 두어 "무엇을 보냈는지" 확인할 수 있다.
 */
final class RpcServer implements Runnable {

    private final ServerSocket socket;
    private volatile boolean running = true;
    private volatile int status = 200;
    private volatile String response = "{}";
    private volatile String lastPath = "";
    private volatile String lastBody = "";
    private volatile String lastApikey = "";

    RpcServer() throws IOException {
        socket = new ServerSocket(0, 20, InetAddress.getByName("127.0.0.1"));
    }

    int port() {
        return socket.getLocalPort();
    }

    String url() {
        return "http://127.0.0.1:" + port();
    }

    void setResponse(int status, String json) {
        this.status = status;
        this.response = json == null ? "{}" : json;
    }

    String lastPath() {
        return lastPath;
    }

    String lastBody() {
        return lastBody;
    }

    String lastApikey() {
        return lastApikey;
    }

    void start() {
        Thread t = new Thread(this, "fake-supabase-rpc");
        t.setDaemon(true);
        t.start();
    }

    @Override
    public void run() {
        while (running) {
            try (Socket s = socket.accept()) {
                InputStream in = s.getInputStream();

                /* 머리(헤더)를 \r\n\r\n 까지 바이트 그대로 읽는다 — 한글 본문은 글자 수와 바이트 수가 달라서 */
                ByteArrayOutputStream headBuf = new ByteArrayOutputStream();
                int prev3 = 0, prev2 = 0, prev1 = 0, b;
                while ((b = in.read()) != -1) {
                    headBuf.write(b);
                    if (prev3 == '\r' && prev2 == '\n' && prev1 == '\r' && b == '\n') break;
                    prev3 = prev2;
                    prev2 = prev1;
                    prev1 = b;
                }
                String headText = new String(headBuf.toByteArray(), StandardCharsets.UTF_8);
                String[] lines = headText.split("\r\n");
                if (lines.length == 0) continue;
                String[] parts = lines[0].split(" ");
                lastPath = parts.length > 1 ? parts[1] : "";

                int contentLength = 0;
                for (int i = 1; i < lines.length; i++) {
                    String line = lines[i];
                    int c = line.indexOf(':');
                    if (c <= 0) continue;
                    String name = line.substring(0, c).trim().toLowerCase();
                    String value = line.substring(c + 1).trim();
                    if (name.equals("content-length")) {
                        try {
                            contentLength = Integer.parseInt(value);
                        } catch (NumberFormatException ignored) {
                        }
                    } else if (name.equals("apikey")) {
                        lastApikey = value;
                    }
                }

                byte[] body = new byte[contentLength];
                int got = 0;
                while (got < contentLength) {
                    int n = in.read(body, got, contentLength - got);
                    if (n <= 0) break;
                    got += n;
                }
                lastBody = new String(body, 0, got, StandardCharsets.UTF_8);

                byte[] payload = response.getBytes(StandardCharsets.UTF_8);
                String head = "HTTP/1.1 " + status + " OK\r\n"
                        + "Content-Type: application/json; charset=utf-8\r\n"
                        + "Content-Length: " + payload.length + "\r\n"
                        + "Connection: close\r\n\r\n";
                OutputStream out = s.getOutputStream();
                out.write(head.getBytes(StandardCharsets.UTF_8));
                out.write(payload);
                out.flush();
            } catch (IOException ignored) {
                // 소켓이 닫히면 끝
            }
        }
    }

    void stop() {
        running = false;
        try {
            socket.close();
        } catch (IOException ignored) {
        }
    }
}
