package kr.gnsacademy.student;

import android.app.Application;

public class App extends Application {

    @Override
    public void onCreate() {
        super.onCreate();
        Notifier.ensureChannel(this);
        // 연결이 된 폰에서만 주기 확인을 건다 (설정 화면에서 저장하면 그때 다시 건다)
        if (Prefs.configured(this) && !Prefs.studentId(this).isEmpty()) {
            PassWorker.schedule(this);
        }
    }
}
