package kr.gnsacademy.student;

import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.text.InputFilter;
import android.view.View;
import android.view.inputmethod.EditorInfo;
import android.widget.ArrayAdapter;
import android.widget.Button;
import android.widget.EditText;
import android.widget.Spinner;
import android.widget.TextView;
import android.widget.Toast;

import androidx.appcompat.app.AppCompatActivity;
import androidx.core.graphics.Insets;
import androidx.core.splashscreen.SplashScreen;
import androidx.core.view.ViewCompat;
import androidx.core.view.WindowInsetsCompat;

import org.json.JSONArray;
import org.json.JSONObject;

import java.util.ArrayList;
import java.util.List;

/**
 * GNS 진도표 — 첫 화면(런처).
 *
 * 학생은 이름과 선생님께 받은 4자리 비밀번호만 넣는다.
 * 서버 함수 gns_student_login 이 학원 기록(gns_state) 안의 학생 PIN 해시와 대조하고,
 * 맞으면 세션 토큰을 준다. 앱은 그 토큰으로 자기 데이터만 받는다.
 *
 *   · 같은 이름이 여러 명이면 서버가 AMBIGUOUS_NAME + 학년 목록을 돌려준다 → 학년 선택 칸이 나타난다.
 *   · 아직 PIN 을 정하지 않은 학생(v1.4)은 비밀번호 칸을 비워 두고 이름만으로 로그인한다(pinNotSet).
 *     비번을 넣어 오면 PIN_NOT_SET 안내, 비번이 이미 있는 학생이 빈 칸으로 오면 BAD_INPUT 안내.
 *   · 원장 이름 로그인 (v1.2.1) — 이름에 '임건민' · '원장' · '원장님' · 'principal' 을 넣고
 *     원장 PIN(기본 9393, 서버 gns_state 의 adminPin 이 있으면 그 값)을 넣으면 sid='principal' 세션을 준다.
 *     이때 서버는 개인정보 없는 원장 체험용 학생 객체만 내려보낸다.
 *   · 재실행 시 저장된 세션 토큰이 있으면 바로 MainActivity 로 (자동 로그인).
 */
public class LoginActivity extends AppCompatActivity {

    static final String EXTRA_MSG = "msg";

    private EditText nameInput;
    private EditText pinInput;
    private View gradeBox;
    private Spinner gradeSpinner;
    private TextView errorText;
    private Button loginBtn;
    private String[] gradeIds = new String[0];
    private boolean busy = false;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        SplashScreen.installSplashScreen(this);
        super.onCreate(savedInstanceState);

        // 저장된 세션이 아직 살아 있으면 바로 메인으로 (자동 로그인)
        if (Prefs.hasSession(this)) {
            startActivity(new Intent(this, MainActivity.class));
            finish();
            return;
        }

        setContentView(R.layout.activity_login);

        nameInput = findViewById(R.id.nameInput);
        pinInput = findViewById(R.id.pinInput);
        gradeBox = findViewById(R.id.gradeBox);
        gradeSpinner = findViewById(R.id.gradeSpinner);
        errorText = findViewById(R.id.errorText);
        loginBtn = findViewById(R.id.loginBtn);

        applySystemBarInsets();

        pinInput.setFilters(new InputFilter[]{new InputFilter.LengthFilter(4)});

        String msg = getIntent().getStringExtra(EXTRA_MSG);
        if (msg != null && !msg.trim().isEmpty()) errorText.setText(msg.trim());

        loginBtn.setOnClickListener(v -> attemptLogin());
        pinInput.setOnEditorActionListener((tv, actionId, ev) -> {
            if (actionId == EditorInfo.IME_ACTION_DONE) {
                attemptLogin();
                return true;
            }
            return false;
        });
        findViewById(R.id.privacyLink).setOnClickListener(v -> openPrivacy());
        /* 체험판 — 학원생이 아니어도 PIN 없이 진도표를 둘러보고 개념 퀴즈를 풀 수 있다 */
        findViewById(R.id.guestBtn).setOnClickListener(v -> startActivity(new Intent(this, GuestActivity.class)));

