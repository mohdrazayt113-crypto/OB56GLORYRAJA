import asyncio
import aiohttp
import hashlib
import hmac
import json
import time
import random
import sys
# ---- KAWSAR STRUCT IMPORT FIX (auto-patched) ----
import struct
import string
import os
import re
import uuid
import urllib.parse
import urllib.request
from datetime import datetime
from typing import Optional
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
# ---- KAWSAR HTTP RESPONSE SHOWER (auto-patched) ----
import aiohttp as _kws_aiohttp

def _kws_body_preview(raw, limit=4000):
    if raw is None:
        return "<None>"
    if isinstance(raw, str):
        return raw if len(raw) <= limit else raw[:limit] + "...<+%d>" % (len(raw) - limit)
    try:
        txt = raw.decode("utf-8")
        sample = txt[:400]
        bad = sum(1 for c in sample if (ord(c) < 32 and c not in "\t\n\r") or ord(c) == 127)
        if (not sample) or (bad / max(1, len(sample)) < 0.10):
            return txt if len(txt) <= limit else txt[:limit] + "...<+%d>" % (len(txt) - limit)
    except UnicodeDecodeError:
        pass
    hx = raw.hex()
    if len(hx) > limit * 2:
        return hx[:limit * 2] + "...<+%d hex>" % (len(hx) - limit * 2)
    return hx

def _kws_show_http(method, url, status, raw, headers=None):
    return  # DISABLED — only MajorLogin & GetLoginData print
    return  # DISABLED — only MajorLogin & GetLoginData print
    try:
        size = len(raw) if isinstance(raw, (bytes, bytearray, str)) else 0
    except Exception:
        size = 0
    st = status or 0
    color = "\033[92m" if 200 <= st < 300 else ("\033[93m" if 300 <= st < 400 else "\033[91m")
    print("\n\033[90m┌── HTTP RESPONSE ──────────────────────────────────────────\033[0m", flush=True)
    print("\033[90m│\033[0m %s %s" % (method, url), flush=True)
    print("\033[90m│\033[0m Status : %s%s\033[0m   Size : \033[96m%d\033[0m bytes" % (color, status, size), flush=True)
    if headers:
        try:
            hd = dict(headers)
            for k in ("Content-Type", "Set-Cookie", "Server", "Date", "X-Request-Id"):
                for kk, vv in hd.items():
                    if kk.lower() == k.lower():
                        print("\033[90m│\033[0m Hdr[%s]: \033[95m%s\033[0m" % (kk, str(vv)[:300]), flush=True)
                        break
        except Exception:
            pass
    print("\033[90m│\033[0m Body:", flush=True)
    body_txt = _kws_body_preview(raw)
    for line in (body_txt.splitlines() or [body_txt]):
        print("\033[90m│\033[0m   " + line, flush=True)
    print("\033[90m└───────────────────────────────────────────────────────────\033[0m", flush=True)

_kws_orig_request = _kws_aiohttp.ClientSession._request

async def _kws_logged_request(self, method, str_or_url, **kwargs):
    resp = await _kws_orig_request(self, method, str_or_url, **kwargs)
    try:
        body = await resp.read()  # aiohttp caches _body → caller's read()/json() still work
        _kws_show_http(method, str(resp.url), resp.status, body, resp.headers)
    except Exception as _e:
        try:
            _kws_show_http(method, str(getattr(resp, "url", str_or_url)),
                           getattr(resp, "status", 0), b"", getattr(resp, "headers", {}))
        except Exception:
            print("[HTTP-SHOWER] error printing response: %r" % (_e,), flush=True)
    return resp

# HTTP shower disabled
# ---- END KAWSAR HTTP RESPONSE SHOWER ----

CREDIT = "KaWsaR | x64   TG:@kawsar449x   @kawsar_codex_bd"

