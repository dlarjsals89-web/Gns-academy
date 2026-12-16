package kr.gnsacademy.student;

import android.app.Application;

public class App extends Application {

    @Override
    public void onCreate() {
        super.onCreate();
        Notifier.ensureChannel(this);
        // 로그인된 폰에서만 주기 확인을 건다 (로그인하면 그때 다시 건다 · 로그아웃하면 취소)
        if (Prefs.hasSession(this)) {
            PassWorker.schedule(this);
        }
    }
}
