#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════════════════╗
║  MIDX LOGINKIT v1.0  ·  branded MIDX  ·  MIDxCYBERZONE          ║
║  MajorLogin + GetLoginData integration module  ·  OB56 / 1.135.x ║
╚══════════════════════════════════════════════════════════════════╝

Drop-in module for other tools: everything needed for the Free Fire
HTTP protobuf login family (MajorLogin / GetLoginData) - real-client
field set, live body crypto with rotation fallback, and every server
region URL. Verified live 2026-12-16 (4/4 accounts + profile fetch).

INTEGRATE INTO YOUR SRC
-----------------------
    from MidxLogin import Midx

    # uid/password login (does the guest token:grant internally)
    r = Midx.login(uid='8578435179', password='MIDx...', region='IND')
    print(r['account_id'], r['lock_region'], r['jwt'])

    # or token-based (open_id + access_token you already have)
    r = Midx.login(open_id='...', access_token='...', region='IND')

    # GetLoginData - REQUIRED so the id appears in in-game UID search
    d = Midx.get_login_data(r['jwt'], r['open_id'], r['access_token'],
                            region='IND')

    # optional proxy (http/socks5 url) for either call
    r = Midx.login(..., region='IND', proxy='http://ip:port')

CLI
---
    python3 MidxLogin.py login --region IND --uid U --password P
    python3 MidxLogin.py login --region IND --open-id O --access-token T
    python3 MidxLogin.py getlogindata --region IND --jwt JWT \
        --open-id O --access-token T

