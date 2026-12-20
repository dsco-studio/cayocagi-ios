"""App Store Connect API ile surum hazirligi (INCELEMEYE GONDERMEZ).
python3 asc.py durum            -> surumler, derlemeler, onizleme setleri
python3 asc.py hazirla 2.0.1    -> surumu olustur/bul, "Neler var" metinleri, en yeni gecerli derlemeyi bagla, onizleme videolarini degistir
Ortam: KEY_ID, ISSUER_ID, P8 (anahtar metni)"""
import os, sys, time, json, hashlib
import jwt, requests

BUNDLE = "com.dsco.cayocagi"
API = "https://api.appstoreconnect.apple.com"
BAD_BUILDS = {"9", "10"}    # 10: FB cerceveleri gomulmemis, acilista cokuyor

WHATS_NEW = {
    "tr": "Performans iyileştirmeleri ve küçük düzeltmeler. Çayın tadını çıkar!",
    "en": "Performance improvements and minor fixes. Enjoy your tea!",
    "de": "Leistungsverbesserungen und kleinere Fehlerbehebungen. Genieß deinen Tee!",
    "az": "Performans təkmilləşdirmələri və kiçik düzəlişlər. Çayın dadını çıxar!",
}
VIDEO = {"tr": "onizleme/tr.mp4"}   # diger diller -> en.mp4
HERE = os.path.dirname(os.path.abspath(__file__))


def tok():
    now = int(time.time())
    return jwt.encode({"iss": os.environ["ISSUER_ID"], "iat": now, "exp": now + 1100, "aud": "appstoreconnect-v1"},
                      os.environ["P8"], algorithm="ES256", headers={"kid": os.environ["KEY_ID"], "typ": "JWT"})


S = requests.Session()


def call(method, path, body=None, params=None, ok=(200, 201, 204)):
    S.headers.update({"Authorization": "Bearer " + tok()})
    r = S.request(method, path if path.startswith("http") else API + path, json=body, params=params)
    if r.status_code not in ok:
        print("HATA", method, path, r.status_code, r.text[:1500]); sys.exit(1)
    return r.json() if r.text else {}


def lang(locale):
    return locale.split("-")[0].lower()