        nameInput.requestFocus();
    }

    /**
     * 로그인 화면도 Android 15/16 의 Edge-to-Edge 화면에서 상단 상태바·하단 내비게이션 바·노치와
     * 겹치지 않게, 루트 컨테이너의 원래 패딩에 시스템 바·컷아웃 인셋을 더한다.
     */
    private void applySystemBarInsets() {
        final View root = findViewById(R.id.loginRoot);
        final int baseLeft = root.getPaddingLeft();
        final int baseTop = root.getPaddingTop();
        final int baseRight = root.getPaddingRight();
        final int baseBottom = root.getPaddingBottom();
        ViewCompat.setOnApplyWindowInsetsListener(root, (v, windowInsets) -> {
            Insets bars = windowInsets.getInsets(
                    WindowInsetsCompat.Type.systemBars() | WindowInsetsCompat.Type.displayCutout());
            v.setPadding(baseLeft + bars.left, baseTop + bars.top,
                    baseRight + bars.right, baseBottom + bars.bottom);
            return windowInsets;
        });
    }

    private void openPrivacy() {
        try {
            startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(MainActivity.URL_PRIVACY)));
        } catch (ActivityNotFoundException e) {
            Toast.makeText(this, "브라우저를 열 수 없습니다", Toast.LENGTH_SHORT).show();
        }
    }

    private void attemptLogin() {
        if (busy) return;
        final String name = nameInput.getText().toString().trim();
        final String pin = pinInput.getText().toString().trim();

        String grade = null;
        if (gradeBox.getVisibility() == View.VISIBLE && gradeIds.length > 0) {
            int pos = gradeSpinner.getSelectedItemPosition();
            if (pos >= 0 && pos < gradeIds.length) grade = gradeIds[pos];
        }

        if (name.isEmpty()) {
            errorText.setText("이름을 넣어 주세요. (원장님은 '임건민' 또는 '원장')");
            nameInput.requestFocus();
            return;
        }
        /* v1.4 — 비번 칸이 비어 있으면 그대로 서버로 보낸다 (비번이 아직 없는 학생은 이름만으로 로그인) */
        if (!pin.isEmpty() && !pin.matches("[0-9]{4}")) {
            errorText.setText("비밀번호는 숫자 4자리예요. (비밀번호가 없으면 비워 두세요)");
            pinInput.requestFocus();
            return;
        }
        if (Prefs.key(this).isEmpty()) {
            errorText.setText("앱에 서버 설정이 완료되지 않았어요. 학원에 문의해 주세요.");
            return;
        }

        busy = true;
        loginBtn.setEnabled(false);
        loginBtn.setText("로그인 중…");
        errorText.setText("");
        final String g = grade;

        new Thread(() -> {
            JSONObject res = null;
            String err = null;
            try {
                res = CloudClient.login(Prefs.url(getApplicationContext()), Prefs.key(getApplicationContext()),
                        name, pin, g);
            } catch (Exception e) {
                err = PassChecker.shortMsg(e);
            }
            final JSONObject fres = res;
            final String ferr = err;
            runOnUiThread(() -> {
                busy = false;
                loginBtn.setEnabled(true);
                loginBtn.setText("로그인");
                handleLogin(fres, ferr);
            });
        }, "gns-login").start();
    }

    private void handleLogin(JSONObject res, String err) {
        if (res == null) {
            errorText.setText("로그인하지 못했어요 · " + (err == null || err.isEmpty() ? "네트워크 오류" : err));
            return;
        }
        if (res.optBoolean("ok", false)) {
            String token = res.optString("token", "");
            String sid = res.optString("sid", "");
            String name = res.optString("name", "");
            String grade = res.optString("grade", "");
            long expiresIn = res.optLong("expiresIn", 30L * 24L * 3600L);
            long exp = System.currentTimeMillis() + Math.max(60L, expiresIn) * 1000L;

            String oldSid = Prefs.studentId(this);
            Prefs.setSession(this, token, sid, name, grade, exp);
            if (!sid.equals(oldSid) || Prefs.cloud(this).isEmpty()) {
                Prefs.setLastAt(this, 0L);   // 학생이 바뀌면 알림 기준점을 다시 잡는다
                Prefs.setLastCheck(this, 0L, "");
            }
            PassWorker.schedule(this);

            startActivity(new Intent(this, MainActivity.class));
            finish();
            return;
        }

        String code = res.optString("error", "");
        String msg = res.optString("message", "");

        if ("AMBIGUOUS_NAME".equals(code)) {
            JSONArray arr = res.optJSONArray("grades");
            List<String> ids = new ArrayList<>();
            List<String> labels = new ArrayList<>();
            if (arr != null) {
                for (int i = 0; i < arr.length(); i++) {
                    String gid = arr.optString(i, "").trim();
                    if (gid.isEmpty()) continue;
                    ids.add(gid);
                    labels.add(UnitNames.grade(gid));
                }
            }
            if (!ids.isEmpty()) {
                gradeIds = ids.toArray(new String[0]);
                ArrayAdapter<String> ad = new ArrayAdapter<>(this,
                        android.R.layout.simple_spinner_item, labels);
                ad.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item);
                gradeSpinner.setAdapter(ad);
                gradeBox.setVisibility(View.VISIBLE);
            }
        }

        if (msg == null || msg.isEmpty()) msg = defaultMessage(code);

        if ("WRONG_PIN".equals(code)) {
            int rem = res.optInt("remaining", -1);
            if (rem > 0) msg = msg + " (남은 시도 " + rem + "번)";
            pinInput.setText("");
            pinInput.requestFocus();
        } else if ("LOCKED".equals(code)) {
            int ra = res.optInt("retryAfter", 0);
            if (ra >= 60) msg = msg + " (" + ((ra + 59) / 60) + "분 뒤)";
            else if (ra > 0) msg = msg + " (" + ra + "초 뒤)";
        } else if ("NOT_FOUND".equals(code)) {
            nameInput.requestFocus();
        } else if ("PIN_NOT_SET".equals(code)) {
            /* 서버 안내를 그대로 보여 준다 — 아직 비번이 없으면 비번 칸을 비우고 이름만으로 로그인 */
            pinInput.requestFocus();
        } else if ("PIN_UNSUPPORTED".equals(code)) {
            pinInput.requestFocus();
        } else if ("BAD_INPUT".equals(code)) {
            if (msg.contains("비밀번호")) pinInput.requestFocus();
            else {
                nameInput.requestFocus();
                nameInput.selectAll();
            }
        }
        errorText.setText(msg);
    }

    private static String defaultMessage(String code) {
        switch (code == null ? "" : code) {
            case "BAD_INPUT":
                return "이름과 비밀번호를 다시 확인해 주세요.";
            case "NOT_FOUND":
                return "이 이름으로 등록된 학생을 찾지 못했어요.";
            case "AMBIGUOUS_NAME":
                return "같은 이름이 여러 명이에요. 학년을 골라 주세요.";
            case "PIN_NOT_SET":
                return "아직 비밀번호가 정해지지 않았어요. 비밀번호 칸을 비워 두고 이름만 넣어 로그인해 주세요.";
            case "PIN_UNSUPPORTED":
                return "선생님께 비밀번호를 다시 정해 달라고 해 주세요.";
            case "WRONG_PIN":
                return "비밀번호가 맞지 않아요.";
            case "LOCKED":
                return "비밀번호를 5번 틀려서 잠시 잠겼어요.";
            case "NO_DATA":
                return "학원 기록을 찾지 못했어요. 잠시 후 다시 해 주세요.";
            default:
                return "로그인하지 못했어요. 잠시 후 다시 해 주세요.";
        }
    }
}