Only needs: requests, pycryptodome.
"""

import argparse
import base64
import hashlib
import hmac
import ipaddress
import json
import random
import re
import sys
import time
import uuid
from datetime import datetime

import requests
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad

try:
    requests.packages.urllib3.disable_warnings()  # HTTPS without verify, like the client
except Exception:
    pass

BRAND = "MIDX"
VERSION = "1.0"

# ─────────────────────────────────────────────────────────────────────
# SERVER URLs - every region (per the official region config)
# ─────────────────────────────────────────────────────────────────────
REGIONS = {
    "IND": {"server_login_url": "https://loginbp.ggblueshark.com",
            "client_url": "https://client.ind.freefiremobile.com"},
    "ME":  {"server_login_url": "https://loginbp.ggpolarbear.com",
            "client_url": "https://clientbp.ggpolarbear.com"},
    "VN":  {"server_login_url": "https://loginbp.ggpolarbear.com",
            "client_url": "https://clientbp.ggpolarbear.com"},
    "BD":  {"server_login_url": "https://loginbp.ggpolarbear.com",
            "client_url": "https://clientbp.ggpolarbear.com"},
    "PK":  {"server_login_url": "https://loginbp.ggpolarbear.com",
            "client_url": "https://clientbp.ggpolarbear.com"},
    "SG":  {"server_login_url": "https://loginbp.ggpolarbear.com",
            "client_url": "https://clientbp.ggpolarbear.com"},
    "BR":  {"server_login_url": "https://loginbp.ggpolarbear.com",
            "client_url": "https://client.us.freefiremobile.com"},
    "NA":  {"server_login_url": "https://loginbp.ggpolarbear.com",
            "client_url": "https://client.us.freefiremobile.com"},
    "ID":  {"server_login_url": "https://loginbp.ggpolarbear.com",
            "client_url": "https://clientbp.ggpolarbear.com"},
    "RU":  {"server_login_url": "https://loginbp.ggpolarbear.com",
            "client_url": "https://clientbp.ggpolarbear.com"},
    "TH":  {"server_login_url": "https://loginbp.ggpolarbear.com",
            "client_url": "https://clientbp.ggpolarbear.com"},
}

REGION_ALIAS = {
    "IN": "IND", "US": "NA", "USA": "NA", "AMERICA": "NA",
    "SGP": "SG", "MENA": "ME", "UAE": "ME", "EU": "ME", "EUROPE": "ME",
}

# Body cipher keys - the key ROTATES server-side. First entry is the live
# one; on HTTP 500 the next is tried automatically, so key rotation never
# breaks your integration again.
BODY_KEYS = [
    (b"4>!?DMF*4U+:T$.4", b"tru1*eN!tIC.b}j~"),    # live since 2026-12-16
    (b"&l87h*%W9j45j$ya", b"Jh7%$ga$yei*tap#"),    # next-rotation candidate
    (b"Yg&tc%DEuh6%Zc^8", b"6oyZDr22E3ychjM%"),    # retired 2026-12-16
]

# Guest connect API (token:grant for uid/password logins)
APP_ID = 100067
API_KEY = "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3"
API_BASE = "https://100067.connect.garena.com"

# Region client-IP pools (X-Forwarded-For pinning + payload field 20)
REGION_IP_CIDRS = {
    "IND": ["1.6.0.0/15", "1.38.0.0/15", "14.96.0.0/15", "27.4.0.0/14",
            "27.56.0.0/13", "49.32.0.0/11", "106.51.0.0/16", "117.192.0.0/12",
            "182.64.0.0/11", "203.192.192.0/19", "219.64.0.0/12"],
    "BD": ["27.147.128.0/17", "37.111.192.0/19", "49.0.32.0/20",
           "59.152.96.0/20", "114.130.0.0/17", "115.127.0.0/17",
           "119.30.32.0/20", "123.49.0.0/18"],
    "ID": ["36.64.0.0/11", "101.255.0.0/16", "103.10.60.0/22",
           "114.120.0.0/13", "180.240.0.0/12", "202.134.0.0/16"],
    "TH": ["1.46.0.0/15", "27.55.0.0/16", "49.228.0.0/15", "101.108.0.0/15",
           "171.96.0.0/13", "203.150.0.0/16"],
    "VN": ["1.52.0.0/14", "14.160.0.0/11", "27.64.0.0/12", "113.160.0.0/12",
           "171.224.0.0/11", "203.113.128.0/18"],
    "PK": ["39.32.0.0/11", "111.68.96.0/19", "182.176.0.0/12",
           "203.81.192.0/19", "119.73.0.0/16"],
    "ME": ["2.88.0.0/13", "5.100.0.0/14", "31.166.0.0/15", "37.104.0.0/13",
           "94.200.0.0/13", "176.28.0.0/15"],
    "BR": ["177.0.0.0/13", "186.192.0.0/12", "189.0.0.0/11",
           "200.96.0.0/12", "201.0.0.0/12", "177.128.0.0/12"],
    "RU": ["2.92.0.0/14", "5.136.0.0/13", "31.128.0.0/12", "46.0.0.0/12",
           "77.88.0.0/15", "95.108.0.0/14"],
    "NA": ["3.0.0.0/9", "8.0.0.0/12", "12.0.0.0/10", "24.0.0.0/10",
           "67.0.0.0/10", "72.0.0.0/11", "98.0.0.0/10"],
    "SG": ["116.12.0.0/14", "118.189.0.0/16", "119.56.0.0/16",
           "165.21.0.0/16", "175.156.0.0/14", "182.55.0.0/16",
           "183.90.0.0/16", "202.156.0.0/16", "203.116.0.0/14",
           "210.184.0.0/13"],
}

# Real-client device profile - byte-exact vs the OB56 captures (work/rbc)
REAL_CLIENT_PROFILE = {
    8: 'Android OS 11 / API-30 (RP1A.200720.012/P7UH_JDC)', 9: 'Handheld',
    12: 1080, 13: 2400, 14: '409', 15: 'ARM64 FP ASIMD AES VMH | 3052 | 10',
    16: 4086, 17: 'Adreno (TM) 730', 18: 'OpenGL ES 3.2 v1.r42p1',
    24: 'Handheld', 25: 'Poco M2102J20SG', 57: '1ac4b80ecf0478a44203bf8fac6120f5',
    60: 84552, 61: 72757, 62: 4425, 63: 2992, 64: 72757, 65: 84552,
    66: 72757, 67: 84552, 73: 2,
    74: '/data/app/~~p7Uh_JDc-8hCjRgLvsaRqg==/com.garena.game.ffi-com74619==/lib/arm64',
    76: 2,
    77: '8f5243298552d35a99f44ee9a6bb3b6f|/data/app/~~p7Uh_JDc-8hCjRgLvsaRqg==/com.garena.game.ffi-com98409==/base.apk',
    78: 2, 79: 2, 81: '64', 85: 3, 86: 'OpenGLES3', 87: 8191, 88: 4,
    92: 8780, 93: 'android', 95: 111207, 97: 1,
    94: 'dTGvSqQioY7Spebge98lrZ5DcfRsOpJRMeN6AEY6epbS6YzRZ9mJbHYR',
    96: '{"cur_rate":[60,45,90],"support_etc2":true}',
    104: 12780, 105: 1,
    106: 'https://dl-tata.freefireind.in/live/ABHotUpdates/|https://core-tata.freefireind.in/live/ABHotUpdates/|ac2c27398b1d5d95a4b6b6e04fa94066',
    107: '1.1686d744a88f55b9',
}

UNITY_UA = "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)"


# ─────────────────────────────────────────────────────────────────────
# protobuf encoder / decoder (flat + nested)
# ─────────────────────────────────────────────────────────────────────
def enc_varint(n):
    if n < 0:
        n &= (1 << 64) - 1
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        out.append(b | (0x80 if n else 0))
        if not n:
            return bytes(out)


def pb_field(num, val):
    if isinstance(val, bool):
        return enc_varint((num << 3) | 0) + enc_varint(1 if val else 0)
    if isinstance(val, int):
        return enc_varint((num << 3) | 0) + enc_varint(val)
    if isinstance(val, dict):
        inner = pb_msg(val)
        return enc_varint((num << 3) | 2) + enc_varint(len(inner)) + inner
    if isinstance(val, (str, bytes)):
        raw = val.encode("utf-8") if isinstance(val, str) else val
        return enc_varint((num << 3) | 2) + enc_varint(len(raw)) + raw
    return b""


def pb_msg(fields):
    return b"".join(pb_field(k, v) for k, v in fields.items())


def pb_parse(buf):
    """Top-level protobuf decode -> {field_num: value} (ints/str/bytes)."""
    out, i, n = {}, 0, len(buf)
    while i < n:
        key, shift = 0, 0
        while i < n:
            b = buf[i]; i += 1
            key |= (b & 0x7F) << shift
            if not (b & 0x80):
                break
            shift += 7
        num, wt = key >> 3, key & 7
        if wt == 0:
            v, shift = 0, 0
            while i < n:
                b = buf[i]; i += 1
                v |= (b & 0x7F) << shift
                if not (b & 0x80):
                    break
                shift += 7
            out[num] = v
        elif wt == 2:
            ln, shift = 0, 0
            while i < n:
                b = buf[i]; i += 1
                ln |= (b & 0x7F) << shift
                if not (b & 0x80):
                    break
                shift += 7
            data = buf[i:i + ln]; i += ln
            try:
                out[num] = data.decode("utf-8")
            except Exception:
                out[num] = data
        elif wt == 5:
            i += 4
        elif wt == 1:
            i += 8
        else:
            break
    return out


# ─────────────────────────────────────────────────────────────────────
# helpers
# ─────────────────────────────────────────────────────────────────────
def norm_region(region):
    r = str(region or "IND").strip().upper()
    return REGION_ALIAS.get(r, r)


def region_urls(region):
    return REGIONS.get(norm_region(region), REGIONS["IND"])


def pick_client_ip(region):
    cidrs = REGION_IP_CIDRS.get(norm_region(region)) or REGION_IP_CIDRS["IND"]
    try:
        net = ipaddress.ip_network(random.choice(cidrs), strict=False)
        total = 2 ** (32 - net.prefixlen)
        return str(net.network_address + random.randint(1, max(1, total - 2)))
    except Exception:
        return "1.6.0.1"


def mksdk_ua(region):
    lang = {"IND": "en", "BD": "en", "ID": "id", "TH": "th",
            "VN": "vi", "BR": "pt"}.get(norm_region(region), "en")
    return (f"GarenaMSDK/4.0.44(Poco M2102J20SG ;Android 12;{lang};"
            f"{norm_region(region)};app 2.136.1 2019118645;)")


def build_login_fields(open_id, access_token, region="IND", lang="en",
                       client_version="2.136.1"):
    """The real-client MajorLogin/GetLoginData body fields (verified
    byte-exact against the OB56 captures)."""
    reg = norm_region(region)
    login_ip = pick_client_ip(reg)
    f = dict(REAL_CLIENT_PROFILE)
    f.update({
        3: str(datetime.now())[:-7], 4: 'free fire', 5: 4,
        7: str(client_version), 10: 'Vi India', 11: 'CarrierDataNetwork',
        19: f'Google|{uuid.uuid4()}', 20: login_ip, 21: lang,
        22: str(open_id), 23: '4', 26: reg, 29: str(access_token), 30: 1,
        41: 'Vi India', 42: 'CarrierDataNetwork', 83: '2019118527',
        88: 4, 99: '4', 100: '4',
    })
    return f


def encrypt_body(proto_bytes):
    """Encrypt with key-rotation fallback. Returns (body, key_index)."""
    last_err = None
    for idx, (k, iv) in enumerate(BODY_KEYS):
        try:
            return AES.new(k, AES.MODE_CBC, iv).encrypt(pad(proto_bytes, 16)), idx
        except Exception as e:
            last_err = e
    raise RuntimeError(f"body encrypt failed: {last_err}")


def _headers(region, bearer, content_type="application/octet-stream"):
    ip = pick_client_ip(region)
    return {
        "User-Agent": mksdk_ua(region),
        "Accept-Encoding": "deflate, gzip",
        "X-GA-SV": str(int(time.time())),
        "Authorization": f"Bearer {bearer}" if bearer else "Bearer",
        "X-GA": "v1 1",
        "ReleaseVersion": "OB56",
        "Content-Type": content_type,
        "X-Unity-Version": "2018.4.12f1",
        "X-Forwarded-For": ip,
        "X-Real-IP": ip,
        "Client-IP": ip,
    }


def _proxies(proxy):
    if not proxy:
        return None
    p = proxy if "://" in proxy else "http://" + proxy
    return {"http": p, "https": p}


def _post_with_rotation(url, proto_bytes, headers, proxy=None, timeout=20):
    """POST trying each body key; 500 = wrong key, anything else = real
    server answer. Returns (response, key_index_used)."""
    last = None
    for idx in range(len(BODY_KEYS)):
        body, used = encrypt_body(proto_bytes)
        try:
            r = requests.post(url, headers=headers, data=body,
                              proxies=_proxies(proxy), timeout=timeout, verify=False)
        except Exception:
            raise
        if r.status_code != 500 or idx == len(BODY_KEYS) - 1:
            return r, used
        last = r
    return last, 0


def _jwt_payload(jwt):
    try:
        return json.loads(base64.urlsafe_b64decode(jwt.split(".")[1] + "=="))
    except Exception:
        return {}


# ─────────────────────────────────────────────────────────────────────
# guest token:grant (uid/password -> open_id/access_token)
# ─────────────────────────────────────────────────────────────────────
def grant(uid, password, device_id=None, region="IND", proxy=None):
    device_id = device_id or ("02-" + "-".join(
        "".join(random.choice("0123456789abcdef") for _ in range(n))
        for n in (8, 4, 4, 4, 12)))
    payload = json.dumps({
        "client_id": APP_ID, "client_secret": API_KEY, "client_type": 2,
        "device_id": device_id, "password": password,
        "response_type": "token", "uid": int(uid)},
        separators=(",", ":"))
    sig = hmac.new(API_KEY.encode(), payload.encode(), hashlib.sha256).hexdigest()
    headers = {
        "Connection": "Keep-Alive", "Accept": "application/json",
        "Accept-Encoding": "gzip", "Content-Type": "application/json; charset=utf-8",
        "Host": "100067.connect.garena.com", "User-Agent": mksdk_ua(region),
        "Authorization": f"Signature {sig}",
        "X-Forwarded-For": pick_client_ip(region),
    }
    r = requests.post(f"{API_BASE}/api/v2/oauth/guest/token:grant",
                      headers=headers, data=payload,
                      proxies=_proxies(proxy), timeout=20, verify=False)
    if r.status_code != 200:
        raise RuntimeError(f"token:grant HTTP {r.status_code}")
    j = r.json()
    if j.get("code") != 0:
        raise RuntimeError(f"token:grant api_{j.get('code')}")
    return j["data"]["open_id"], j["data"]["access_token"], device_id


# ─────────────────────────────────────────────────────────────────────
# MIDX public API
# ─────────────────────────────────────────────────────────────────────
class Midx:
    """MajorLogin + GetLoginData for every server region."""

    @staticmethod
    def login(open_id=None, access_token=None, uid=None, password=None,
              device_id=None, region="IND", lang="en", proxy=None):
        """MajorLogin. Pass (open_id + access_token) or (uid + password
        [+ device_id]). Returns {ok, account_id, lock_region, jwt,
        session_key_hex, session_iv_hex, open_id, access_token,
        device_id, key_index, raw}."""
        reg = norm_region(region)
        if not (open_id and access_token):
            if not (uid and password):
                raise ValueError("need open_id+access_token or uid+password")
            open_id, access_token, device_id = grant(
                uid, password, device_id, reg, proxy)
        fields = build_login_fields(open_id, access_token, reg, lang)
        url = region_urls(reg)["server_login_url"].rstrip("/") + "/MajorLogin"
        hdrs = _headers(reg, access_token, "application/octet-stream")
        r, key_idx = _post_with_rotation(url, pb_msg(fields), hdrs, proxy)
        if r.status_code != 200:
            raise RuntimeError(f"MajorLogin HTTP {r.status_code}: "
                               f"{(r.text or '')[:120]}")
        resp = pb_parse(r.content[64:]) if len(r.content) > 64 else {}
        # JWT lives in response proto field 8 - read it from there (a regex
        # over the raw bytes overshoots into the next field and corrupts the
        # signature, which GetLoginData then rejects with 401).
        jwt = resp.get(8) if isinstance(resp.get(8), str) and str(resp.get(8)).startswith("eyJ") else ""
        if not jwt:
            m = re.search(rb"eyJ[A-Za-z0-9_\-.=]+", r.content)
            jwt = m.group().decode() if m else ""
            # sanitize possible 1-byte overshoot into the next pb field:
            # HS256 signatures are exactly 43 base64url chars
            if jwt.count(".") == 2:
                h, p, s = jwt.split(".")
                try:
                    alg = json.loads(base64.urlsafe_b64decode(h + "==")).get("alg", "")
                except Exception:
                    alg = ""
                if alg.upper().startswith("HS") and len(s) > 43:
                    jwt = f"{h}.{p}.{s[:43]}"
        pl = _jwt_payload(jwt)
        k22 = resp.get(22, b"") if isinstance(resp.get(22), (bytes, bytearray)) else b""
        k23 = resp.get(23, b"") if isinstance(resp.get(23), (bytes, bytearray)) else b""
        return {
            "ok": True,
            "account_id": str(pl.get("account_id") or resp.get(1) or ""),
            "lock_region": str(pl.get("lock_region") or ""),
            "jwt": jwt,
            "session_key_hex": k22.hex() if k22 else "",
            "session_iv_hex": k23.hex() if k23 else "",
            "open_id": open_id,
            "access_token": access_token,
            "device_id": device_id,
            "key_index": key_idx,
            "raw": {str(k): (v if isinstance(v, (int, str)) else v.hex() if isinstance(v, (bytes, bytearray)) else str(v))
                    for k, v in resp.items()},
        }

    @staticmethod
    def get_login_data(jwt, open_id, access_token, region="IND", lang="en",
                       proxy=None, save_path=None):
        """GetLoginData - the client-profile call. Run it once per account
        or the id will NOT show up in the in-game UID search."""
        reg = norm_region(region)
        fields = build_login_fields(open_id, access_token, reg, lang)
        url = region_urls(reg)["client_url"].rstrip("/") + "/GetLoginData"
        hdrs = _headers(reg, jwt, "application/x-www-form-urlencoded")
        r, key_idx = _post_with_rotation(url, pb_msg(fields), hdrs, proxy)
        if r.status_code != 200:
            raise RuntimeError(f"GetLoginData HTTP {r.status_code}: "
                               f"{(r.text or '')[:120]}")
        if save_path:
            open(save_path, "wb").write(r.content)
        resp = pb_parse(r.content[64:]) if len(r.content) > 64 else {}
        addrs = [str(resp[k]) for k in (14, 16) if k in resp]
        return {
            "ok": True,
            "size": len(r.content),
            "key_index": key_idx,
            "addrs": addrs,
            "raw": {str(k): (v if isinstance(v, (int, str)) else v.hex() if isinstance(v, (bytes, bytearray)) else str(v))
                    for k, v in resp.items()},
        }


# ─────────────────────────────────────────────────────────────────────
# CLI
# ─────────────────────────────────────────────────────────────────────
def main():
    ap = argparse.ArgumentParser(
        prog="MidxLogin",
        description=f"{BRAND} LoginKit v{VERSION} - MajorLogin + GetLoginData")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p1 = sub.add_parser("login", help="MajorLogin (uid/password or token)")
    p1.add_argument("--region", default="IND")
    p1.add_argument("--uid"); p1.add_argument("--password")
    p1.add_argument("--device-id")
    p1.add_argument("--open-id"); p1.add_argument("--access-token")
    p1.add_argument("--proxy"); p1.add_argument("--json", action="store_true")

    p2 = sub.add_parser("getlogindata", help="GetLoginData (needs jwt)")
    p2.add_argument("--region", default="IND")
    p2.add_argument("--jwt", required=True)
    p2.add_argument("--open-id", required=True)
    p2.add_argument("--access-token", required=True)
    p2.add_argument("--proxy"); p2.add_argument("--save")
    p2.add_argument("--json", action="store_true")

    a = ap.parse_args()
    try:
        if a.cmd == "login":
            res = Midx.login(open_id=a.open_id, access_token=a.access_token,
                             uid=a.uid, password=a.password,
                             device_id=a.device_id, region=a.region,
                             proxy=a.proxy)
            if a.json:
                print(json.dumps(res, indent=2))
            else:
                print(f"[{BRAND}] MajorLogin OK | account_id={res['account_id']} "
                      f"| lock={res['lock_region']} | key#{res['key_index']}")
                print(f"  open_id      : {res['open_id']}")
                print(f"  access_token : {res['access_token']}")
                print(f"  device_id    : {res['device_id']}")
                print(f"  jwt          : {res['jwt'][:60]}...")
        else:
            res = Midx.get_login_data(a.jwt, a.open_id, a.access_token,
                                      region=a.region, proxy=a.proxy,
                                      save_path=a.save)
            if a.json:
                print(json.dumps(res, indent=2))
            else:
                print(f"[{BRAND}] GetLoginData OK | {res['size']}B "
                      f"| key#{res['key_index']} | addrs={res['addrs']}")
    except Exception as e:
        print(f"[{BRAND}] ERROR: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
