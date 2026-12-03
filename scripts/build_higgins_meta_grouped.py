#!/usr/bin/env python3
import json, sys, time, requests
from pathlib import Path
sys.path.insert(0, "/Users/mitchellclarke/.openclaw/workspaces/c-team/scripts")
from meta_api import act_digits, load_token
from chunked_video_upload import upload_chunked_video

ACT = act_digits("1141826954733524")
PAGE_ID = "338073153295599"
URL = "https://higginshauling.com/"
G = "https://graph.facebook.com/v23.0"
ROOT = Path("/Users/mitchellclarke/.openclaw/workspaces/c-team/launches/higgins-bfcm-2026")
HOME_AS, CONTR_AS = "120255586760700416", "120255586761980416"
OLD_ADS = ["120255586761770416", "120255586762330416"]
tok = load_token()
H = {"Authorization": "Bearer " + tok}

HOME_TXT = ["Getting your home ready for holiday guests? Clear out the garage, basement, or renovation debris with ease. Rent a 10, 15, 20, or 30-yard roll-off dumpster from Higgins Hauling and take $25 off with code SMALLBIZ25. Valid for bookings placed between November 25 and November 30 only.",
"Holiday cleanouts just got much easier for Central New Jersey homeowners. Book your roll-off dumpster online and save $25 with coupon code SMALLBIZ25 through November 30. We deliver dependable, prompt service across Monmouth, Ocean, Mercer, and Middlesex Counties.",
"Do not let clutter take over your holiday season. Whether clearing attic storage or finishing a fall home remodel, Higgins Hauling has the right roll-off container for your project. Use promo code SMALLBIZ25 at checkout to save $25 on your dumpster booking between Nov 25 and Nov 30.",
"Tackle that big home cleanout project before the holidays arrive. Our roll-off dumpsters come with seven days included and clear, published tonnage allowances. Save $25 on your rental when you book between November 25 and November 30 using promo code SMALLBIZ25.",
"Planning a major pre-holiday cleanout? Higgins Hauling offers upfront rates starting at $425 with weight allowances and seven full rental days included. Reserve your container online from our Freehold yard, apply coupon code SMALLBIZ25 at checkout, and take $25 off through November 30."]
HOME_HL = ["Save $25 With Code SMALLBIZ25","Holiday Home Cleanout Dumpsters","$25 Off Dumpster Rentals in NJ","10 to 30 Yard Roll-Off Rentals","Upfront Rates From $425"]
HOME_DS = ["Use code SMALLBIZ25 by Nov 30"]
CON_TXT = ["Keep your residential remodeling and roofing jobs running smoothly without debris pileups. Rent a heavy-duty 20 or 30-yard roll-off container from Higgins Hauling and save $25 with promo code SMALLBIZ25. Offer valid for bookings placed November 25 through November 30.",
"Contractors across Central New Jersey rely on Higgins Hauling for transparent pricing and on-time container delivery. Take $25 off your next roll-off rental with code SMALLBIZ25 when you book between November 25 and 30.",
"When you have deadlines to hit, you need dependable waste hauling on your job site. Higgins Hauling provides 10, 15, 20, and 30-yard roll-off containers with generous tonnage allowances and clear pricing. Book online using code SMALLBIZ25 to save $25 on your rental between Nov 25 and Nov 30.",
"Stop dealing with national brokers who add surprise fees. Higgins Hauling operates directly out of Freehold with published rate cards and seven-day rental terms. Use coupon code SMALLBIZ25 at checkout to receive $25 off any dumpster booked between November 25 and 30.",
"Managing a kitchen gut, roof tear-off, or light demolition project? Higgins Hauling delivers 20 and 30-yard roll-off containers capable of handling heavy construction debris. Schedule your drop online, apply code SMALLBIZ25 to save $25 through November 30, and keep your crew moving forward."]
CON_HL = ["Save $25 With Promo SMALLBIZ25","Contractor Roll-Off Dumpsters","20 & 30 Yard Job Site Bins","Keep Your Job Site on Schedule","Central NJ Contractor Hauling"]
CON_DS = ["Code SMALLBIZ25 valid Nov 25-30"]
COPY = {"home": (HOME_TXT, HOME_HL, HOME_DS, HOME_AS), "con": (CON_TXT, CON_HL, CON_DS, CONTR_AS)}