BANNER = r"""
╔══════════════════════════════════════════════════════════════════════════════╗
║   KaWsaR x64 — FULL GUEST PIPELINE — LIVE AUTO-UPDATE                        ║
║   Owner : KaWsaR | x64     TG: @kawsar449x     @kawsar_codex_bd              ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

APP_ID        = 100067
CLIENT_SECRET = "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3"
PASSWORD_BASE = "STAR"
PASSWORD_SUFFIX_LEN = 5

def random_password() -> str:
    suffix = ''.join(random.choices(string.ascii_uppercase, k=PASSWORD_SUFFIX_LEN))
    return f"{PASSWORD_BASE}_{suffix}"

REGISTER_URL = "https://ffmconnect.ppmainecoonghj.com/api/v2/oauth/guest:register"
TOKEN_URL    = "https://ffmconnect.ppmainecoonghj.com/api/v2/oauth/guest/token:grant"


UNITY_VERSION = "2018.4.12f1"
UA_UNITY      = f"UnityPlayer/{UNITY_VERSION} (UnityWebRequest/1.0, libcurl/8.5.0-DEV)"

LOGIN_HOST      = None
RELEASE_VERSION = None
GAME_VERSION    = None
REMOTE_VERSION  = None
FIELD_106_VALUE = None
FIELD_107_VALUE = None

# === AES KEY/IV — matches working majorlogin.py exactly ===
key = bytes([52, 62, 33, 63, 68, 77, 70, 42, 52, 85, 43, 58, 84, 36, 46, 52])   # b'4>!?DMF*4U+:T$.4'
iv  = bytes([116, 114, 117, 49, 42, 101, 78, 33, 116, 73, 67, 46, 98, 125, 106, 126])  # b'tru1*eN!tIC.b}j~'

# === MAJORLOGIN — hardcoded from working majorlogin.py ===
KAWSAR_ML_URL            = "https://loginbp.ppmainecoonghj.com"
KAWSAR_ML_X_GA_SV        = "1789534056"
KAWSAR_ML_RELEASE_VER    = "OB56"
KAWSAR_ML_UA             = "UnityPlayer/2022.3.47f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)"
KAWSAR_ML_UNITY_VER      = "2022.3.47f1"
KAWSAR_FIELD_106 = (
    "https://dl-bs.ggpolarbear.com/live/ABHotUpdates/"
    "|https://core-bs.ggpolarbear.com/live/ABHotUpdates/"
    "|6a424c8e961f5b2ca2bb70259b5a2685"
)

# ---- KAWSAR ML_FIELD_106 ALIAS FIX (auto-patched) ----
# Original code defines KAWSAR_FIELD_106 but references KAWSAR_ML_FIELD_106.
# Add the alias so both names resolve to the same value.
KAWSAR_ML_FIELD_106 = KAWSAR_FIELD_106
KAWSAR_ML_FIELD_102 = b"D\x01B\x15\x02ZYT\x19P^A_UC_\x11<\n\x03[\\\f)]_\"X\x04Ya\b\x046"    
KAWSAR_ML_F107_V6        = 3990578734098888238
KAWSAR_ML_F107_V7        = 7292794761620185958
XK = [0x30,0x30,0x30,0x32,0x30,0x31,0x37,0x30,0x30,0x30,0x30,0x30,0x32,0x30,0x31,0x37,
      0x30,0x30,0x30,0x30,0x30,0x32,0x30,0x31,0x37,0x30,0x30,0x30,0x30,0x30,0x32,0x30]

GGRE_BLOB = bytes.fromhex(
    "47475245010101007702000081541dbe3507be3bc3b46ea928afa299cc1843e2a481a9c6"
    "943bf72c9be9539711b951e2df92db8f9b04625f716e31680a01369d41ede9b4b35bae9fadef08e1f15f02d9140f5d5bfedfd62321ff68d6822b8b58c44891e33319ce87a197636ef0ccb5a1e1b9170d0c4e7313ca8135aab0bf390437bad20b6e98fbe07498aac638efb5e74cf1212f1fdc6ecedca1cb0043b0e46d16a60c5ef0a8a47df52a3055ff3bf1c8a4dcc397aad15193ab4e63b77d3d8d25ed81088c727bc1f45dc3e9e2ba3b34d61f6390f2b75b466b8396343f6f1bb24f0c9df6da203d7d2aa5c0dd28bbfdd59abc4916e5c78945ac5046c0d6869aa2f9f38f357ab2650f74e02cfdc467a443e8916a7b735f54a1637fdddb2ea7dcca5715e6d64dd31fdef8eaa0ecabbfc35222e33f7a26dc81a45017f6d25ef9b0cfcbc379489ee5b7b466187475316acd04877bab937739521ea1c313ed995a89d7b671854ea0865559d8dd8a96d4135c6e11317cff73dbd2e4d01a519f716adb7fb2a62263e857ce0c0a568afdae3fcd4784d3c7c5a305250a42bdca309510b185ef2c84ff27049d88554f8e59e99143ea4116aba07293e3d7606c81e302685697ce85e82ff3006f472b0ebdb262c1c3a6b792246845e1a0f0108025b52be73cc9a76365fa7b0ac1d6e573ecf26093b745733caa4b54711f3e66faeecfc237c66abd66dd56d22b71d8beef0c80895c121ff0ab03e3896a0462fbf8064bfb13c09edd0d2fa2f318881c67ecb80ae8d8a53516433a837aa49818917ff5a09c4da001b938392f71cd565b8963dc35d43e57c640fd42345c52ee36b19d38065dd3f684b9840f8cafe6ceb1ac26fa39d9a891d19c2342eb3c356aa03154bc82fb8607f684d6214da13ad342165dce5c9e80ca752d9b0f530b1d9316b532d66400a2432f0d848606d7d7f876b2f86fa7"
)

VERSION_API = "https://version.ggwhitehawk.com/live/ver.php"
VERSION_API_HEADERS = {
    "User-Agent":      UA_UNITY,
    "Accept":          "*/*",
    "Content-Type":    "application/x-www-form-urlencoded",
    "X-Unity-Version": UNITY_VERSION,
}

def KaWsaR_live_fetch(region: str, lang: str) -> dict:
    params = {
        "version":              "1.135.1",
        "lang":                 lang,
        "device":               "android",
        "channel":              "android",
        "appstore":             "googleplay",
        "region":               region,
        "release_version":      "OB55",
        "whitelist_version":    "1.8.0",
        "whitelist_sp_version": "1.0.0",
        "device_name":          "realme RMX3630",
        "device_CPU":           "ARM64 FP ASIMD AES",
        "device_GPU":           "Adreno (TM) 610",
        "device_mem":           "7723",
    }
    url = VERSION_API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=VERSION_API_HEADERS, method="GET")

    with urllib.request.urlopen(req, timeout=20) as resp:
        if resp.status != 200:
            raise RuntimeError(f"version API HTTP {resp.status}")
        _kws_body = resp.read()
    _kws_show_http("GET", url, resp.status, _kws_body, getattr(resp, "headers", None))
    cfg = json.loads(_kws_body.decode("utf-8", "replace"))

    for k in ("server_url", "latest_release_version", "remote_version",
              "vercfg_sign", "abhotupdate_cdn_url", "backup_cdn_url"):
        if not cfg.get(k):
            raise RuntimeError(f"version API missing: {k}")

    sign = cfg["vercfg_sign"]
    md5  = "ac2c27398b1d5d95a4b6b6e04fa94066"
    host = cfg["server_url"].rstrip("/").split("://", 1)[-1].split("/", 1)[0]

    return {
        "LOGIN_HOST":      host,
        "RELEASE_VERSION": cfg["latest_release_version"],
        "GAME_VERSION":    cfg["remote_version"],
        "REMOTE_VERSION":  cfg["remote_version"],
        "FIELD_106_VALUE": f"{cfg['backup_cdn_url']}|{cfg['abhotupdate_cdn_url']}|{md5}",
        "FIELD_107_VALUE": sign,
    }

def KaWsaR_apply_live_config(region: str, lang: str) -> None:
    global LOGIN_HOST, RELEASE_VERSION, GAME_VERSION, REMOTE_VERSION
    global FIELD_106_VALUE, FIELD_107_VALUE

    live = KaWsaR_live_fetch(region, lang)

    LOGIN_HOST      = live["LOGIN_HOST"]
    RELEASE_VERSION = live["RELEASE_VERSION"]
    GAME_VERSION    = live["GAME_VERSION"]
    REMOTE_VERSION  = live["REMOTE_VERSION"]
    FIELD_106_VALUE = live["FIELD_106_VALUE"]
    FIELD_107_VALUE = live["FIELD_107_VALUE"]

DATADOME_CID = "FWTNdJThVpQebS2UwFDDVuTDUrooDRONkwc3RotkozZEl36Ud9amFYFASlPQMF~5P0rgDg1HOU~kVRzCxF6SzKLxq~n1woK49aR5JKDK6WeO1sPcQ1W41MJLWf0MurjT"
DATADOME_DDK = "AE3F04AD3F0D3A462481A337485081"
DATADOME_URL = "https://api-sdk.datadome.co/sdk/"

DATADOME_UA_POOL = [
    "GarenaMSDK/4.0.44(25028RN03A ;Android 15;ar;EG;app 1.132.1 2019121229;)",
    "GarenaMSDK/4.0.42(RMX3710 ;Android 15;en;BD;app 2.132.1 2019118525;)",
    "GarenaMSDK/4.0.42(SM-A546E ;Android 14;en;ID;app 2.132.1 2019118525;)",
    "GarenaMSDK/4.0.42(23028RNCAG ;Android 14;en;ID;app 2.132.1 2019118525;)",
    "GarenaMSDK/4.0.42(CPH2449 ;Android 14;en;ID;app 2.132.1 2019118525;)",
    "GarenaMSDK/4.0.42(Pixel 6 ;Android 13;en;US;app 2.132.1 2019118525;)",
]

DATADOME_SCREENS = [
    ("1640", "720",  "320"),
    ("1920", "1080", "480"),
    ("2400", "1080", "440"),
    ("1600", "720",  "320"),
    ("2340", "1080", "420"),
]

USER_AGENTS = [
    "GarenaMSDK/4.0.44(RMX3710 ;Android 15;en;BD;app 1.132.1 2019121229;)",
    "GarenaMSDK/4.0.44(RMX3085 ;Android 13;en;ID;app 1.132.1 2019121229;)",
    "GarenaMSDK/4.0.44(RMX3761 ;Android 14;en;PH;app 1.132.1 2019121229;)",
    "GarenaMSDK/4.0.44(RMX3630 ;Android 14;en;MY;app 1.132.1 2019121229;)",
    "GarenaMSDK/4.0.44(SM-A546E ;Android 14;en;ID;app 1.132.1 2019121229;)",
    "GarenaMSDK/4.0.44(SM-A235F ;Android 13;en;BD;app 1.132.1 2019121229;)",
    "GarenaMSDK/4.0.44(CPH2449 ;Android 14;en;ID;app 1.132.1 2019121229;)",
    "GarenaMSDK/4.0.44(23028RNCAG ;Android 14;en;ID;app 1.132.1 2019121229;)",
    "GarenaMSDK/4.0.42(RMX3710 ;Android 15;en;BD;app 2.132.1 2019118525;)",
    "GarenaMSDK/4.0.42(RMX3085 ;Android 13;en;ID;app 2.132.1 2019118525;)",
    "GarenaMSDK/4.0.42(RMX3761 ;Android 14;en;PH;app 2.132.1 2019118525;)",
    "GarenaMSDK/4.0.42(RMX3630 ;Android 14;en;MY;app 2.132.1 2019118525;)",
    "GarenaMSDK/4.0.42(RMX3511 ;Android 13;en;TH;app 2.132.1 2019118525;)",
    "GarenaMSDK/4.0.42(RMX2001 ;Android 12;en;VN;app 2.132.1 2019118525;)",
    "GarenaMSDK/4.0.42(SM-A546E ;Android 14;en;ID;app 2.132.1 2019118525;)",
    "GarenaMSDK/4.0.42(SM-A235F ;Android 13;en;BD;app 2.132.1 2019118525;)",
    "GarenaMSDK/4.0.42(SM-A145R ;Android 13;en;PH;app 2.132.1 2019118525;)",
    "GarenaMSDK/4.0.42(SM-A336B ;Android 13;en;MY;app 2.132.1 2019118525;)",
    "GarenaMSDK/4.0.42(SM-A528B ;Android 14;en;TH;app 2.132.1 2019118525;)",
    "GarenaMSDK/4.0.42(SM-G991B ;Android 14;en;SG;app 2.132.1 2019118525;)",
    "GarenaMSDK/4.0.42(23028RNCAG ;Android 14;en;ID;app 2.132.1 2019118525;)",
    "GarenaMSDK/4.0.42(CPH2449 ;Android 14;en;ID;app 2.132.1 2019118525;)",
    "GarenaMSDK/4.0.42(Pixel 6 ;Android 13;en;US;app 2.132.1 2019118525;)",
]

_FIRST_WORDS = ["KaWsaR", "KaWsaRx64", "KaWsaRxGUEST", "KaWsaRxGEN"]
_CONS = "BCDFGHJKLMNPQRSTVWXYZ"
_VOW  = "AEIOU"

SUP = {'0':'⁰','1':'¹','2':'²','3':'³','4':'⁴','5':'⁵','6':'⁶','7':'⁷','8':'⁸','9':'⁹'}
DESIGN_SYMBOLS = [
    "メ", "彡", "么", "々", "ツ", "乂",
    "〘", "〙", "『", "』", "〖", "〗", "【", "】",
    "♛", "☾", "★", "✦", "⚡", "꧁", "꧂", "༺", "༻", "亗", "〆", "☬", "⸸", "꧁", "༺༻", "𓆩𓆪", "༻", "『亗』", "亗", "〘乂〙", "〘K〙", "々", "ツ", "『〆』", "『✦』", "『༒』",
]
CORE_WORD = "Sᴛᴀʀㅤ"
NICK_MAX  = 12

OUTPUT_JSON = "accounts.json"
OUTPUT_TXT  = "accounts.txt"

def KaWsaR_get_login_host(region):
    return LOGIN_HOST

REGION_LANG = {
    "IND":"hi","BR":"pt","US":"en","ID":"id","TH":"th",
    "VN":"vi","ME":"ar","SG":"ms","PK":"ur","BD":"bn",
    "EUROPE":"fr","RU":"ru","NA":"na","SAC":"es","TW":"zh",
    "MENA":"ar","EU":"en"
}

REGIONS = {
    "1": "BD", "2": "IND", "3": "ID", "4": "MENA", "5": "SG",
    "6": "TH", "7": "EU", "8": "BR", "9": "US", "10": "NA",
    "11": "SAC", "12": "TW", "13": "PK", "14": "ME"
}

_IP_SUBNETS_BD = [
    (103, 1,   0,   0,   103, 1,   255, 255),
    (103, 4,   112, 0,   103, 4,   127, 255),
    (103, 49,  8,   0,   103, 49,  15,  255),
    (103, 252, 84,  0,   103, 252, 87,  255),
    (182, 160, 0,   0,   182, 160, 15,  255),
    (103, 87,  40,  0,   103, 87,  47,  255),
]

_IP_SUBNETS_IND = [
    (49,  36,  0,   0,   49,  36,  255, 255),
    (106, 192, 0,   0,   106, 195, 255, 255),
    (157, 32,  0,   0,   157, 32,  255, 255),
    (117, 96,  0,   0,   117, 96,  255, 255),
]

_IP_SUBNETS_OTHER = [
    (103, 77,  226, 0,   103, 77,  227, 255),
    (103, 134, 160, 0,   103, 134, 167, 255),
    (116, 206, 0,   0,   116, 206, 31,  255),
    (27,  145, 0,   0,   27,  145, 127, 255),
]

def KaWsaR_random_ip(region="BD") -> str:
    region = region.upper()
    if region == "IND":
        subnet_list = _IP_SUBNETS_IND
    elif region in ("BD", "ME"):
        subnet_list = _IP_SUBNETS_BD
    else:
        subnet_list = _IP_SUBNETS_OTHER

    subnet = random.choice(subnet_list)
    a1, b1, c1, d1, a2, b2, c2, d2 = subnet
    a = random.randint(a1, a2)
    b = random.randint(b1, b2) if b1 != b2 else b1
    c = random.randint(c1, c2) if c1 != c2 else c1
    d = random.randint(d1, d2) if d1 != d2 else d1
    return f"{a}.{b}.{c}.{d}"

BATCH_SIZE   = 20
CYCLE_SLEEP  = 1.0

DD_CONCURRENCY  = 8
REG_CONCURRENCY = 8
MR_CONCURRENCY  = 20
CNC_CONCURRENCY = 20
ML_CONCURRENCY  = 20
GD_CONCURRENCY  = 20

MAX_ATTEMPTS    = 3
REQUEST_TIMEOUT = 25.0
DD_TIMEOUT      = 12.0

_ok_lock     = asyncio.Lock()
_box_lock    = asyncio.Lock()
_box_counter = {"n": 0}
_running     = {"stop": False}
_reg_limit_printed = False

def KaWsaR_gen_device_id() -> str:
    return "02-" + str(uuid.uuid4())

def KaWsaR_v(n: int) -> bytes:
    o = []
    while True:
        b = n & 0x7F; n >>= 7
        if n: b |= 0x80
        o.append(b)
        if not n: break
    return bytes(o)

def KaWsaR_f(fn: int, v) -> bytes:
    if isinstance(v, bool):  return KaWsaR_v((fn << 3) | 0) + KaWsaR_v(int(v))
    if isinstance(v, int):   return KaWsaR_v((fn << 3) | 0) + KaWsaR_v(v)
    if isinstance(v, bytes): return KaWsaR_v((fn << 3) | 2) + KaWsaR_v(len(v)) + v
    if isinstance(v, str):
        b = v.encode()
        return KaWsaR_v((fn << 3) | 2) + KaWsaR_v(len(b)) + b
    if isinstance(v, dict):
        nested = KaWsaR_assemble(v)
        return KaWsaR_v((fn << 3) | 2) + KaWsaR_v(len(nested)) + nested
    raise TypeError(type(v))

def KaWsaR_assemble(fields: dict) -> bytes:
    return b''.join(KaWsaR_f(int(k), v) for k, v in fields.items())

def KaWsaR_aes_enc(p: bytes) -> bytes:
    return AES.new(key, AES.MODE_CBC, iv).encrypt(pad(p, 16))

def KaWsaR_field14(oid: str) -> bytes:
    return bytes([ord(oid[i]) ^ XK[i] for i in range(32)])

def KaWsaR_rd(data: bytes, p: int):
    r = 0; s = 0
    while p < len(data):
        b = data[p]; p += 1
        r |= (b & 0x7F) << s
        if not (b & 0x80): break
        s += 7
    return r, p

def KaWsaR_try(raw: bytes):
    if not raw: return None
    out = {}; p = 0; seen = 0
    try:
        while p < len(raw):
            tag, p = KaWsaR_rd(raw, p)
            if tag == 0: return None
            fn, wt = tag >> 3, tag & 7
            if fn == 0 or fn > 536870911: return None
            if wt == 0:
                v, p = KaWsaR_rd(raw, p); out[fn] = v
            elif wt == 2:
                ln, p = KaWsaR_rd(raw, p)
                if p + ln > len(raw): return None
                val = raw[p:p + ln]; p += ln
                n = KaWsaR_try(val)
                if n and len(n) >= 1: out[fn] = n
                else:
                    try:    out[fn] = val.decode('utf-8')
                    except: out[fn] = val.hex()
            elif wt == 1:
                if p + 8 > len(raw): return None
                out[fn] = raw[p:p + 8].hex(); p += 8
            elif wt == 5:
                if p + 4 > len(raw): return None
                out[fn] = raw[p:p + 4].hex(); p += 4
            else:
                return None
            seen += 1
        return out if seen else None
    except Exception:
        return None

def KaWsaR_decode_response(resp: bytes, min_fields: int = 1):
    if not resp:
        return {}, "empty"
    d = KaWsaR_try(resp)
    if d and len(d) >= min_fields: return d, "plaintext"
    if len(resp) > 64:
        d = KaWsaR_try(resp[64:])
        if d and len(d) >= min_fields: return d, "plaintext_skip64"
    if len(resp) >= 16 and len(resp) % 16 == 0:
        try:
            dec = AES.new(AES_KEY, AES.MODE_CBC, AES_IV).decrypt(resp)
            padlen = dec[-1]
            if 1 <= padlen <= 16 and all(b == padlen for b in dec[-padlen:]):
                dec = dec[:-padlen]
            d = KaWsaR_try(dec)
            if d and len(d) >= min_fields: return d, "aes"
            if len(dec) > 64:
                d = KaWsaR_try(dec[64:])
                if d and len(d) >= min_fields: return d, "aes_skip64"
        except Exception:
            pass
    return {}, "unknown"

def KaWsaR_random_word(min_len=6, max_len=10) -> str:
    length = random.randint(min_len, max_len)
    res = []; use_v = random.choice([True, False])
    while len(res) < length:
        pool = _VOW if use_v else _CONS
        res.append(random.choice(pool))
        if not use_v and random.random() < 0.35 and len(res) < length:
            res.append(random.choice(_CONS))
        use_v = not use_v
    return "".join(res[:length])

def KaWsaR_rand_nick() -> str:
    n_sym = random.randint(1, 2)
    max_sup = NICK_MAX - len(CORE_WORD) - n_sym
    n_sup = random.randint(3, max(3, min(5, max_sup)))
    syms = ''.join(random.choice(DESIGN_SYMBOLS) for _ in range(n_sym))
    sups = ''.join(SUP[random.choice('0123456789')] for _ in range(n_sup))
    nick = f"{syms}{CORE_WORD}{sups}"
    return nick[:NICK_MAX]

def KaWsaR_dw(s: str) -> int:
    w = 0
    for ch in s:
        cp = ord(ch)
        if cp < 0x1100:   w += 1
        elif cp < 0x115F: w += 2
        elif cp < 0x2E80: w += 1
        elif cp < 0xA4D0: w += 2
        elif cp < 0xAC00: w += 1
        elif cp < 0xD7A4: w += 2
        elif cp < 0xF900: w += 1
        elif cp < 0xFB00: w += 2
        elif cp < 0xFE00: w += 1
        elif cp < 0xFE10: w += 2
        elif cp < 0x1F300: w += 1
        elif cp < 0x1F900: w += 2
        elif cp < 0x20000: w += 1
        else: w += 2
    return w

def KaWsaR_pad(s: str, width: int) -> str:
    d = KaWsaR_dw(s)
    if d >= width:
        out = ""
        for ch in s:
            if KaWsaR_dw(out + ch) > width - 1: break
            out += ch
        s = out + "…"; d = KaWsaR_dw(s)
    return s + " " * max(0, width - d)

def KaWsaR_shorten(v: str, n: int = 40) -> str:
    v = str(v)
    return v if len(v) <= n else v[:n - 1] + "…"

def KaWsaR_print_account_box(idx: int, total_in_cycle: int, cycle: int, acct: dict):
    W = 62
    def row(label: str, value: str) -> str:
        left  = f"  {label:<20}"
        avail = W - KaWsaR_dw(left)
        return "│ \033[96m" + left + "\033[93m" + KaWsaR_pad(str(value), avail) + "\033[0m │"
    title = f"  \033[92m✓ ACCOUNT COMPLETE #{idx:02d}\033[0m"
    top   = "╭" + "─" * (W + 2) + "╮"
    bot   = "╰" + "─" * (W + 2) + "╯"
    sep   = "├" + "─" * (W + 2) + "┤"
    lines = [top, "│ " + KaWsaR_pad(title, W + 1) + "│", sep]
    for key in ("Account_name", "Account_uid", "uid", "Password",
                "Access_token", "Refresh_token", "Open_id", "Jwt_token",
                "Device_id", "Region",
                "Choosenewbiechoise", "Datadome", "Account_ip", "Bio",
                "Bag_id", "Avatar_id", "Emote_equipped", "Character_equipped"):
        val = acct.get(key, "")
        if key in ("Jwt_token", "Access_token", "Refresh_token", "Open_id", "Datadome"):
            val = KaWsaR_shorten(val, 48)
        lines.append(row(key, str(val)))
    
    lines.append(row("online", acct.get("online_ip", "")))
    lines.append(row("chat", acct.get("chat_ip", "")))
    
    lines.append(bot)
    print("\n".join(lines), flush=True)

async def KaWsaR_gen_datadome_cookie(session: aiohttp.ClientSession, idx: int, sem: asyncio.Semaphore) -> Optional[str]:
    async with sem:
        ua     = random.choice(DATADOME_UA_POOL)
        sx, sy, sd = random.choice(DATADOME_SCREENS)
        ts_ms  = str(int(time.time() * 1000))

        payload = {
            'cid':     DATADOME_CID,
            'ddv':     "1.13.9",
            'ddvc':    "4.0.42",
            'ddk':     DATADOME_DDK,
            'request': "https://100067.connect.garena.com/api/v2/oauth/guest:register",
            'os':      "Android",
            'osr':     "15",
            'osn':     "VANILLA_ICE_CREAM",
            'osv':     "35",
            'ua':      ua,
            'screen_x': sx,
            'screen_y': sy,
            'screen_d': sd,
            'events':  f'[{{"id":1,"message":"response validation","source":"sdk","date":{ts_ms}}}]',
            'camera':  '{"auth":"false","info":"{}"}',
            'mdl':     "25028RN03A",
            'prd':     "serenity_global",
            'mnf':     "Xiaomi",
            'dev':     "serenity",
            'hrd':     "serenity",
            'fgp':     "Redmi/serenity_global/serenity:15/AP3A.240905.015.A2/A15.0.26.0.VGWMIXM:user/release-keys",
            'tgs':     "release-keys",
            'inte':    "android-java-okhttp",
        }
        hdrs = {
            'User-Agent':      "okhttp/4.12.0",
            'Accept-Encoding': "gzip",
        }

        for attempt in range(1, MAX_ATTEMPTS + 1):
            try:
                async with session.post(
                    DATADOME_URL,
                    data=payload,
                    headers=hdrs,
                    timeout=aiohttp.ClientTimeout(total=DD_TIMEOUT, connect=5.0),
                    ssl=False,
                ) as resp:
                    try:
                        js = await resp.json(content_type=None)
                        cookie_str = js.get("cookie", "")
                        m = re.search(r'datadome=([^;]+)', cookie_str)
                        if m:
                            return m.group(1)
                    except Exception:
                        pass

                    set_cookie = resp.headers.get("Set-Cookie", "")
                    m = re.search(r'datadome=([^;]+)', set_cookie)
                    if m:
                        return m.group(1)

                    jar_cookie = resp.cookies.get("datadome")
                    if jar_cookie:
                        return jar_cookie.value

            except asyncio.TimeoutError:
                pass
            except Exception:
                pass

            await asyncio.sleep(0.4 * attempt)

        chars = string.ascii_letters + string.digits + "_-"
        p1 = ''.join(random.choices(chars, k=64))
        p2 = ''.join(random.choices(chars, k=86))
        return f"{p1}~{p2}"

async def KaWsaR_guest_register_one(session, idx, total, sem, datadome_cookie: str, account_ip: str):
    async with sem:
        password = random_password()
        for attempt in range(1, MAX_ATTEMPTS + 1):
            ua       = random.choice(USER_AGENTS)
            payload  = {"app_id": APP_ID, "client_type": 2,
                        "password": password, "source": 2}
            body = json.dumps(payload, separators=(",", ":"))
            sig  = hmac.new(CLIENT_SECRET.encode(), body.encode(), hashlib.sha256).hexdigest()
            hdrs = {
                "User-Agent":      ua,
                "Authorization":   f"Signature {sig}",
                "Cookie":          f"datadome={datadome_cookie}",
                "Accept":          "application/json",
                "Content-Type":    "application/json; charset=utf-8",
                "Connection":      "Keep-Alive",
                "Accept-Encoding": "gzip",
                "X-Forwarded-For": account_ip,
                "X-Real-IP":       account_ip,
            }
            try:
                async with session.post(
                    REGISTER_URL, headers=hdrs, data=body,
                    timeout=aiohttp.ClientTimeout(total=REQUEST_TIMEOUT, connect=8.0),
                    compress=False,
                ) as resp:
                    raw = await resp.read()
            except Exception:
                if attempt == MAX_ATTEMPTS: return None
                await asyncio.sleep(0.3 * attempt); continue

            if not raw:
                await asyncio.sleep(0.4 * attempt); continue
            try:
                data = json.loads(raw)
            except json.JSONDecodeError:
                await asyncio.sleep(0.4 * attempt); continue
            if data.get("code") == 0 and data.get("data", {}).get("uid"):
                uid = str(data["data"]["uid"])
                return {"uid": uid, "password": password}
            await asyncio.sleep(0.3 * attempt)
        global _reg_limit_printed
        if not _reg_limit_printed:
            print(" [91mregister limit reached please wait [0m", flush=True)
            _reg_limit_printed = True
        return None

async def KaWsaR_token_grant_one(session, acct, idx, total, sem, datadome_cookie: str, account_ip: str):
    async with sem:
        for attempt in range(1, MAX_ATTEMPTS + 1):
            ua = random.choice(USER_AGENTS)
            device_id = KaWsaR_gen_device_id()
            acct["device_id"] = device_id
            body = json.dumps({
                "client_id":     APP_ID,
                "client_secret": CLIENT_SECRET,
                "client_type":   2,
                "device_id":     device_id,
                "password":      acct["password"],
                "response_type": "token",
                "uid":           int(acct["uid"]),
            }, separators=(",", ":"))
            hdrs = {
                "User-Agent":      ua,
                "Accept":          "application/json",
                "Content-Type":    "application/json; charset=utf-8",
                "Connection":      "Keep-Alive",
                "Accept-Encoding": "gzip",
                "Cookie":          f"datadome={datadome_cookie}",
                "X-Forwarded-For": account_ip,
                "X-Real-IP":       account_ip,
            }
            try:
                async with session.post(
                    TOKEN_URL, headers=hdrs, data=body,
                    timeout=aiohttp.ClientTimeout(total=REQUEST_TIMEOUT, connect=8.0),
                    compress=False,
                ) as resp:
                    raw = await resp.read()
            except Exception:
                await asyncio.sleep(0.3 * attempt); continue

            if not raw:
                await asyncio.sleep(0.4 * attempt); continue
            try:
                data = json.loads(raw)
            except json.JSONDecodeError:
                await asyncio.sleep(0.4 * attempt); continue

            if data.get("code") == 0:
                d = data.get("data", {})
                acct["access_token"]  = d.get("access_token", "")
                acct["open_id"]       = d.get("open_id", "")
                acct["refresh_token"] = d.get("refresh_token", "")
                acct["expiry_time"]   = d.get("expiry_time", 0)
                acct["expires_in"]    = d.get("expires_in", 0)
                return True
            await asyncio.sleep(0.3 * attempt)
        return False

async def KaWsaR_major_register_one(session, acct, idx, total, sem, region="BD", lang="en"):
    async with sem:
        for attempt in range(1, MAX_ATTEMPTS + 1):
            nick = KaWsaR_rand_nick()
            fields = {
                1:  nick,
                2:  acct["access_token"],
                3:  acct["open_id"],
                5:  102000007,
                6:  4,
                7:  1,
                13: 1,
                14: KaWsaR_field14(acct["open_id"]),
                15: "en",
                16: 1,
                20: GAME_VERSION,
                21: 1,
                22: GGRE_BLOB,
            }
            enc = KaWsaR_aes_enc(KaWsaR_assemble(fields))
            hdrs = {
                "User-Agent":      UA_UNITY,
                "Accept":          "*/*",
                "Accept-Encoding": "deflate, gzip",
                "Authorization":   "Bearer ",
                "X-Ga":            "v1 1",
                "X-Ga-Sv":         str(int(time.time())),
                "Releaseversion":  RELEASE_VERSION,
                "Content-Type":    "application/x-www-form-urlencoded",
                "X-Unity-Version": UNITY_VERSION,
                "Connection":      "Keep-Alive",
                "Host":            LOGIN_HOST,
            }
            try:
                async with session.post(
                    f"https://{LOGIN_HOST}/MajorRegister",
                    headers=hdrs, data=enc,
                    timeout=aiohttp.ClientTimeout(total=REQUEST_TIMEOUT, connect=8.0),
                ) as resp:
                    raw    = await resp.read()
                    status = resp.status
            except Exception as e:
                await asyncio.sleep(0.3 * attempt); continue

            if status != 200 or not raw:
                err_text = raw.decode('utf-8', errors='ignore') if raw else "Empty Response"
                await asyncio.sleep(0.5 * attempt); continue

            dec = KaWsaR_try(raw) or (KaWsaR_try(raw[64:]) if len(raw) > 64 else None)
            if not dec:
                await asyncio.sleep(0.3 * attempt); continue

            if 3 in dec and isinstance(dec[3], int):
                acct["account_uid"]  = str(dec[3])
                acct["account_name"] = nick
                return True
            if 9 in dec:
                if 3 in dec and isinstance(dec[3], int):
                    acct["account_uid"] = str(dec[3])
                acct["account_name"] = str(dec[9])
                if acct.get("account_uid"):
                    return True
            await asyncio.sleep(0.25)
        return False

async def KaWsaR_choose_newbie_one(session, acct, idx, total, sem, region="BD"):
    async with sem:
        if not acct.get("account_uid"):
            acct["choosenewbiechoise"] = "skipped"
            return False
        fields = {1: int(acct["account_uid"]), 2: 1, 3: 3}
        enc = KaWsaR_aes_enc(KaWsaR_assemble(fields))
        hdrs = {
            "User-Agent":      UA_UNITY,
            "Accept":          "*/*",
            "Accept-Encoding": "deflate, gzip",
            "Authorization":   "Bearer ",
            "X-Ga":            "v1 1",
            "X-Ga-Sv":         str(int(time.time())),
            "Releaseversion":  RELEASE_VERSION,
            "Content-Type":    "application/x-www-form-urlencoded",
            "X-Unity-Version": UNITY_VERSION,
            "Connection":      "Keep-Alive",
            "Host":            LOGIN_HOST,
        }
        try:
            async with session.post(
                f"https://{LOGIN_HOST}/ChooseNewbieChoice",
                headers=hdrs, data=enc,
                timeout=aiohttp.ClientTimeout(total=REQUEST_TIMEOUT, connect=8.0),
            ) as resp:
                raw = await resp.read()
        except Exception as e:
            acct["choosenewbiechoise"] = f"error:{type(e).__name__}"
            return False

        dec = KaWsaR_try(raw) or (KaWsaR_try(raw[64:]) if len(raw) > 64 else None)
        ok  = bool(dec and 4 in dec)
        acct["choosenewbiechoise"] = "success" if ok else "not success"
        tag = "✓" if ok else "✗"
        return ok

def KaWsaR_build_major_login_body(acct, region="BD", lang="en") -> bytes:
    """EXACT port of working majorlogin.py — nested 107, no 108, hardcoded 106."""
    f107 = "1.ca0297f5195a4bdf"
    fields = {
        3:   datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        4:   "free fire",
        5:   1,
        7:   "1.135.2",
        8:   "Android OS 9 / API-28 (PQ3A.190605.07291804/3793265)",
        9:   "Handheld",
        10:  "Grameenphone",
        11:  "WIFI",
        12:  1334,
        13:  750,
        14:  "240",
        15:  "x86-64 SSE3 SSE4.1 SSE4.2 AVX | 2865 | 6",
        16:  3003,
        17:  "Adreno (TM) 750",
        18:  "OpenGL ES 3.1 v1",
        19:  "Google|9ad98ca6-16bd-43a3-8d84-1d3d20f3b0e0",
        20:  "127.0.0.1",
        21:  "en",
        22:  acct["open_id"],
        23:  "4",
        24:  "Handheld",
        25:  "Honor PGT-AN10",
        26:  region.upper(),
        29:  acct["access_token"],
        30:  1,
        41:  "Grameenphone",
        42:  "WIFI",
        57:  "7428b253defc164018c604a1ebbfebdf",
        60:  52692,
        61:  47931,
        62:  2519,
        63:  726,
        64:  24262,
        65:  28234,
        66:  50255,
        67:  52692,
        73:  2,
        74:  "/data/app/com.dts.freefireth-VPWGe-4P0G_LGL5yj69Irw==/lib/arm64",
        76:  1,
        77:  "2005116b63d621a3d42d55a46afff998|/data/app/com.dts.freefireth-VPWGe-4P0G_LGL5yj69Irw==/base.apk",
        78:  3,
        79:  2,
        81:  "64",
        83:  "2019121489",
        85:  3,
        86:  "OpenGLES2",
        87:  4095,
        88:  4,
        92:  14785,
        93:  "android",
        94:  "KqsHTxvCCrOkHI486SLJ8ykx7WNQBWhjELz2pcN2nc5mjG3DjK/bqKDt/GtxSvHwh9k2rre5VTnCP7gQoNJI3xwWxy4=",
        95:  1111107,
        96:  '{"cur_rate":[60,45,30],"support_etc2":false}',
        97:  1,
        98:  1,
        99:  "4",
        100: "4",
        102: KAWSAR_ML_FIELD_102,
        104: 9164,
        105: 1,
        106: KAWSAR_ML_FIELD_106,
        107: f107,
        108: ("474752450101010082020000243aa1bf13554be33f0200f6d1767341689308bc"
            "b2ea6977a24ad323be3aad7b0f970045730779eb3f10f98ec4545e7fc20809af"
            "d8b9ac72e102d368fd113c6fdf63de2e115e752baf5f9de63ba60fcfad85e322"
            "d3b8f43f0acf550f20197c806017da72975385ac1b7b60af2a62d17c2cdd4d00"
            "bd79ba4f3ee333332f616c8ac050469ca0da21d28f747dfc1f4341d4cde7dc5a"
            "5b68077ae3193ce4b5af27f051136e7e89730aba2eee8815a8543347bbbb1cd2"
            "bec50fea4f3854a446515374517da113d03a6d5ba41fa40e92a210818dc16330"
            "162541af3cfbb64f959294ddfaffb6a2786008888443b5b62de9a66f935dfcb8"
            "131549899b44ba189660b994e37b05e11f1e6c8a87382334c77c5e6dc12dded7"
            "bdedb9162a20c67b8a68cd796eee4b1d4ccba7afbfb4f333dbd8c2e1244026b9"
            "3dceeb1e105c3ab5b8fc8a81b621a2fa4bb5c6ce3419f5f4a774a5d36d6e4f5a"
            "b1696320b06f00d15df1708f97c45d74fa320492ef57f3efecdc9a2c55e72f42"
            "3db2d801f0c2601f1d4840bd25154d8343af2213fdef18a0e8d8b3465e25a9c7"
            "d53fe048ba8df26ce698a67ae0417f44dd5f0a4800b191e335189b63a9a2e861"
            "bb2906a8965f7c600d2cd30fdc7f3ff76ca3a665236af3d8468e7e97abff75e7"
            "fa5c777e06f94fb7dec27e5895dbb1482c5edac0d152dc2980ca67861198eb4f"
            "c98192a460a4e84f36301bcda484ba20c7732a525581407670ca265c5515971f"
            "44a50b58f0ea226e0a6c787c471d8159933b973781354425723baba8ac941f92"
            "3980b361db944ae691bad32f7cfc0985516e102c9d6f8beab6952eda6109c423"
            "1439f2962a1698b9d5340b25d7c54eeeb3181f29727d5eea11d841344d22accc"
            "0c1fee17e91899dce883bcf1dde6860d8b8954925bd592014865185ac7fd86b4"
            "04189baaea684a857d98ed4b3ea0c2a7f8cdf3d86825"
            ),
    }
    return KaWsaR_assemble(fields)

async def KaWsaR_major_login_one(session, acct, idx, total, sem, region="BD", lang="en"):
    async with sem:
        hdrs = {
            "User-Agent":      UA_UNITY,
            "Accept":          "*/*",
            "Accept-Encoding": "deflate, gzip",
            "Authorization":   "Bearer ",
            "X-Ga":            "v1 1",
            "X-Ga-Sv":         str(int(time.time())),
            "Releaseversion":  RELEASE_VERSION,
            "Content-Type":    "application/x-www-form-urlencoded",
            "X-Unity-Version": UNITY_VERSION,
        }
        plaintext = KaWsaR_build_major_login_body(acct, region, lang)
        enc_body  = KaWsaR_aes_enc(plaintext)

        for attempt in range(1, MAX_ATTEMPTS + 1):
            try:
                async with session.post(
                    f"https://{LOGIN_HOST}/MajorLogin",
                    headers=hdrs, data=enc_body,
                    timeout=aiohttp.ClientTimeout(total=REQUEST_TIMEOUT, connect=8.0),
                ) as resp:
                    raw    = await resp.read()
                    status = resp.status
            except Exception:
                await asyncio.sleep(0.3 * attempt); continue

            if status != 200 or len(raw) < 64:
                await asyncio.sleep(0.3 * attempt); continue

            dec, mode = KaWsaR_decode_response(raw)
            if not dec:
                await asyncio.sleep(0.3 * attempt); continue

            acct["jwt_token"]    = dec.get(8, "")
            acct["region"]       = dec.get(2, "")
            acct["_ml_url"]      = dec.get(10, "")
            acct["_ml_enc_body"] = enc_body
            return True
        return False

async def KaWsaR_get_login_data_one(session, acct, idx, total, sem, cycle):
    async with sem:
        if not acct.get("jwt_token") or not acct.get("_ml_url"):
            acct["online_ip"] = ""
            acct["chat_ip"]   = ""
            return False

        base = acct["_ml_url"]
        if base.endswith("/MajorLogin"):
            base = base[:-len("/MajorLogin")]
        url = f"{base}/GetLoginData"

        hdrs = {
            "Authorization":   f"Bearer {acct['jwt_token']}",
            "User-Agent":      UA_UNITY,
            "Accept":          "*/*",
            "Accept-Encoding": "deflate, gzip",
            "X-Unity-Version": UNITY_VERSION,
            "X-GA":            "v1 1",
            "ReleaseVersion":  RELEASE_VERSION,
            "Content-Type":    "application/x-www-form-urlencoded",
            "Connection":      "Keep-Alive",
        }

        for attempt in range(1, MAX_ATTEMPTS + 1):
            try:
                async with session.post(
                    url, headers=hdrs, data=acct["_ml_enc_body"],
                    timeout=aiohttp.ClientTimeout(total=REQUEST_TIMEOUT, connect=8.0),
                ) as resp:
                    raw    = await resp.read()
                    status = resp.status
            except Exception:
                await asyncio.sleep(0.3 * attempt); continue

            if status != 200 or not raw:
                await asyncio.sleep(0.3 * attempt); continue

            dec, mode = KaWsaR_decode_response(raw)
            if not dec:
                await asyncio.sleep(0.3 * attempt); continue

            acct["online_ip"] = str(dec.get(14, ""))
            acct["chat_ip"]   = str(dec.get(32, ""))

            return True

        acct["online_ip"] = ""
        acct["chat_ip"]   = ""
        return False

BIO_TEXT = "[b]IG:[FF3333]@fir.w1thr4za.[00BFFF]TG:@brrajaff28"

async def KaWsaR_change_bio(session, acct, idx, total):
    jwt = acct.get("jwt_token", "")
    if not jwt:
        acct["bio"] = ""
        return False

    base = acct.get("_ml_url", "")
    if not base:
        acct["bio"] = ""
        return False

    for suffix in ("/MajorLogin", "/GetLoginData"):
        if base.endswith(suffix):
            base = base[:-len(suffix)]
            break

    url = f"{base}/UpdateSocialBasicInfo"

    fields = {
        5:  "",
        6:  "",
        8:  str(BIO_TEXT),
        9:  1,
        11: "",
        12: "",
        16: "",
    }
    body = KaWsaR_aes_enc(KaWsaR_assemble(fields))

    hdrs = {
        "Accept":          "*/*",
        "Authorization":   f"Bearer {jwt}",
        "Content-Type":    "application/x-www-form-urlencoded",
        "ReleaseVersion":  RELEASE_VERSION,
        "User-Agent":      UA_UNITY,
        "X-GA":            "v1 1",
        "X-GA-SV":         str(int(time.time())),
        "X-Unity-Version": UNITY_VERSION,
    }

    status = 0
    raw = b""
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            async with session.post(
                url, headers=hdrs, data=body,
                timeout=aiohttp.ClientTimeout(total=REQUEST_TIMEOUT, connect=8.0),
            ) as resp:
                raw    = await resp.read()
                status = resp.status
        except Exception:
            await asyncio.sleep(0.3 * attempt)
            continue
        break

    if status == 200:
        applied = BIO_TEXT
        try:
            dec, _mode = KaWsaR_decode_response(raw)
            if dec:
                inner = dec.get(1, {})
                if isinstance(inner, dict):
                    got = str(inner.get(9, "") or "")
                    if got:
                        applied = got
        except Exception:
            pass
        acct["bio"] = applied
        return True

    text = raw.decode("utf-8", errors="ignore") if raw else ""
    reason = None
    for code, msg in (
        ("DIRTY_NAME",   "dirty_name"),
        ("INVALID_NAME", "invalid_name"),
        ("INVALID_TOKEN","invalid_jwt"),
        ("EXPIRED",      "jwt_expired"),
    ):
        if code in text:
            reason = msg
            break

    err_msg = reason if reason else f"HTTP {status}"
    acct["bio"] = ""
    return False

async def KaWsaR_send_payload(session, acct, path, fields, idx, total, step_name):
    jwt = acct.get("jwt_token", "")
    if not jwt: return None

    base = acct.get("_ml_url", "")
    if not base: return None
    for suffix in ("/MajorLogin", "/GetLoginData"):
        if base.endswith(suffix):
            base = base[:-len(suffix)]
            break
            
    url = f"{base}{path}"
    body = KaWsaR_aes_enc(KaWsaR_assemble(fields))

    hdrs = {
        "User-Agent":      UA_UNITY,
        "Accept":          "*/*",
        "Authorization":   f"Bearer {jwt}",
        "X-GA":            "v1 1",
        "X-GA-SV":         str(int(time.time())),
        "ReleaseVersion":  RELEASE_VERSION,
        "Content-Type":    "application/x-www-form-urlencoded",
        "X-Unity-Version": UNITY_VERSION,
    }

    try:
        async with session.post(
            url, headers=hdrs, data=body,
            timeout=aiohttp.ClientTimeout(total=REQUEST_TIMEOUT, connect=8.0),
        ) as resp:
            raw = await resp.read()
            status = resp.status
    except Exception as e:
        return None

    if status != 200:
        return None

    dec, _ = KaWsaR_decode_response(raw)
    return dec

async def KaWsaR_post_endpoint(session, acct, endpoint, fields, idx, total, step_name):
    jwt = acct.get("jwt_token", "")
    if not jwt: return None
    
    base = acct.get("_ml_url", "")
    if not base: return None
    if "://" in base:
        parsed = urllib.parse.urlparse(base)
        base = f"{parsed.scheme}://{parsed.netloc}"
    else:
        base = base.split("/")[0]
        base = f"https://{base}"
        
    url = f"{base}{endpoint}"
    body = KaWsaR_aes_enc(KaWsaR_assemble(fields))
    
    hdrs = {
        "Accept": "*/*",
        "Authorization": f"Bearer {jwt}",
        "Content-Type": "application/x-www-form-urlencoded",
        "ReleaseVersion": RELEASE_VERSION,
        "User-Agent": UA_UNITY,
        "X-GA": "v1 1",
        "X-GA-SV": str(int(time.time())),
        "X-Unity-Version": UNITY_VERSION,
    }
    
    try:
        async with session.post(url, headers=hdrs, data=body, timeout=aiohttp.ClientTimeout(total=REQUEST_TIMEOUT, connect=8.0)) as resp:
            raw = await resp.read()
            status = resp.status
    except Exception as e:
        return None
        
    if status != 200:
        return None
        
    dec, _ = KaWsaR_decode_response(raw, min_fields=1)
    return dec

async def KaWsaR_choose_emote(session, acct, idx, total):
    acct["emote_equipped"] = "909000001"
    fields = {"6": {"1": 1, "2": 909000001}}
    await KaWsaR_post_endpoint(session, acct, "/ChooseEmote", fields, idx, total, "S8.1")

async def KaWsaR_give_account_newbie_roles(session, acct, idx, total):
    fields = {1: 3}
    await KaWsaR_post_endpoint(session, acct, "/GiveAccountNewbieRoles", fields, idx, total, "S8.2")

async def KaWsaR_claim_avatar_proficiency_award(session, acct, idx, total):
    fields = {1: 102000007, 2: 1}
    await KaWsaR_post_endpoint(session, acct, "/ClaimAvatarProficiencyAward", fields, idx, total, "S8.3")

async def KaWsaR_choose_head_pic(session, acct, idx, total):
    acct["avatar_id"] = "902000030"
    fields = {1: 902000030}
    await KaWsaR_post_endpoint(session, acct, "/ChooseHeadPic", fields, idx, total, "S8.4")

async def KaWsaR_select_preset_loadout(session, acct, idx, total):
    acct["character_equipped"] = "102000037"
    fields = {
        "1": {"1": 102000037},
        "2": {
            "1": 102000037,
            "2": {"0": ""},
            "3": {"88": "c6258a20"},
            "4": {"0": 0}
        },
        "6": {
            "1": {
                "1": 1,
                "2": 101000011,
                "3": {"1": 3, "2": 4106},
                "6": "PRESET 1"
            }
        },
        "11": 1
    }
    await KaWsaR_post_endpoint(session, acct, "/SelectPresetLoadout", fields, idx, total, "S8.5")

async def KaWsaR_claim_fresh_signin_rewards(session, acct, idx, total):
    fields = {1: 1}
    dec = await KaWsaR_post_endpoint(session, acct, "/ClaimFreshSigninRewards", fields, idx, total, "S8.6")
    if dec:
        try:
            bag_id = str(dec[1][1][1])
            acct["bag_id"] = bag_id
            return bag_id
        except Exception:
            pass
    return None

async def KaWsaR_choose_game_bag_show(session, acct, idx, total, bag_id):
    if not bag_id:
        return
    fields = {1: bag_id}
    await KaWsaR_post_endpoint(session, acct, "/ChooseGameBagShow", fields, idx, total, "S8.7")

async def KaWsaR_run_post_bio_sequence(session, acct, idx, total):
    await KaWsaR_choose_emote(session, acct, idx, total)
    await KaWsaR_give_account_newbie_roles(session, acct, idx, total)
    await KaWsaR_claim_avatar_proficiency_award(session, acct, idx, total)
    await KaWsaR_choose_head_pic(session, acct, idx, total)
    await KaWsaR_select_preset_loadout(session, acct, idx, total)
    
    bag_id = await KaWsaR_claim_fresh_signin_rewards(session, acct, idx, total)
    await KaWsaR_choose_game_bag_show(session, acct, idx, total, bag_id)

def KaWsaR_record_from(acct: dict) -> dict:
    return {
        "Account_name":       acct.get("account_name", ""),
        "Account_uid":        acct.get("account_uid", ""),
        "uid":                acct.get("uid", ""),
        "Password":           acct.get("password", ""),
        "Access_token":       acct.get("access_token", ""),
        "Refresh_token":      acct.get("refresh_token", ""),
        "Expiry_time":        acct.get("expiry_time", 0),
        "Expires_in":         acct.get("expires_in", 0),
        "Open_id":            acct.get("open_id", ""),
        "Jwt_token":          acct.get("jwt_token", ""),
        "Device_id":          acct.get("device_id", ""),
        "Region":             acct.get("region", ""),
        "Choosenewbiechoise": acct.get("choosenewbiechoise", ""),
        "Online_ip":          acct.get("online_ip", ""),
        "Chat_ip":            acct.get("chat_ip", ""),
        "Datadome":           acct.get("datadome_cookie", ""),
        "Account_ip":         acct.get("account_ip", ""),
        "Bio":                acct.get("bio", ""),
        "Bag_id":             acct.get("bag_id", ""),
        "Avatar_id":          acct.get("avatar_id", ""),
        "Emote_equipped":     acct.get("emote_equipped", ""),
        "Character_equipped": acct.get("character_equipped", ""),
        "_credit":            CREDIT,
    }

def KaWsaR_load_existing() -> list:
    if not os.path.exists(OUTPUT_JSON):
        return []
    try:
        with open(OUTPUT_JSON, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        if isinstance(data, dict) and isinstance(data.get("accounts"), list):
            return data["accounts"]
        if isinstance(data, dict) and isinstance(data.get("accounts"), dict):
            return list(data["accounts"].values())
    except Exception:
        pass
    return []

async def KaWsaR_save_accounts_json(new_accounts: list):
    async with _ok_lock:
        existing = KaWsaR_load_existing()
        before   = len(existing)

        for a in new_accounts:
            if not a.get("account_uid") and not a.get("uid"):
                continue
            existing.append(KaWsaR_record_from(a))

        payload = {
            "_credit":   CREDIT,
            "_owner":    "KaWsaR | x64",
            "_telegram": "@kawsar449x",
            "_tag":      "LIVE-AUTO-UPDATE GUEST ACC GEN + DATADOME",
            "_count":    len(existing),
            "_last_run": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "accounts":  existing,
        }

        with open(OUTPUT_JSON, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, ensure_ascii=False, indent=2)

        with open(OUTPUT_TXT, "w", encoding="utf-8") as fh:
            fh.write(f"# {CREDIT}\n")
            fh.write(f"# total accounts: {len(existing)}\n")
            fh.write("# Account_uid|uid|password|account_name|open_id|"
                     "access_token|refresh_token|jwt_token|device_id|region|newbie|"
                     "online_ip|chat_ip|datadome|account_ip|bio|bag_id|avatar_id|emote_equipped|character_equipped\n")
            for rec in existing:
                fh.write(
                    f"{rec.get('Account_uid','')}|{rec.get('uid','')}|"
                    f"{rec.get('Password','')}|{rec.get('Account_name','')}|"
                    f"{rec.get('Open_id','')}|{rec.get('Access_token','')}|"
                    f"{rec.get('Refresh_token','')}|{rec.get('Jwt_token','')}|"
                    f"{rec.get('Device_id','')}|{rec.get('Region','')}|"
                    f"{rec.get('Choosenewbiechoise','')}|{rec.get('Online_ip','')}|"
                    f"{rec.get('Chat_ip','')}|{rec.get('Datadome','')}|"
                    f"{rec.get('Account_ip','')}|{rec.get('Bio','')}|"
                    f"{rec.get('Bag_id','')}|{rec.get('Avatar_id','')}|"
                    f"{rec.get('Emote_equipped','')}|{rec.get('Character_equipped','')}\n"
                )

async def KaWsaR_choose_region_one(session, acct, idx, total, sem, region="BD"):
    async with sem:
        if not acct.get("jwt_token"):
            return False

        url = f"https://{LOGIN_HOST}/ChooseRegion"
        fields = {1: region}
        enc = KaWsaR_aes_enc(KaWsaR_assemble(fields))

        hdrs = {
            "User-Agent": UA_UNITY,
            "Accept": "*/*",
            "Accept-Encoding": "deflate, gzip",
            "Authorization": f"Bearer {acct['jwt_token']}",
            "X-Ga": "v1 1",
            "X-Ga-Sv": str(int(time.time())),
            "Releaseversion": RELEASE_VERSION,
            "Content-Type": "application/x-www-form-urlencoded",
            "X-Unity-Version": UNITY_VERSION,
            "Connection": "Keep-Alive",
            "Host": LOGIN_HOST
        }

        try:
            async with session.post(url, headers=hdrs, data=enc, timeout=aiohttp.ClientTimeout(total=15)) as resp:
                if resp.status == 200:
                    return True
                else:
                    return False
        except Exception as e:
            return False

async def KaWsaR_process_one_account(session, idx, total, dd_sem, s1_sem, s2_sem, s3_sem, s4_sem, s5_sem, s6_sem, cycle, region="BD", lang="en"):
    dd_cookie = await KaWsaR_gen_datadome_cookie(session, idx, dd_sem)
    if not dd_cookie:
        return None

    account_ip = KaWsaR_random_ip(region)

    reg = await KaWsaR_guest_register_one(session, idx, total, s1_sem, dd_cookie, account_ip)
    if not reg: return None
    acct = {**reg, "datadome_cookie": dd_cookie, "account_ip": account_ip}

    ok = await KaWsaR_token_grant_one(session, acct, idx, total, s2_sem, dd_cookie, account_ip)
    if not ok: return None

    ok = await KaWsaR_major_register_one(session, acct, idx, total, s3_sem, region, lang)
    if not ok: return None

    await KaWsaR_choose_newbie_one(session, acct, idx, total, s4_sem, region)

    login_ok = await KaWsaR_major_login_one(session, acct, idx, total, s5_sem, region, lang)

    if login_ok:
        await KaWsaR_choose_region_one(session, acct, idx, total, s5_sem, region)

        if not acct.get("_ml_url"):
            await asyncio.sleep(1.5)
            await KaWsaR_major_login_one(session, acct, idx, total, s5_sem, region, lang)

    await KaWsaR_get_login_data_one(session, acct, idx, total, s6_sem, cycle)

    await KaWsaR_change_bio(session, acct, idx, total)

    await KaWsaR_run_post_bio_sequence(session, acct, idx, total)

    async with _box_lock:
        _box_counter["n"] += 1
        KaWsaR_print_account_box(_box_counter["n"], total, cycle, KaWsaR_record_from(acct))

    return acct

async def KaWsaR_run_one_batch(session, cycle: int, batch_size: int, region: str, lang: str) -> list:

    dd_sem = asyncio.Semaphore(DD_CONCURRENCY)
    s1_sem = asyncio.Semaphore(REG_CONCURRENCY)
    s2_sem = asyncio.Semaphore(REG_CONCURRENCY)
    s3_sem = asyncio.Semaphore(MR_CONCURRENCY)
    s4_sem = asyncio.Semaphore(CNC_CONCURRENCY)
    s5_sem = asyncio.Semaphore(ML_CONCURRENCY)
    s6_sem = asyncio.Semaphore(GD_CONCURRENCY)

    tasks = [
        KaWsaR_process_one_account(
            session, i + 1, batch_size,
            dd_sem, s1_sem, s2_sem, s3_sem, s4_sem, s5_sem, s6_sem,
            cycle, region, lang
        )
        for i in range(batch_size)
    ]

    results  = await asyncio.gather(*tasks)
    accounts = [r for r in results if r]

    return accounts

async def KaWsaR_main():
    banner_colored = f"\033[96m{BANNER}\033[0m"
    print(banner_colored)

    print("\n\033[95mSelect Target Region:\033[0m")
    print("\033[96m1: BD    2: IND   3: ID    4: MENA  5: SG    6: TH    7: EU\033[0m")
    print("\033[96m8: BR    9: US    10: NA   11: SAC  12: TW   13: PK   14: ME\033[0m")
    choice = input("\n\033[95mEnter choice (1-14) [default: 1]:\033[0m ").strip()

    selected_region = REGIONS.get(choice, "BD")
    selected_lang = REGION_LANG.get(selected_region, "en")

    print(f"\n\033[96m[+] Selected Region: {selected_region} | Language: {selected_lang}\033[0m\n")

    KaWsaR_apply_live_config(selected_region, selected_lang)

    connector = aiohttp.TCPConnector(
        limit=128,
        limit_per_host=64,
        ssl=False,
        ttl_dns_cache=300,
        use_dns_cache=True,
        enable_cleanup_closed=True,
    )

    total_all_time = 0
    cycle = 0

    async with aiohttp.ClientSession(connector=connector) as session:
        global _reg_limit_printed
        while not _running["stop"]:
            cycle += 1
            _reg_limit_printed = False
            try:
                accounts = await KaWsaR_run_one_batch(session, cycle, BATCH_SIZE, selected_region, selected_lang)
            except Exception:
                accounts = []

            if accounts:
                await KaWsaR_save_accounts_json(accounts)
                total_all_time += len(accounts)

            await asyncio.sleep(CYCLE_SLEEP)











# ---- KAWSAR PAYLOAD V3 (auto-patched) ----
# New MajorLogin/GetLoginData payload format per user's spec.
# - New field values, new field 102 (9 bytes), field 107 = string, field 108 = GGRE blob
# - GetLoginData adds 90="Oran", 91="31", 99="0", 103=1
# - 2nd MajorLogin after ChooseRegion (fixes GetLoginData 500)
# - clientbp.ppmainecoonghj.com hardcoded for GetLoginData + equips
# - Only MajorLogin & GetLoginData print responses

KAWSAR_CBP_HOST = "clientbp.ppmainecoonghj.com"
KAWSAR_CBP_URL  = "https://clientbp.ppmainecoonghj.com"

KAWSAR_FIELD_108_HEX = (
    "474752450101010082020000243aa1bf13554be33f0200f6d1767341689308bc"
    "b2ea6977a24ad323be3aad7b0f970045730779eb3f10f98ec4545e7fc20809af"
    "d8b9ac72e102d368fd113c6fdf63de2e115e752baf5f9de63ba60fcfad85e322"
    "d3b8f43f0acf550f20197c806017da72975385ac1b7b60af2a62d17c2cdd4d00"
    "bd79ba4f3ee333332f616c8ac050469ca0da21d28f747dfc1f4341d4cde7dc5a"
    "5b68077ae3193ce4b5af27f051136e7e89730aba2eee8815a8543347bbbb1cd2"
    "bec50fea4f3854a446515374517da113d03a6d5ba41fa40e92a210818dc16330"
    "162541af3cfbb64f959294ddfaffb6a2786008888443b5b62de9a66f935dfcb8"
    "131549899b44ba189660b994e37b05e11f1e6c8a87382334c77c5e6dc12dded7"
    "bdedb9162a20c67b8a68cd796eee4b1d4ccba7afbfb4f333dbd8c2e1244026b9"
    "3dceeb1e105c3ab5b8fc8a81b621a2fa4bb5c6ce3419f5f4a774a5d36d6e4f5a"
    "b1696320b06f00d15df1708f97c45d74fa320492ef57f3efecdc9a2c55e72f42"
    "3db2d801f0c2601f1d4840bd25154d8343af2213fdef18a0e8d8b3465e25a9c7"
    "d53fe048ba8df26ce698a67ae0417f44dd5f0a4800b191e335189b63a9a2e861"
    "bb2906a8965f7c600d2cd30fdc7f3ff76ca3a665236af3d8468e7e97abff75e7"
    "fa5c777e06f94fb7dec27e5895dbb1482c5edac0d152dc2980ca67861198eb4f"
    "c98192a460a4e84f36301bcda484ba20c7732a525581407670ca265c5515971f"
    "44a50b58f0ea226e0a6c787c471d8159933b973781354425723baba8ac941f92"
    "3980b361db944ae691bad32f7cfc0985516e102c9d6f8beab6952eda6109c423"
    "1439f2962a1698b9d5340b25d7c54eeeb3181f29727d5eea11d841344d22accc"
    "0c1fee17e91899dce883bcf1dde6860d8b8954925bd592014865185ac7fd86b4"
    "04189baaea684a857d98ed4b3ea0c2a7f8cdf3d86825"
)


def _kws_print_response(title, url, status, raw, dec=None, extra=""):
    return
    size = len(raw) if isinstance(raw, (bytes, bytearray, str)) else 0
    color = "\033[92m" if 200 <= status < 300 else "\033[91m"
    print(f"\n\033[90m┌── {title} ─────────────────────────────────\033[0m", flush=True)
    print(f"\033[90m│\033[0m POST {url}", flush=True)
    print(f"\033[90m│\033[0m Status: {color}{status}\033[0m  Size: \033[96m{size}\033[0m bytes", flush=True)
    if extra:
        print(f"\033[90m│\033[0m {extra}", flush=True)
    if dec:
        print(f"\033[90m│\033[0m Decoded fields: {sorted(dec.keys())[:30]}", flush=True)
    elif raw:
        try:
            txt = raw.decode("utf-8", errors="replace")
            if len(txt) > 800:
                txt = txt[:800] + f"...<+{len(txt)-800}>"
            if any(ord(c) < 32 and c not in "\t\n\r" for c in txt[:200]):
                txt = raw[:300].hex() + "..."
        except Exception:
            txt = raw[:300].hex()
        print(f"\033[90m│\033[0m Body: {txt}", flush=True)
    print("\033[90m└────────────────────────────────────────────\033[0m", flush=True)


def KaWsaR_build_major_login_body(acct, region="BD", lang="en", login_data=False):
    """Build new payload. login_data=True adds GetLoginData extras (90,91,99,103)."""
    device_id    = acct.get("device_id") or KaWsaR_gen_device_id()
    open_id      = acct.get("open_id", "")
    access_token = acct.get("access_token", "")
    platform     = str(acct.get("platform", "4"))

    fields = {
        3:   str(datetime.now())[:-7],
        4:   "free fire",
        5:   1,
        7:   "1.132.21",
        8:   "Android OS 10 / API-29 (QKQ1.190910.002/V12.5.3.0.QFGMIXM)",
        9:   "Handheld",
        10:  "Banglalink",
        11:  "WIFI",
        12:  1625,
        13:  750,
        14:  "480",
        15:  "ARM64 FP ASIMD AES | 2208 | 8",
        16:  3736,
        17:  "Adreno (TM) 512",
        18:  "OpenGL ES 3.2 V@415.0 (GIT@389f9e1, I4b4012dc33, 1605186217) (Date:11/12/20)",
        19:  device_id,
        20:  "103.123.168.247",
        21:  "en",
        22:  str(open_id),
        23:  platform,
        24:  "Handheld",
        25:  "Xiaomi Redmi Note 7",
        26:  "BD",
        29:  str(access_token),
        30:  1,
        41:  "Banglalink",
        42:  "WIFI",
        57:  "7428b253defc164018c604a1ebbfebdf",
        60:  51013,
        61:  5607,
        62:  3471,
        63:  10,
        64:  5751,
        65:  51013,
        66:  5751,
        67:  51013,
        73:  2,
        74:  "/data/app/com.dts.freefireth-nEgDZj5QvYYPnCotpnFl8A==/lib/arm64",
        76:  1,
        77:  "2005116b63d621a3d42d55a46afff998|/data/app/com.dts.freefireth-nEgDZj5QvYYPnCotpnFl8A==/base.apk",
        78:  3,
        79:  2,
        81:  "64",
        83:  "2019121489",
        86:  "OpenGLES2",
        87:  3071,
        88:  int(platform),
        92:  8643,
        93:  "android",
        94:  "KqsHT0ON/tZL2/nZlhh0IpPba+i/fp/yRzmQMPDHXf3mvkLFBQrsme6WHtOLXga9MRCt7wXdiOEuyfWvj0kHjjpmth0=",
        95:  1111107,
        96:  '{"cur_rate":null,"support_etc2":false}',
        97:  1,
        98:  1,
        99:  platform,
        100: platform,
        102: bytes.fromhex("165d4d15560a0f0537"),
        104: 2910,
        105: 1,
        106: "https://dl-bs.ggpolarbear.com/live/ABHotUpdates/|https://core-bs.ggpolarbear.com/live/ABHotUpdates/|6a424c8e961f5b2ca2bb70259b5a2685",
        107: "1.d730388340c30660",
        108: bytes.fromhex(KAWSAR_FIELD_108_HEX),
    }

    if login_data:
        fields[90]  = "Oran"
        fields[91]  = "31"
        fields[99]  = "0"
        fields[103] = 1

    return KaWsaR_assemble(fields)


async def KaWsaR_major_login_one(session, acct, idx, total, sem, region="BD", lang="en"):
    async with sem:
        url = f"https://{LOGIN_HOST}/MajorLogin"
        for attempt in range(1, MAX_ATTEMPTS + 1):
            hdrs = {
                "User-Agent":      UA_UNITY,
                "Accept":          "*/*",
                "Accept-Encoding": "deflate, gzip",
                "Authorization":   "Bearer ",
                "X-Ga":            "v1 1",
                "X-Ga-Sv":         str(int(time.time())),
                "Releaseversion":  RELEASE_VERSION,
                "Content-Type":    "application/x-www-form-urlencoded",
                "X-Unity-Version": UNITY_VERSION,
            }
            plaintext = KaWsaR_build_major_login_body(acct, region, lang)
            enc_body  = KaWsaR_aes_enc(plaintext)
            try:
                async with session.post(
                    url, headers=hdrs, data=enc_body,
                    timeout=aiohttp.ClientTimeout(total=REQUEST_TIMEOUT, connect=8.0),
                ) as resp:
                    raw    = await resp.read()
                    status = resp.status
            except Exception as e:
                print(f"\033[93m[MajorLogin #{idx}] attempt {attempt} EXC: {e!r}\033[0m", flush=True)
                await asyncio.sleep(0.3 * attempt)
                continue

            if status != 200 or len(raw) < 64:
                _kws_print_response(f"MajorLogin #{idx} (attempt {attempt})", url, status, raw)
                await asyncio.sleep(0.3 * attempt)
                continue

            dec, _ = KaWsaR_decode_response(raw)
            if not dec:
                _kws_print_response(f"MajorLogin #{idx} (attempt {attempt})", url, status, raw, extra="DECODE FAILED")
                await asyncio.sleep(0.3 * attempt)
                continue

            jwt   = dec.get(8, "") or ""
            mlurl = dec.get(10, "") or ""
            if jwt and not isinstance(jwt, str):
                jwt = str(jwt)

            _kws_print_response(f"MajorLogin #{idx} (attempt {attempt})", url, status, raw, dec=dec,
                                extra=f"jwt={len(jwt) if jwt else 0}B")

            if jwt:
                if not mlurl:
                    mlurl = f"https://{LOGIN_HOST}/MajorLogin"
                acct["jwt_token"]    = jwt
                acct["region"]       = region
                acct["_ml_url"]      = mlurl
                acct["_ml_enc_body"] = enc_body
                return True

            await asyncio.sleep(0.3 * attempt)
        return False


async def KaWsaR_get_login_data_one(session, acct, idx, total, sem, cycle):
    async with sem:
        jwt = acct.get("jwt_token", "")
        if not jwt:
            acct["online_ip"] = ""
            acct["chat_ip"]   = ""
            return False

        region = (acct.get("selected_region") or acct.get("region") or "BD").upper()
        acct_for_login = dict(acct)
        acct_for_login["access_token"] = jwt
        plaintext = KaWsaR_build_major_login_body(acct_for_login, region=region, login_data=True)
        enc_body  = KaWsaR_aes_enc(plaintext)

        url = f"{KAWSAR_CBP_URL}/GetLoginData"
        hdrs = {
            "Host":            KAWSAR_CBP_HOST,
            "User-Agent":      KAWSAR_ML_UA,
            "Accept":          "*/*",
            "Accept-Encoding": "deflate, gzip",
            "Authorization":   f"Bearer {jwt}",
            "X-GA":            "v1 1",
            "ReleaseVersion":  KAWSAR_ML_RELEASE_VER,
            "Content-Type":    "application/octet-stream",
            "X-Unity-Version": KAWSAR_ML_UNITY_VER,
        }

        for attempt in range(1, MAX_ATTEMPTS + 1):
            try:
                async with session.post(
                    url, headers=hdrs, data=enc_body,
                    timeout=aiohttp.ClientTimeout(total=REQUEST_TIMEOUT, connect=8.0),
                ) as resp:
                    raw    = await resp.read()
                    status = resp.status
            except Exception as e:
                print(f"\033[93m[GetLoginData #{idx}] attempt {attempt} EXC: {e!r}\033[0m", flush=True)
                await asyncio.sleep(0.3 * attempt)
                continue

            if status != 200 or len(raw) < 32:
                _kws_print_response(f"GetLoginData #{idx} (attempt {attempt})", url, status, raw)
                await asyncio.sleep(0.3 * attempt)
                continue

            dec = None
            for off in (0, 64, 65, 48, 32, 8, 16):
                if off >= len(raw):
                    continue
                cand = KaWsaR_try(raw[off:])
                if cand and len(cand) >= 1:
                    dec = cand
                    break
            if not dec:
                dec, _ = KaWsaR_decode_response(raw)

            _kws_print_response(f"GetLoginData #{idx} (attempt {attempt})", url, status, raw, dec=dec)
            if not dec:
                await asyncio.sleep(0.3 * attempt)
                continue

            acct["online_ip"] = str(dec.get(14, ""))
            acct["chat_ip"]   = str(dec.get(32, ""))
            return True

        acct["online_ip"] = ""
        acct["chat_ip"]   = ""
        return False


async def KaWsaR_change_bio(session, acct, idx, total):
    jwt = acct.get("jwt_token", "")
    if not jwt:
        acct["bio"] = ""
        return False

    url = f"{KAWSAR_CBP_URL}/UpdateSocialBasicInfo"
    fields = {5: "", 6: "", 8: str(BIO_TEXT), 9: 1, 11: "", 12: "", 16: ""}
    body = KaWsaR_aes_enc(KaWsaR_assemble(fields))

    hdrs = {
        "Host":            KAWSAR_CBP_HOST,
        "Accept":          "*/*",
        "Authorization":   f"Bearer {jwt}",
        "Content-Type":    "application/x-www-form-urlencoded",
        "ReleaseVersion":  KAWSAR_ML_RELEASE_VER,
        "User-Agent":      KAWSAR_ML_UA,
        "X-GA":            "v1 1",
        "X-GA-SV":         str(int(time.time())),
        "X-Unity-Version": KAWSAR_ML_UNITY_VER,
    }

    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            async with session.post(
                url, headers=hdrs, data=body,
                timeout=aiohttp.ClientTimeout(total=REQUEST_TIMEOUT, connect=8.0),
            ) as resp:
                raw = await resp.read()
                status = resp.status
            if status == 200:
                acct["bio"] = BIO_TEXT
                return True
        except Exception:
            pass
        await asyncio.sleep(0.3 * attempt)

    acct["bio"] = ""
    return False


async def KaWsaR_send_payload(session, acct, path, fields, idx, total, step_name):
    jwt = acct.get("jwt_token", "")
    if not jwt:
        return None
    url = f"{KAWSAR_CBP_URL}{path}"
    body = KaWsaR_aes_enc(KaWsaR_assemble(fields))
    hdrs = {
        "Host":            KAWSAR_CBP_HOST,
        "User-Agent":      KAWSAR_ML_UA,
        "Accept":          "*/*",
        "Authorization":   f"Bearer {jwt}",
        "X-GA":            "v1 1",
        "X-GA-SV":         str(int(time.time())),
        "ReleaseVersion":  KAWSAR_ML_RELEASE_VER,
        "Content-Type":    "application/x-www-form-urlencoded",
        "X-Unity-Version": KAWSAR_ML_UNITY_VER,
    }
    try:
        async with session.post(
            url, headers=hdrs, data=body,
            timeout=aiohttp.ClientTimeout(total=REQUEST_TIMEOUT, connect=8.0),
        ) as resp:
            raw = await resp.read()
            status = resp.status
    except Exception:
        return None
    if status != 200:
        return None
    dec, _ = KaWsaR_decode_response(raw)
    return dec


async def KaWsaR_post_endpoint(session, acct, endpoint, fields, idx, total, step_name):
    jwt = acct.get("jwt_token", "")
    if not jwt:
        return None
    url = f"{KAWSAR_CBP_URL}{endpoint}"
    body = KaWsaR_aes_enc(KaWsaR_assemble(fields))
    hdrs = {
        "Host":            KAWSAR_CBP_HOST,
        "Accept":          "*/*",
        "Authorization":   f"Bearer {jwt}",
        "Content-Type":    "application/x-www-form-urlencoded",
        "ReleaseVersion":  KAWSAR_ML_RELEASE_VER,
        "User-Agent":      KAWSAR_ML_UA,
        "X-GA":            "v1 1",
        "X-GA-SV":         str(int(time.time())),
        "X-Unity-Version": KAWSAR_ML_UNITY_VER,
    }
    try:
        async with session.post(
            url, headers=hdrs, data=body,
            timeout=aiohttp.ClientTimeout(total=REQUEST_TIMEOUT, connect=8.0),
        ) as resp:
            raw = await resp.read()
            status = resp.status
    except Exception:
        return None
    if status != 200:
        return None
    dec, _ = KaWsaR_decode_response(raw, min_fields=1)
    return dec


async def KaWsaR_process_one_account(session, idx, total, dd_sem, s1_sem, s2_sem,
                                     s3_sem, s4_sem, s5_sem, s6_sem, cycle,
                                     region="BD", lang="en"):
    dd_cookie = await KaWsaR_gen_datadome_cookie(session, idx, dd_sem)
    if not dd_cookie:
        return None

    account_ip = KaWsaR_random_ip(region)

    reg = await KaWsaR_guest_register_one(session, idx, total, s1_sem, dd_cookie, account_ip)
    if not reg:
        return None
    acct = {**reg, "datadome_cookie": dd_cookie, "account_ip": account_ip,
            "selected_region": region}

    ok = await KaWsaR_token_grant_one(session, acct, idx, total, s2_sem, dd_cookie, account_ip)
    if not ok:
        return None

    ok = await KaWsaR_major_register_one(session, acct, idx, total, s3_sem, region, lang)
    if not ok:
        return None

    await KaWsaR_choose_newbie_one(session, acct, idx, total, s4_sem, region)

    # MajorLogin #1
    login_ok = await KaWsaR_major_login_one(session, acct, idx, total, s5_sem, region, lang)
    if not login_ok:
        return None

    # ChooseRegion
    await KaWsaR_choose_region_one(session, acct, idx, total, s5_sem, region)

    # 2nd MajorLogin AFTER ChooseRegion — gets fresh JWT bound to region
    await asyncio.sleep(0.5)
    login_ok2 = await KaWsaR_major_login_one(session, acct, idx, total, s5_sem, region, lang)
    if not login_ok2:
        return None

    # GetLoginData with fresh JWT
    await KaWsaR_get_login_data_one(session, acct, idx, total, s6_sem, cycle)

    # Bio + equips
    await KaWsaR_change_bio(session, acct, idx, total)
    await KaWsaR_run_post_bio_sequence(session, acct, idx, total)

    async with _box_lock:
        _box_counter["n"] += 1
        KaWsaR_print_account_box(_box_counter["n"], total, cycle, KaWsaR_record_from(acct))

    return acct

# ---- END KAWSAR PAYLOAD V3 ----


# ═══════════════════════════════════════════════════════════════════════════
#  GEN.PY STYLE INTERACTIVE CLI & MENU (PORTED TO OB56 ASYNC PIPELINE)
# ═══════════════════════════════════════════════════════════════════════════
class C:
    CYAN='\033[96m'; BLUE='\033[94m'; GREEN='\033[92m'
    WHITE='\033[97m'; DIM='\033[2m'; BOLD='\033[1m'; END='\033[0m'

DEFAULT_GEN_COUNT = 4
DEFAULT_REGION = "BD"

def loading_animation(text):
    chars = "◐◓◑◒"
    for _ in range(10):
        for char in chars:
            sys.stdout.write(f"\r{C.CYAN}[{char}] {C.WHITE}{text}{C.END}")
            sys.stdout.flush()
            time.sleep(0.03)
    sys.stdout.write(f"\r{C.GREEN}[✓] {C.WHITE}{text} {C.END}\n")

def type_writer(text, color=C.CYAN, delay=0.03):
    for char in text:
        sys.stdout.write(f"{color}{char}{C.END}")
        sys.stdout.flush()
        time.sleep(delay)
    print()

def _banner_art():
    return [C.BOLD + C.BLUE + ln + C.END for ln in [
        "██████╗ ██████╗ ██╗   ██╗    ████████╗███████╗ █████╗ ███╗   ███╗",
        "██╔════╝██╔════╝ ██║   ██║    ╚══██╔══╝██╔════╝██╔══██╗████╗ ████║",
        "██║     ██║  ███╗██║   ██║       ██║   █████╗  ███████║██╔████╔██║",
        "██║     ██║   ██║██║   ██║       ██║   ██╔══╝  ██╔══██║██║╚██╔╝██║",
        "╚██████╗╚██████╔╝╚██████╔╝       ██║   ███████╗██║  ██║██║ ╚═╝ ██║",
        " ╚═════╝ ╚═════╝  ╚═════╝        ╚═╝   ╚══════╝╚═╝  ╚═╝╚═╝     ╚═╝",
    ]]

def print_banner():
    sys.stdout.write("\033[2J\033[H")
    for line in _banner_art():
        sys.stdout.write(line + "\033[K\n")
    sys.stdout.write(f"{C.BLUE}╔══════════════════════════════════════════════════╗{C.END}\033[K\n")
    sys.stdout.write(f"{C.BLUE}║{C.BOLD}{C.WHITE}  KaWsaR x64 — GEN.PY CLI EDITION (OB56)        {C.END}{C.BLUE}║{C.END}\033[K\n")
    sys.stdout.write(f"{C.BLUE}║{C.CYAN}   DataDome | Live Config | Bio | Auto Equip     {C.BLUE}║{C.END}\033[K\n")
    sys.stdout.write(f"{C.BLUE}╚══════════════════════════════════════════════════╝{C.END}\033[K\n")
    sys.stdout.write(f"{C.DIM}────────────────────────────────────────────────────{C.END}\033[K\n")
    sys.stdout.flush()


async def _gen_one_account_clean(session, idx, total, region, lang):
    sem = asyncio.Semaphore(1)
    dd_cookie = await KaWsaR_gen_datadome_cookie(session, idx, sem)
    if not dd_cookie:
        return None
    account_ip = KaWsaR_random_ip(region)
    reg = await KaWsaR_guest_register_one(session, idx, total, sem, dd_cookie, account_ip)
    if not reg:
        return None
    acct = {**reg, "datadome_cookie": dd_cookie, "account_ip": account_ip, "selected_region": region}

    ok = await KaWsaR_token_grant_one(session, acct, idx, total, sem, dd_cookie, account_ip)
    if not ok:
        return None

    ok = await KaWsaR_major_register_one(session, acct, idx, total, sem, region, lang)
    if not ok:
        return None

    await KaWsaR_choose_newbie_one(session, acct, idx, total, sem, region)

    login_ok = await KaWsaR_major_login_one(session, acct, idx, total, sem, region, lang)
    if not login_ok:
        return None

    await KaWsaR_choose_region_one(session, acct, idx, total, sem, region)
    await asyncio.sleep(0.5)
    login_ok2 = await KaWsaR_major_login_one(session, acct, idx, total, sem, region, lang)
    if not login_ok2:
        return None

    await KaWsaR_get_login_data_one(session, acct, idx, total, sem, 1)
    bio_ok = await KaWsaR_change_bio(session, acct, idx, total)
    acct["_bio_ok"] = bool(bio_ok)
    await KaWsaR_run_post_bio_sequence(session, acct, idx, total)
    return acct


async def _reactivate_one_account(session, rec, idx, total, region, lang):
    sem = asyncio.Semaphore(1)
    uid = str(rec.get("uid") or "").strip()
    pwd = str(rec.get("Password") or rec.get("password") or "").strip()
    if not uid or not pwd:
        return False
    dd_cookie = rec.get("Datadome") or await KaWsaR_gen_datadome_cookie(session, idx, sem)
    account_ip = rec.get("Account_ip") or KaWsaR_random_ip(region)
    acct = {
        "uid": uid,
        "password": pwd,
        "account_uid": str(rec.get("Account_uid") or rec.get("ingame_uid") or ""),
        "account_name": str(rec.get("Account_name") or rec.get("name") or ""),
        "datadome_cookie": dd_cookie,
        "account_ip": account_ip,
        "selected_region": region,
    }
    ok = await KaWsaR_token_grant_one(session, acct, idx, total, sem, dd_cookie, account_ip)
    if not ok:
        return False
    login_ok = await KaWsaR_major_login_one(session, acct, idx, total, sem, region, lang)
    if not login_ok:
        return False
    await KaWsaR_choose_region_one(session, acct, idx, total, sem, region)
    await asyncio.sleep(0.5)
    login_ok2 = await KaWsaR_major_login_one(session, acct, idx, total, sem, region, lang)
    if not login_ok2:
        return False
    await KaWsaR_get_login_data_one(session, acct, idx, total, sem, 1)
    await KaWsaR_change_bio(session, acct, idx, total)
    await KaWsaR_run_post_bio_sequence(session, acct, idx, total)
    return True


async def _run_generate_flow(region, lang, count):
    KaWsaR_apply_live_config(region, lang)
    connector = aiohttp.TCPConnector(limit=64, limit_per_host=32, ssl=False, enable_cleanup_closed=True)
    accounts = []
    failed = 0
    async with aiohttp.ClientSession(connector=connector) as session:
        for i in range(1, count + 1):
            loading_animation(f"Generating + Activating {i}/{count} ({region})...")
            try:
                acc = await _gen_one_account_clean(session, i, count, region, lang)
            except Exception:
                acc = None
            if acc:
                accounts.append(acc)
                bio_ok = "YES" if acc.get("_bio_ok") else "NO"
                bio_txt = (acc.get("bio") or "-")[:29]
                bag = acc.get("bag_id") or "-"
                print(f"""
{C.BLUE}╔══════════════════════════════════════════════════╗
{C.BLUE}║ {C.CYAN}ACCOUNT {i} FULLY ACTIVATED!{C.BLUE}
{C.BLUE}╠══════════════════════════════════════════════════╣
{C.BLUE}║ {C.WHITE}NAME        : {C.CYAN}{str(acc.get('account_name','-')):<29}
{C.BLUE}║ {C.WHITE}UID         : {C.CYAN}{str(acc.get('uid','-')):<29}
{C.BLUE}║ {C.WHITE}PASSWORD    : {C.CYAN}{str(acc.get('password','-')):<29}
{C.BLUE}║ {C.WHITE}INGAME UID  : {C.CYAN}{str(acc.get('account_uid','-')):<29}
{C.BLUE}║ {C.WHITE}REGION      : {C.CYAN}{region:<29}
{C.BLUE}║ {C.WHITE}ONLINE      : {C.CYAN}{str(acc.get('online_ip') or 'N/A'):<29}
{C.BLUE}║ {C.WHITE}BIO STATUS  : {C.CYAN}{bio_ok:<29}
{C.BLUE}║ {C.WHITE}BIO TEXT    : {C.CYAN}{bio_txt:<29}
{C.BLUE}║ {C.WHITE}BAG ID      : {C.CYAN}{str(bag):<29}
{C.BLUE}║ {C.WHITE}STATUS      : {C.GREEN}FULLY ACTIVATED{C.END}{C.BLUE}
{C.BLUE}╚══════════════════════════════════════════════════╝{C.END}
""")
            else:
                failed += 1
                print(f"{C.BLUE}╔══════════════════════════════════════════════════╗{C.END}")
                print(f"{C.BLUE}║ {C.DIM}✗ ACCOUNT {i} FAILED!{C.BLUE}                        ║{C.END}")
                print(f"{C.BLUE}╚══════════════════════════════════════════════════╝{C.END}\n")
    if accounts:
        await KaWsaR_save_accounts_json(accounts)
    print(f"{C.DIM}─────────────────────────────────────────────────{C.END}")
    type_writer(f"✓ GENERATED    : {len(accounts)}", C.GREEN, 0.03)
    type_writer(f"✓ BIO OK       : {sum(1 for a in accounts if a.get('_bio_ok'))}", C.GREEN, 0.03)
    type_writer(f"✗ FAILED       : {failed}", C.DIM, 0.03)
    type_writer(f"✓ SAVED TO {OUTPUT_JSON} & {OUTPUT_TXT}", C.CYAN, 0.03)


async def _run_reactivate_flow(accounts, region, lang):
    KaWsaR_apply_live_config(region, lang)
    connector = aiohttp.TCPConnector(limit=64, limit_per_host=32, ssl=False, enable_cleanup_closed=True)
    success = 0
    failed = 0
    async with aiohttp.ClientSession(connector=connector) as session:
        for i, rec in enumerate(accounts, 1):
            loading_animation(f"Activating Account {i}/{len(accounts)}...")
            try:
                ok = await _reactivate_one_account(session, rec, i, len(accounts), region, lang)
            except Exception:
                ok = False
            name = rec.get("Account_name") or rec.get("name") or "Unknown"
            uid = rec.get("uid") or "-"
            ingame_uid = rec.get("Account_uid") or rec.get("ingame_uid") or "-"
            if ok:
                success += 1
                print(f"""
{C.BLUE}╔══════════════════════════════════════════════════╗
{C.BLUE}║ {C.CYAN}ACCOUNT {i} FULLY ACTIVATED!{C.BLUE}
{C.BLUE}╠══════════════════════════════════════════════════╣
{C.BLUE}║ {C.WHITE}NAME        : {C.CYAN}{name}
{C.BLUE}║ {C.WHITE}UID         : {C.CYAN}{uid}
{C.BLUE}║ {C.WHITE}INGAME UID  : {C.CYAN}{ingame_uid}
{C.BLUE}║ {C.WHITE}REGION      : {C.CYAN}{region}
{C.BLUE}║ {C.WHITE}STATUS      : {C.GREEN}BIO OK | EQUIP OK
{C.BLUE}╚══════════════════════════════════════════════════╝{C.END}
""")
            else:
                failed += 1
                print(f"""
{C.BLUE}╔══════════════════════════════════════════════════╗
{C.BLUE}║ {C.DIM}ACCOUNT {i} ACTIVATION FAILED!{C.BLUE}
{C.BLUE}╠══════════════════════════════════════════════════╣
{C.BLUE}║ {C.WHITE}NAME        : {C.CYAN}{name}
{C.BLUE}║ {C.WHITE}UID         : {C.CYAN}{uid}
{C.BLUE}║ {C.WHITE}STATUS      : {C.DIM}ACTIVATED: NO
{C.BLUE}╚══════════════════════════════════════════════════╝{C.END}
""")
    print(f"{C.DIM}─────────────────────────────────────────────────{C.END}")
    type_writer(f"✓ ACTIVATED: {success}", C.GREEN, 0.03)
    type_writer(f"✗ FAILED: {failed}", C.DIM, 0.03)


def generate_accounts_menu():
    regions = list(REGION_LANG.keys())
    print(f"\n{C.BLUE}╔══════════════════════════════════════════════════╗{C.END}")
    print(f"{C.BLUE}║{C.CYAN}        KaWsaR x64 — FAST GENERATE (OB56)        {C.BLUE}║{C.END}")
    print(f"{C.BLUE}╠══════════════════════════════════════════════════╣{C.END}")
    print(f"{C.BLUE}║{C.WHITE}  Available: {C.CYAN}{', '.join(regions[:9])}{C.BLUE}║{C.END}")
    print(f"{C.BLUE}║{C.WHITE}             {C.CYAN}{', '.join(regions[9:])}{C.BLUE}║{C.END}")
    print(f"{C.BLUE}║{C.WHITE}  Default:   {C.CYAN}{DEFAULT_REGION}{C.BLUE}                          ║{C.END}")
    print(f"{C.BLUE}╚══════════════════════════════════════════════════╝{C.END}")

    choice = input(f"{C.BLUE}  ➤ {C.WHITE}Enter Region: {C.CYAN}").strip().upper()
    region = DEFAULT_REGION if not choice or choice not in regions else choice
    lang = REGION_LANG.get(region, "en")

    print(f"\n{C.BLUE}╔══════════════════════════════════════════════════╗{C.END}")
    print(f"{C.BLUE}║{C.CYAN}           ENTER GENERATION COUNT                 {C.BLUE}║{C.END}")
    print(f"{C.BLUE}╠══════════════════════════════════════════════════╣{C.END}")
    print(f"{C.BLUE}║{C.WHITE}  Default:   {C.CYAN}{DEFAULT_GEN_COUNT}{C.BLUE}                             ║{C.END}")
    print(f"{C.BLUE}╚══════════════════════════════════════════════════╝{C.END}")

    count_str = input(f"{C.BLUE}  ➤ {C.WHITE}Enter Acc Count: {C.CYAN}").strip()
    try:
        count = int(count_str) if count_str else DEFAULT_GEN_COUNT
        if count < 1:
            count = DEFAULT_GEN_COUNT
    except Exception:
        count = DEFAULT_GEN_COUNT

    print(f"\n{C.DIM}─────────────────────────────────────────────────{C.END}")
    print(f"{C.GREEN}[✓] {C.WHITE}Region: {C.CYAN}{region} ({lang}){C.END}")
    print(f"{C.GREEN}[✓] {C.WHITE}Generating {C.CYAN}{count}{C.WHITE} (OB56 + BIO + EQUIP)...{C.END}")
    print(f"{C.DIM}─────────────────────────────────────────────────{C.END}\n")

    asyncio.run(_run_generate_flow(region, lang, count))


def load_and_activate_menu():
    accounts = KaWsaR_load_existing()
    if not accounts:
        print(f"{C.BLUE}[!] No accounts found in {OUTPUT_JSON}{C.END}")
        return

    print(f"\n{C.BLUE}╔══════════════════════════════════════════════════╗{C.END}")
    print(f"{C.BLUE}║{C.CYAN}         KaWsaR x64 LOAD & ACTIVATE               {C.BLUE}║{C.END}")
    print(f"{C.BLUE}╠══════════════════════════════════════════════════╣{C.END}")
    print(f"{C.BLUE}║{C.WHITE}  Total Accounts: {C.CYAN}{len(accounts)}{C.BLUE}                        ║{C.END}")
    print(f"{C.BLUE}╚══════════════════════════════════════════════════╝{C.END}")

    region = input(f"{C.BLUE}  ➤ {C.WHITE}Enter Region for Activation: {C.CYAN}").strip().upper()
    if region not in REGION_LANG:
        region = DEFAULT_REGION
    lang = REGION_LANG.get(region, "en")

    print(f"\n{C.DIM}─────────────────────────────────────────────────{C.END}")
    print(f"{C.GREEN}[✓] {C.WHITE}Activating {C.CYAN}{len(accounts)}{C.WHITE} ({region})...{C.END}")
    print(f"{C.DIM}─────────────────────────────────────────────────{C.END}\n")

    asyncio.run(_run_reactivate_flow(accounts, region, lang))


def view_saved_accounts_menu():
    accounts = KaWsaR_load_existing()
    if not accounts:
        print(f"{C.BLUE}[!] No accounts found in {OUTPUT_JSON}{C.END}")
        return
    print(f"\n{C.BLUE}╔══════════════════════════════════════════════════╗{C.END}")
    print(f"{C.BLUE}║{C.CYAN}       SAVED ACCOUNTS ({len(accounts)})                     {C.BLUE}║{C.END}")
    print(f"{C.BLUE}╠══════════════════════════════════════════════════╣{C.END}")
    for i, acc in enumerate(accounts, 1):
        name = str(acc.get("Account_name") or acc.get("name") or "Unknown")[:20]
        bio = "BIO" if acc.get("Bio") else "---"
        reg = str(acc.get("Region") or acc.get("region") or "?")[:4]
        uid = str(acc.get("uid") or "-")[:12]
        print(f"{C.BLUE}║{C.WHITE} {i:03d}. {C.CYAN}{name:<20} {C.WHITE}{reg:<4} {C.DIM}{uid:<12} {C.GREEN}{bio:<4}{C.BLUE}║{C.END}")
    print(f"{C.BLUE}╚══════════════════════════════════════════════════╝{C.END}\n")


def main_cli():
    print_banner()
    while True:
        print(f"\n{C.BLUE}╔══════════════════════════════════════════════════╗{C.END}")
        print(f"{C.BLUE}║{C.CYAN}        KaWsaR x64 — GEN.PY CLI EDITION           {C.BLUE}║{C.END}")
        print(f"{C.BLUE}╠══════════════════════════════════════════════════╣{C.END}")
        print(f"{C.BLUE}║{C.WHITE}  [1] {C.CYAN}GENERATE + FULL ACTIVATE (OB56/Bio)     {C.BLUE}║{C.END}")
        print(f"{C.BLUE}║{C.WHITE}  [2] {C.CYAN}LOAD & RE-ACTIVATE ACCOUNTS             {C.BLUE}║{C.END}")
        print(f"{C.BLUE}║{C.WHITE}  [3] {C.CYAN}VIEW SAVED ACCOUNTS                     {C.BLUE}║{C.END}")
        print(f"{C.BLUE}║{C.WHITE}  [0] {C.DIM}EXIT                                    {C.BLUE}║{C.END}")
        print(f"{C.BLUE}╚══════════════════════════════════════════════════╝{C.END}")

        choice = input(f"{C.BLUE}  ➤ {C.WHITE}Select Option (0-3): {C.CYAN}").strip()
        if choice == "1":
            generate_accounts_menu()
        elif choice == "2":
            load_and_activate_menu()
        elif choice == "3":
            view_saved_accounts_menu()
        elif choice == "0":
            print(f"\n{C.BLUE}  [!] Exiting...{C.END}")
            break
        else:
            print(f"{C.BLUE}  [!] Invalid Option!{C.END}")


if __name__ == "__main__":
    try:
        main_cli()
    except KeyboardInterrupt:
        _running["stop"] = True
        print(f"\n{C.BLUE}[!] Cancelled{C.END}")
    except Exception as e:
        import traceback
        traceback.print_exc()
        sys.exit(1)