# cayocagi-ios
Çay Ocağı iOS derleme deposu (GİZLİ). Unity'den çıkan Xcode projesi `xcode/NN_ad.tgz.part-NN` (90 MB'lık parçalar,
4 paket: 01_source, 02_il2cpp, 03_frameworks, 04_rest) olarak buraya konur; `main`'e gönderilince GitHub Actions
(bulut Mac) birleştirir, derler, imzalar ve TestFlight'a yükler.
Yeni derleme: Unity'de "Çay Ocağı/iOS Xcode projesi üret" → `xcode/` içindeki eski parçaları sil → Claude `bash paketle.sh` çalıştırır
→ git add/commit/push.