def post(path, payload):
    for i in range(4):
        r = requests.post(G + "/" + path, headers=H, json=payload, timeout=120).json()
        if "error" in r:
            if r["error"].get("code") in (17, 4, 32): time.sleep(60); continue
            raise SystemExit("API error on %s: %s" % (path, r))
        time.sleep(1); return r
    raise SystemExit("rate limit")

def img_hash(p):
    with open(p, "rb") as f:
        r = requests.post(G + "/act_%s/adimages" % ACT, data={"access_token": tok}, files={"filename": (Path(p).name, f, "image/png")}, timeout=120).json()
    return list(r["images"].values())[0]["hash"]

def thumb(vid):
    for _ in range(60):
        r = requests.get(G + "/" + vid, headers=H, params={"fields": "status,picture"}, timeout=60).json()
        if (r.get("status") or {}).get("video_status") == "ready" and r.get("picture"): return r["picture"]
        time.sleep(8)
    raise SystemExit("thumb not ready " + vid)

SLOT_RULES = {
 "vertical": {"publisher_platforms": ["facebook","instagram","messenger"], "facebook_positions": ["story","facebook_reels"], "instagram_positions": ["story","reels"], "messenger_positions": ["story"]},
 "portrait": {"publisher_platforms": ["facebook","instagram"], "facebook_positions": ["feed"], "instagram_positions": ["stream","explore"]},
}
def horiz(kind):
    if kind == "image": return {"publisher_platforms": ["facebook"], "facebook_positions": ["right_hand_column","search"]}
    return {"publisher_platforms": ["facebook"], "facebook_positions": ["instream_video","video_feeds"]}

def make_creative(name, kind, assets, copy_key, cta):
    texts, hls, ds, _ = COPY[copy_key]
    slots = [s for s in ("vertical","portrait","horizontal","square") if s in assets]
    lab = lambda pre, s: pre + "_" + s
    rules = []
    prio = 1
    for s in slots:
        if s == "square": continue
        spec = SLOT_RULES[s] if s != "horizontal" else horiz(kind)
        rules.append((prio, s, spec)); prio += 1
    rules.append((prio, "square", {}))
    afs = {"optimization_type": "PLACEMENT",
        "bodies": [{"text": t, "adlabels": [{"name": "body_" + s} for s in slots]} for t in texts],
        "titles": [{"text": t, "adlabels": [{"name": "title_" + s} for s in slots]} for t in hls],
        "descriptions": [{"text": t, "adlabels": [{"name": "desc_" + s} for s in slots]} for t in ds],
        "link_urls": [{"website_url": URL, "adlabels": [{"name": "link_" + s} for s in slots]}],
        "call_to_action_types": [cta],
        "ad_formats": ["SINGLE_IMAGE" if kind == "image" else "SINGLE_VIDEO"],
        "asset_customization_rules": []}
    if kind == "image":
        afs["images"] = [{"hash": assets[s], "adlabels": [{"name": "img_" + s}]} for s in slots]
    else:
        afs["videos"] = [{"video_id": assets[s][0], "thumbnail_url": assets[s][1], "adlabels": [{"name": "vid_" + s}]} for s in slots]
    key = "image_label" if kind == "image" else "video_label"
    pre = "img_" if kind == "image" else "vid_"
    for prio, s, spec in rules:
        afs["asset_customization_rules"].append({"priority": prio, key: {"name": pre + s}, "body_label": {"name": "body_" + s}, "title_label": {"name": "title_" + s}, "description_label": {"name": "desc_" + s}, "link_url_label": {"name": "link_" + s}, "customization_spec": spec})
    payload = {"name": name, "object_story_spec": {"page_id": PAGE_ID, "instagram_user_id": "17841405873222514"}, "asset_feed_spec": afs}
    return post("act_%s/adcreatives" % ACT, payload)["id"]