def main():
    mode = sys.argv[1]
    app = call("GET", "/v1/apps", params={"filter[bundleId]": BUNDLE})["data"][0]
    aid = app["id"]; print("uygulama", aid, app["attributes"]["name"])
    vers = call("GET", f"/v1/apps/{aid}/appStoreVersions", params={"filter[platform]": "IOS", "limit": 5})["data"]
    for v in vers:
        print("surum", v["attributes"]["versionString"], v["attributes"]["appStoreState"], v["id"])
    blds = call("GET", "/v1/builds", params={"filter[app]": aid, "sort": "-uploadedDate", "limit": 8,
                                            "include": "preReleaseVersion"})
    pre = {p["id"]: p["attributes"]["version"] for p in blds.get("included", []) if p["type"] == "preReleaseVersions"}
    builds = []
    for b in blds["data"]:
        pv = pre.get(b["relationships"]["preReleaseVersion"]["data"]["id"], "?")
        a = b["attributes"]
        print("derleme", pv, a["version"], a["processingState"], a.get("expired"), b["id"])
        builds.append((pv, a["version"], a["processingState"], b["id"]))
    if mode == "durum":
        for v in vers[:1]:
            for L in call("GET", f"/v1/appStoreVersions/{v['id']}/appStoreVersionLocalizations")["data"]:
                for st in call("GET", f"/v1/appStoreVersionLocalizations/{L['id']}/appPreviewSets")["data"]:
                    for p in call("GET", f"/v1/appPreviewSets/{st['id']}/appPreviews")["data"]:
                        print("onizleme", v["attributes"]["versionString"], L["attributes"]["locale"], st["attributes"]["previewType"],
                              p["attributes"].get("assetDeliveryState"), p["attributes"].get("fileName"))
        return
    want = sys.argv[2]
    v = next((x for x in vers if x["attributes"]["versionString"] == want), None)
    if v is None:
        v = call("POST", "/v1/appStoreVersions", {"data": {"type": "appStoreVersions",
              "attributes": {"platform": "IOS", "versionString": want},
              "relationships": {"app": {"data": {"type": "apps", "id": aid}}}}})["data"]
        print("surum olusturuldu", want)
    vid = v["id"]
    state = v["attributes"]["appStoreState"]
    if state not in ("PREPARE_FOR_SUBMISSION", "DEVELOPER_REJECTED", "REJECTED", "METADATA_REJECTED"):
        print("surum duzenlenemez durumda:", state); return
    # derleme
    cand = [b for b in builds if b[0] == want and b[2] == "VALID" and b[1] not in BAD_BUILDS]
    if cand:
        best = max(cand, key=lambda b: int(b[1]))
        call("PATCH", f"/v1/appStoreVersions/{vid}/relationships/build", {"data": {"type": "builds", "id": best[3]}})
        print("derleme baglandi", best[0], best[1])
    else:
        print("UYARI: gecerli derleme yok (islenmemis olabilir)")
    # yerellestirmeler
    locs = call("GET", f"/v1/appStoreVersions/{vid}/appStoreVersionLocalizations")["data"]
    for L in locs:
        lc = L["attributes"]["locale"]; l2 = lang(lc)
        txt = WHATS_NEW.get(l2, WHATS_NEW["en"])
        call("PATCH", f"/v1/appStoreVersionLocalizations/{L['id']}", {"data": {"type": "appStoreVersionLocalizations",
             "id": L["id"], "attributes": {"whatsNew": txt}}})
        print("neler var", lc)
        # onizleme setleri
        sets = call("GET", f"/v1/appStoreVersionLocalizations/{L['id']}/appPreviewSets", params={"include": "appPreviews"})
        have = {s["attributes"]["previewType"]: s for s in sets["data"]}
        print("  setler", {k: len(s["relationships"]["appPreviews"]["data"]) for k, s in have.items()})
        types = [k for k, s in have.items() if s["relationships"]["appPreviews"]["data"]] or ["IPHONE_67"]
        path = os.path.join(HERE, VIDEO.get(l2, "onizleme/en.mp4"))
        data = open(path, "rb").read()
        for t in types:
            s = have.get(t)
            if s is None:
                s = call("POST", "/v1/appPreviewSets", {"data": {"type": "appPreviewSets", "attributes": {"previewType": t},
                         "relationships": {"appStoreVersionLocalization": {"data": {"type": "appStoreVersionLocalizations", "id": L["id"]}}}}})["data"]
                s["relationships"] = {"appPreviews": {"data": []}}
            for p in s["relationships"]["appPreviews"]["data"]:
                call("DELETE", f"/v1/appPreviews/{p['id']}")
                print("  eski video silindi", t)
            pv = call("POST", "/v1/appPreviews", {"data": {"type": "appPreviews",
                      "attributes": {"fileName": os.path.basename(path), "fileSize": len(data), "mimeType": "video/mp4",
                                     "previewFrameTimeCode": "00:00:03:00"},
                      "relationships": {"appPreviewSet": {"data": {"type": "appPreviewSets", "id": s["id"]}}}}})["data"]
            for op in pv["attributes"]["uploadOperations"]:
                hdr = {h["name"]: h["value"] for h in op.get("requestHeaders", [])}
                chunk = data[op["offset"]:op["offset"] + op["length"]]
                r = requests.request(op["method"], op["url"], headers=hdr, data=chunk)
                if r.status_code >= 300:
                    print("yukleme hatasi", r.status_code, r.text[:300]); sys.exit(1)
            call("PATCH", f"/v1/appPreviews/{pv['id']}", {"data": {"type": "appPreviews", "id": pv["id"],
                 "attributes": {"uploaded": True, "sourceFileChecksum": hashlib.md5(data).hexdigest()}}})
            print("  yeni video yuklendi", t, os.path.basename(path))
    print("TAMAM (incelemeye gonderilmedi)")


main()
