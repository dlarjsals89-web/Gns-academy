package com.gnsacademy.webcambridge;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.net.ServerSocket;
import java.net.Socket;
import java.nio.charset.Charset;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/**
 * 127.0.0.1:18765 에서만 열리는 아주 작은 HTTP 서버.
 *
 * exam-zone.html(https://dlarjsals89-web.github.io) 이 아래 주소로 사진을 받아 간다.
 *   GET /health   → {"ok":true,"connected":true,"width":1280,"height":720}
 *   GET /shot.jpg → 최신 프레임 JPEG (아직 없으면 503)
 *
 * https 페이지에서 http://127.0.0.1 은 브라우저가 '안전한 출처'로 보기 때문에,
 * CORS 헤더만 열어 주면 fetch 로 사진을 받아 canvas 에 그릴 수 있다.
 */
public class LocalHttpServer {

    private static final Charset ASCII = Charset.forName("UTF-8");

    private final int port;
    private final BridgeState state;

    private ServerSocket serverSocket;
    private Thread acceptThread;
    private volatile boolean running;
    private final ExecutorService workers = Executors.newFixedThreadPool(4);

    public LocalHttpServer(int port, BridgeState state) {
        this.port = port;
        this.state = state;
    }

    public synchronized boolean start() {
        if (running) return true;
        try {
            serverSocket = new ServerSocket();
            serverSocket.setReuseAddress(true);
            serverSocket.bind(new InetSocketAddress(InetAddress.getByName("127.0.0.1"), port));
        } catch (IOException e) {
            serverSocket = null;
            return false;
        }
        running = true;
        acceptThread = new Thread(this::acceptLoop, "gns-bridge-http");
        acceptThread.setDaemon(true);
        acceptThread.start();
        return true;
    }

    public synchronized void stop() {
        running = false;
        try {
            if (serverSocket != null) serverSocket.close();
        } catch (IOException ignored) {
        }
        serverSocket = null;
        workers.shutdownNow();
    }

    private void acceptLoop() {
        while (running) {
            try {
                final Socket socket = serverSocket.accept();
                workers.execute(() -> handle(socket));
            } catch (IOException e) {
                if (running) {
                    // 잠깐 쉬었다가 다시 받는다 (앱이 죽지 않게)
                    try {
                        Thread.sleep(120);
                    } catch (InterruptedException ie) {
                        return;
                    }
                } else {
                    return;
                }
            }
        }
    }

    private void handle(Socket socket) {
        try {
            socket.setSoTimeout(4000);
            final InputStream in = socket.getInputStream();
            final String requestLine = readLine(in);
            if (requestLine == null || requestLine.isEmpty()) {
                closeQuietly(socket);
                return;
            }
            // 요청 헤더는 끝까지 읽어 버린다 (연결이 꼬이지 않게)
            for (int i = 0; i < 40; i++) {
                final String line = readLine(in);
                if (line == null || line.isEmpty()) break;
            }

            final String[] parts = requestLine.split(" ");
            final String method = parts.length > 0 ? parts[0].toUpperCase() : "GET";
            String path = parts.length > 1 ? parts[1] : "/";
            final int q = path.indexOf('?');
            if (q >= 0) path = path.substring(0, q);

            final OutputStream out = socket.getOutputStream();

            if (method.equals("OPTIONS")) {
                writeHeadOnly(out, 204, "No Content");
            } else if (method.equals("GET") || method.equals("HEAD")) {
                if (path.equals("/health")) {
                    write(out, 200, "OK", "application/json; charset=utf-8",
                            state.healthJson().getBytes(ASCII));
                } else if (path.equals("/shot.jpg") || path.equals("/shot")) {
                    final byte[] frame = state.jpeg;
                    if (frame == null) {
                        write(out, 503, "Service Unavailable", "application/json; charset=utf-8",
                                "{\"ok\":false,\"reason\":\"no-frame\"}".getBytes(ASCII));
                    } else {
                        write(out, 200, "OK", "image/jpeg", frame);
                    }
                } else if (path.equals("/status")) {
                    write(out, 200, "OK", "application/json; charset=utf-8",
                            ("{\"ok\":true,\"message\":\"" + escape(state.message) + "\"}")
                                    .getBytes(ASCII));
                } else {
                    write(out, 404, "Not Found", "application/json; charset=utf-8",
                            "{\"ok\":false,\"reason\":\"not-found\"}".getBytes(ASCII));
                }
            } else {
                write(out, 405, "Method Not Allowed", "text/plain; charset=utf-8",
                        "method not allowed".getBytes(ASCII));
            }
            out.flush();
        } catch (IOException ignored) {
            // 브라우저가 그냥 끊은 경우가 흔하다
        } finally {
            closeQuietly(socket);
        }
    }

    private static String escape(String s) {
        if (s == null) return "";
        return s.replace("\\", "\\\\").replace("\"", "\\\"");
    }

    /** 첫 줄(메서드 + 경로)을 읽는다. 최대 4KB. */
    private static String readLine(InputStream in) throws IOException {
        final ByteArrayOutputStream buf = new ByteArrayOutputStream(128);
        int c;
        while ((c = in.read()) != -1) {
            if (c == '\n') break;
            if (c != '\r') buf.write(c);
            if (buf.size() > 4096) break;
        }
        if (c == -1 && buf.size() == 0) return null;
        return new String(buf.toByteArray(), ASCII);
    }

    private static void writeHeadOnly(OutputStream out, int code, String status) throws IOException {
        final String head = statusLine(code, status)
                + corsHeaders()
                + "Access-Control-Max-Age: 600\r\n"
                + "Content-Length: 0\r\n"
                + "Connection: close\r\n"
                + "\r\n";
        out.write(head.getBytes(ASCII));
    }

    private static void write(OutputStream out, int code, String status, String contentType, byte[] body)
            throws IOException {
        final String head = statusLine(code, status)
                + "Content-Type: " + contentType + "\r\n"
                + "Content-Length: " + body.length + "\r\n"
                + corsHeaders()
                + "Connection: close\r\n"
                + "\r\n";
        out.write(head.getBytes(ASCII));
        out.write(body);
    }

    private static String statusLine(int code, String status) {
        return "HTTP/1.1 " + code + " " + status + "\r\n";
    }

    private static String corsHeaders() {
        return "Access-Control-Allow-Origin: *\r\n"
                + "Access-Control-Allow-Methods: GET, HEAD, OPTIONS\r\n"
                + "Access-Control-Allow-Headers: *\r\n"
                // Chrome 의 Private Network Access 사전 요청 허용
                + "Access-Control-Allow-Private-Network: true\r\n"
                + "Cache-Control: no-store, no-cache, must-revalidate\r\n"
                + "Pragma: no-cache\r\n";
    }

    private static void closeQuietly(Socket socket) {
        try {
            socket.close();
        } catch (IOException ignored) {
        }
    }
}