IMG_THEMES = [("contractors","Contractor Job Sites — Graphic","con"),("needdump","Need A Dumpster — Graphic","home"),("needfast","Need It Fast — Graphic","home"),("nj","Central NJ — Graphic","home"),("ontime","On Time — Graphic","home")]
V = ROOT / "videos"
def vf(prefix): return sorted(V.glob(prefix))
VID_GROUPS = [
 ("Video 2 Residential 15s — Video","home",{"horizontal":"HH_D_Video_2_Residential_Focus_15s_in_1_91x1*","square":"HH_D_Video_2_Residential_Focus_15s_in_1x1*","vertical":"HH_D_Video_2_Residential_Focus_15s_in_9x16*"}),
 ("Video 3 Residential 6s — Video","home",{"horizontal":"HH_D_Video_3_Residential_Focus_6s_in_1_91x1*","square":"HH_D_Video_3_Residential_Focus_6s_in_1x1*","vertical":"HH_D_Video_3_Residential_Focus_6sex_in_9x16*"}),
 ("Video 3 Commercial — Video","con",{"horizontal":"HH_D_Video_3_Commercial_Focus_1_91x1*","square":"HH_D_Video_3_Commercial_Focus_1x1*","vertical":"HH_D_Video_3_Commercial_Focus_9x16*"}),
 ("Video 2 Commercial — Video","con",{"horizontal":"Vid_2__Commercial_Focus_1_91x1*","square":"Vid_2__Commercial_Focus__1x1*","vertical":"Vid_2__Commercial_Focus__9x16*"}),
 ("Video 1 Residential 30s — Video","home",{"single":"HH_D_Video_1_Residential_Focus_30sec*"}),
 ("Commercial Focus HO — Video","con",{"single":"HH_D_Commercial_Focus_HO_New_outro*"}),
]
SIZE = {"1.91x1":"horizontal","1x1":"square","4x5":"portrait","9x16":"vertical"}
out = {"ads": []}
EXISTING_NAMES = set()
for _as in (HOME_AS, CONTR_AS):
    _r = requests.get(G + "/" + _as + "/ads", headers=H, params={"fields": "name", "limit": 100}, timeout=60).json()
    for _a in _r.get("data", []): EXISTING_NAMES.add(_a["name"])
print("existing:", sorted(EXISTING_NAMES), flush=True)
def cta_try(name, kind, assets, key, adset):
    if name in EXISTING_NAMES:
        print('SKIP existing', name, flush=True); return None, None
    for cta in ("ORDER_NOW", "SHOP_NOW"):
        try:
            cid = make_creative(name, kind, assets, key, cta)
            add_ad(name, cid, adset)
            return cid, cta
        except SystemExit as e:
            if cta == "SHOP_NOW": raise
            print("CTA", cta, "rejected, trying SHOP_NOW:", str(e)[:200], flush=True)

def add_ad(name, creative_id, adset):
    r = post("act_%s/ads" % ACT, {"name": name, "adset_id": adset, "creative": {"creative_id": creative_id}, "status": "ACTIVE"})
    print("AD", name, r["id"], flush=True); out["ads"].append({"name": name, "id": r["id"], "adset": adset})

for theme, name, key in IMG_THEMES:
    if 'Higgins BFCM — ' + name in EXISTING_NAMES:
        print('SKIP existing', name, flush=True); continue
    assets = {}
    for sz, slot in SIZE.items():
        assets[slot] = img_hash(str(ROOT / "creatives/all" / ("%s_%s_promo.png" % (theme, sz))))
    cta_try("Higgins BFCM — " + name, "image", assets, key, COPY[key][3])

for name, key, files in VID_GROUPS:
    if 'Higgins BFCM — ' + name in EXISTING_NAMES:
        print('SKIP existing', name, flush=True); continue
    vids = {}
    if "single" in files:
        p = vf(files["single"])[0]
        vids["vertical"] = None
        vid = upload_chunked_video("act_%s" % ACT, str(p), p.stem[:60])
        vids = {"square": (vid, None)}
        slot_note = "stand-alone"
    else:
        for slot, pat in files.items():
            p = vf(pat)[0]
            vid = upload_chunked_video("act_%s" % ACT, str(p), p.stem[:60])
            vids[slot] = (vid, None)
    vids = {s: (v[0], thumb(v[0])) for s, v in vids.items()}
    cta_try("Higgins BFCM — " + name, "video", vids, key, COPY[key][3])

(ROOT / "meta_result_grouped.json").write_text(json.dumps(out, indent=2))
print("DONE", len(out["ads"]), "ads", flush=True)
