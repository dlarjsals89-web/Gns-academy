package kr.gnsacademy.student;

import android.Manifest;
import android.content.pm.PackageManager;
import android.os.Build;
import android.os.Bundle;
import android.text.InputType;
import android.view.MenuItem;
import android.view.View;
import android.widget.Button;
import android.widget.CheckBox;
import android.widget.EditText;
import android.widget.TextView;
import android.widget.Toast;

import androidx.appcompat.app.AlertDialog;
import androidx.appcompat.app.AppCompatActivity;
import androidx.core.content.ContextCompat;

import org.json.JSONObject;

import java.util.List;

/**
 * 설정 화면 — 연결 정보(주소·anon 키)와 '내 학생'을 한 번만 정해 두면 된다.
 */
public class SetupActivity extends AppCompatActivity {

    private static final int REQ_NOTIF = 4201;

    private EditText urlInput;
    private EditText keyInput;
    private CheckBox showKey;
    private CheckBox notifySwitch;
    private TextView studentText;
    private TextView statusText;
    private TextView resultText;

    private String pickedId = "";
    private String pickedName = "";

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_setup);

        if (getSupportActionBar() != null) {
            getSupportActionBar().setDisplayHomeAsUpEnabled(true);
            getSupportActionBar().setTitle("GNS 진도표 설정");
        }

        urlInput = findViewById(R.id.urlInput);
        keyInput = findViewById(R.id.keyInput);
        showKey = findViewById(R.id.showKey);
        notifySwitch = findViewById(R.id.notifySwitch);
        studentText = findViewById(R.id.studentText);
        statusText = findViewById(R.id.statusText);
        resultText = findViewById(R.id.resultText);

        urlInput.setText(Prefs.url(this));
        keyInput.setText(Prefs.key(this));
        notifySwitch.setChecked(Prefs.notifyOn(this));
        pickedId = Prefs.studentId(this);
        pickedName = Prefs.studentName(this);
        paintStudent();

        showKey.setOnCheckedChangeListener((b, checked) -> {
            int type = checked
                    ? InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_VISIBLE_PASSWORD
                    : InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_PASSWORD;
            keyInput.setInputType(type);
            keyInput.setSelection(keyInput.getText().length());
        });

        findViewById(R.id.pickBtn).setOnClickListener(v -> pickStudent());
        findViewById(R.id.saveBtn).setOnClickListener(v -> save());
        findViewById(R.id.testBtn).setOnClickListener(v -> testNotification());
        findViewById(R.id.checkBtn).setOnClickListener(v -> checkNow());

        paintStatus();

        // 알림을 켜 두려는 사람에게는 이 화면에서 바로 물어본다
        if (notifySwitch.isChecked() && Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU
                && !Notifier.allowed(this)) {
            requestPermissions(new String[]{Manifest.permission.POST_NOTIFICATIONS}, REQ_NOTIF);
        }
    }

    private void paintStudent() {
        if (pickedId.isEmpty() && pickedName.isEmpty()) {
            studentText.setText("연결된 학생 : (아직 없음)");
        } else {
            studentText.setText("연결된 학생 : " + (pickedName.isEmpty() ? pickedId : pickedName));
        }
    }

    private void paintStatus() {
        StringBuilder sb = new StringBuilder();
        if (Prefs.configured(this) && !Prefs.studentId(this).isEmpty()) {
            sb.append("✅ 연결됨 · ").append(Prefs.studentName(this));
        } else if (Prefs.configured(this)) {
            sb.append("🔑 주소·키는 있음 · 학생을 골라 주세요");
        } else {
            sb.append("연결 정보를 아직 넣지 않았습니다. 학원에서 받은 주소와 anon 키를 넣어 주세요.");
        }
        long last = Prefs.lastCheckAt(this);
        if (last > 0) {
            sb.append("\n마지막 확인 ").append(PassChecker.timeLabel(last));
            String r = Prefs.lastResult(this);
            if (!r.isEmpty()) sb.append(" · ").append(r);
        }
        if (!Notifier.allowed(this)) {
            sb.append("\n🔕 알림 권한이 꺼져 있습니다 — 알림 테스트를 누르면 허용을 물어봅니다.");
        }
        statusText.setText(sb.toString());
    }

    /* ------------------------------------------------------------ 학생 고르기 */

    private void pickStudent() {
        String url = CloudClient.norm(urlInput.getText().toString());
        String key = keyInput.getText().toString().trim();
        if (url.isEmpty() || key.isEmpty()) {
            Toast.makeText(this, "주소와 anon 키를 먼저 넣어 주세요", Toast.LENGTH_SHORT).show();
            return;
        }
        resultText.setText("학생 목록을 받아 오는 중…");
        new Thread(() -> {
            try {
                JSONObject row = CloudClient.fetchState(url, key);
                List<CloudClient.Student> list = CloudClient.students(row);
                runOnUiThread(() -> {
                    if (list.isEmpty()) {
                        resultText.setText("명부를 받지 못했습니다. 학원 태블릿에서 학생을 한 명 이상 등록했는지 확인해 주세요.");
                        return;
                    }
                    String[] labels = new String[list.size()];
                    for (int i = 0; i < list.size(); i++) labels[i] = list.get(i).label();
                    resultText.setText("학생 " + list.size() + "명을 받았습니다. 이름을 골라 주세요.");
                    new AlertDialog.Builder(this)
                            .setTitle("내 이름 고르기")
                            .setItems(labels, (d, which) -> {
                                CloudClient.Student s = list.get(which);
                                pickedId = s.id;
                                pickedName = s.name;
                                paintStudent();
                            })
                            .setNegativeButton("닫기", null)
                            .show();
                });
            } catch (Exception e) {
                runOnUiThread(() -> resultText.setText("목록을 받지 못했습니다 · " + PassChecker.shortMsg(e)));
            }
        }).start();
    }

    /* ------------------------------------------------------------ 저장 */

    /** 화면에 적힌 값을 그대로 저장한다. 하나라도 비어 있으면 false. */
    private boolean persist() {
        String url = CloudClient.norm(urlInput.getText().toString());
        String key = keyInput.getText().toString().trim();
        if (url.isEmpty()) {
            urlInput.setError("주소를 넣어 주세요");
            return false;
        }
        if (key.isEmpty()) {
            keyInput.setError("anon 키를 넣어 주세요");
            return false;
        }
        if (pickedId.isEmpty() && pickedName.isEmpty()) {
            Toast.makeText(this, "내 이름을 먼저 골라 주세요", Toast.LENGTH_SHORT).show();
            pickStudent();
            return false;
        }

        boolean studentChanged = !pickedId.equals(Prefs.studentId(this));
        Prefs.setUrl(this, url);
        Prefs.setKey(this, key);
        Prefs.setStudent(this, pickedId, pickedName);
        Prefs.setNotifyOn(this, notifySwitch.isChecked());
        if (studentChanged) {
            Prefs.setLastAt(this, 0L);   // 학생이 바뀌면 기준점을 다시 잡는다
            Prefs.setLastCheck(this, 0L, "");
        }
        PassWorker.schedule(this);
        paintStatus();
        return true;
    }

    private void save() {
        if (!persist()) return;
        PassWorker.runNow(this);
        Toast.makeText(this, "저장했습니다. 시험 통과를 확인할게요!", Toast.LENGTH_SHORT).show();
        resultText.setText("저장 완료 · " + (pickedName.isEmpty() ? pickedId : pickedName));
        finish();
    }

    /* ------------------------------------------------------------ 테스트 · 즉시 확인 */

    private void testNotification() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU && !Notifier.allowed(this)) {
            requestPermissions(new String[]{Manifest.permission.POST_NOTIFICATIONS}, REQ_NOTIF);
            return;
        }
        Notifier.pass(this, "🎉 통과닷! (테스트)",
                "「일차방정식」 계산력 합격! · 92점\n이렇게 알림이 옵니다.");
        Toast.makeText(this, "알림을 보냈습니다 — 위에서 확인해 보세요", Toast.LENGTH_SHORT).show();
    }

    private void checkNow() {
        if (!persist()) return;   // 화면에 적힌 값으로 바로 확인한다
        resultText.setText("확인 중…");
        new Thread(() -> {
            PassChecker.Result r = PassChecker.check(this);
            runOnUiThread(() -> {
                String msg = r.message;
                if (r.newPass > 0) msg = "🎉 " + msg;
                resultText.setText(msg);
                paintStatus();
            });
        }).start();
    }

    @Override
    public void onRequestPermissionsResult(int requestCode, String[] permissions, int[] grantResults) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults);
        if (requestCode == REQ_NOTIF) {
            if (grantResults.length > 0 && grantResults[0] == PackageManager.PERMISSION_GRANTED) {
                testNotification();
            } else {
                resultText.setText("알림 권한이 꺼져 있습니다 — 폰 설정 › 앱 › GNS 진도표 › 알림에서 켤 수 있습니다.");
            }
            paintStatus();
        }
    }

    @Override
    public boolean onOptionsItemSelected(@androidx.annotation.NonNull MenuItem item) {
        if (item.getItemId() == android.R.id.home) {
            finish();
            return true;
        }
        return super.onOptionsItemSelected(item);
    }
}
