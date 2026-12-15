# GNS 진도표 — 릴리스에서 난독화하지 않는다 (minifyEnabled false).
# 혹시 켜더라도 JS 다리 메서드 이름은 남겨야 한다.
-keepclassmembers class kr.gnsacademy.student.MainActivity$Bridge {
    public *;
}
-keepattributes JavascriptInterface
