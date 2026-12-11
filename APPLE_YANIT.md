# Apple App Review yanıtı — Guideline 2.1 Information Needed (11 Ara 2026)
Gönderim: 4a57d6cd-dac5-496b-9d21-8d1b8b801bee · iOS 1.0 (4) + IAP Remove Ads
Ekran kaydı: ad-hoc IPA (Actions artifact "CayOcagi-adhoc-ipa") → iPhone'a kur → iOS ekran kaydı → yanıta ekle.

## Yanıt metni (İngilizce, App Review'a ve App Review Information > Notes'a)
1. Screen recording: attached (recorded on iPhone, latest iOS). It starts with launching the app, shows the home screen, playing several levels (pouring tea between glasses, hint, undo), the Tea of the Day puzzle, the collection screen, Settings, and the "Remove Ads" in-app purchase flow (Settings > "Reklamları kaldır"), plus "Restore purchases".

2. Purpose and audience: Çay Ocağı is a casual, offline glass-sorting puzzle game themed on Turkish tea culture. The player taps a glass and then another to pour; the goal is to fill every glass with a single kind of tea. It is a relaxing brain game for a general audience (age rating 4+), aimed at casual puzzle players of all ages. It offers 150 levels, a daily puzzle, an endless Master mode, a collection to decorate the tea stall, and achievements.

3. Setup and access: No account, login or setup is required. Launch the app and tap "Oyna" (Play) on the home screen to start the next level. "Günün Çayı" (Tea of the Day) opens the daily puzzle, "Koleksiyon" opens the collection, the gear icon opens Settings. The game language can be changed in Settings > "Dil" (Turkish, English, German, Azerbaijani). No sample files or credentials are needed.

4. External services: Google AdMob (Google Mobile Ads SDK) for interstitial and optional rewarded ads, with Google UMP for consent (GDPR) and Apple's App Tracking Transparency prompt; Apple StoreKit for the in-app purchase; Apple Game Center for leaderboards (optional); iCloud key-value storage to back up progress; local notifications for an optional daily reminder. No login, data provider, payment processor (other than Apple) or AI services are used.

5. Regional differences: The app functions identically in all regions. The only difference is the ad consent message shown in the EEA/UK/Switzerland as required by law. The app is not offered in mainland China.

6. Regulated industry / third-party material: Not applicable. All artwork, music and content are original and owned by the developer (D&S Co.).

7. In-App Purchase: One non-consumable product, "Remove Ads" (com.dsco.cayocagi.noads). It permanently removes the interstitial ads shown between levels. Optional rewarded ads remain available if the user chooses to watch them for in-game sugar cubes. It can be purchased in Settings > "Reklamları kaldır" or from the offer shown after an ad, and restored in Settings > "Alımları geri yükle".
