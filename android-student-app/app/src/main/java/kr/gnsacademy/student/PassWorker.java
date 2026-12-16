package kr.gnsacademy.student;

import android.content.Context;

import androidx.annotation.NonNull;
import androidx.work.BackoffPolicy;
import androidx.work.Constraints;
import androidx.work.ExistingPeriodicWorkPolicy;
import androidx.work.ExistingWorkPolicy;
import androidx.work.NetworkType;
import androidx.work.OneTimeWorkRequest;
import androidx.work.PeriodicWorkRequest;
import androidx.work.WorkManager;
import androidx.work.Worker;
import androidx.work.WorkerParameters;

import java.util.concurrent.TimeUnit;

/**
 * 앱이 꺼져 있어도 15분마다 시험 통과를 확인한다.
 * (Android 의 주기 작업 최소 간격이 15분이다)
 */
public class PassWorker extends Worker {

    private static final String PERIODIC = "gns-pass-poll";
    private static final String ONCE = "gns-pass-now";

    public PassWorker(@NonNull Context context, @NonNull WorkerParameters params) {
        super(context, params);
    }

    @NonNull
    @Override
    public Result doWork() {
        try {
            PassChecker.Result r = PassChecker.check(getApplicationContext());
            // 로그인 세션이 없거나 만료됐으면 다시 시도해 봐야 소용없다 (로그인 화면에서 새로 로그인)
            if (PassChecker.STATUS_NOSESSION.equals(r.status) || PassChecker.STATUS_AUTH.equals(r.status)) {
                cancel(getApplicationContext());
                return Result.success();
            }
            // 다른 확인이 이미 돌고 있으면(busy) 다음 주기에 다시 본다
            if (PassChecker.STATUS_BUSY.equals(r.status)) return Result.success();
            return r.ok() ? Result.success() : Result.retry();
        } catch (Throwable t) {
            return Result.retry();
        }
    }

    static void schedule(Context c) {
        Constraints cons = new Constraints.Builder()
                .setRequiredNetworkType(NetworkType.CONNECTED)
                .build();
        PeriodicWorkRequest req = new PeriodicWorkRequest.Builder(PassWorker.class, 15, TimeUnit.MINUTES)
                .setConstraints(cons)
                .setBackoffCriteria(BackoffPolicy.LINEAR, 5, TimeUnit.MINUTES)
                .build();
        WorkManager.getInstance(c).enqueueUniquePeriodicWork(PERIODIC, ExistingPeriodicWorkPolicy.UPDATE, req);
    }

    static void cancel(Context c) {
        WorkManager.getInstance(c).cancelUniqueWork(PERIODIC);
        WorkManager.getInstance(c).cancelUniqueWork(ONCE);
    }

    /** 앱을 열 때 · '지금 확인' 을 누를 때 바로 한 번 */
    static void runNow(Context c) {
        Constraints cons = new Constraints.Builder()
                .setRequiredNetworkType(NetworkType.CONNECTED)
                .build();
        OneTimeWorkRequest req = new OneTimeWorkRequest.Builder(PassWorker.class)
                .setConstraints(cons)
                .build();
        WorkManager.getInstance(c).enqueueUniqueWork(ONCE, ExistingWorkPolicy.REPLACE, req);
    }
}
