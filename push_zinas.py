"""
push_zinas.py – ziņas telefonā (Web Push) bez ārēja pakalpojuma (kopš v1.1.187).

Kā tas strādā
  1) Telefonā, Ice Math lietotnē (sākuma ekrāna ikona, repozitorijs nhl-ikona), lietotājs nospiež "Turn on". Pārlūks izsniedz šī telefona
     "abonementu": pakalpojuma adresi (Google, Mozilla vai Apple serveris) un divas šifrēšanas atslēgas.
  2) Lietotne to saglabā privātajā Gist (fantasy_zinas.json) – turpat, kur fantasy iestatījumi. Publiskajā repozitorijā tā nav.
  3) fantasy_zinas.py (darbplūsma goalies.yml, ik 30 min vakarā) vai poga "Send a test" nošifrē ziņu šim telefonam un nosūta uz pakalpojuma adresi.

Šifrēšana: RFC 8291 (aes128gcm) – pakalpojums ziņas saturu izlasīt nevar. Sūtītāja apliecinājums: RFC 8292 (VAPID, ES256) – atslēgu pāris,
ko lietotne pirmajā reizē izveido pati un glabā tajā pašā privātajā Gist.

Vajadzīga tikai bibliotēka cryptography (requirements.txt). Bez tās pārējā lietotne strādā, tikai ziņu telefonā nav (GATAVS = False).
"""
import base64
import hashlib
import hmac
import json
import os
import struct
import time
import urllib.error
import urllib.request
from urllib.parse import urlsplit

try:
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import ec, utils
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    GATAVS = True
except ImportError:
    GATAVS = False

# Pārlūku ziņu pakalpojumi. Adresi iedod pārlūks, tāpēc serveris drīkst sūtīt tikai uz šiem (nevis uz jebkuru adresi, ko kāds iedod).
PAKALPOJUMI = ("fcm.googleapis.com", "jmt17.google.com", ".push.services.mozilla.com", ".push.apple.com", ".notify.windows.com")
SUTITAJS = "https://barakarmy.github.io/nhl-ikona/"          # VAPID "sub": kur meklēt sūtītāju (Apple bez tā ziņas nepieņem)
MAKS_GARUMS = 3000                                           # baiti; pakalpojumi pieņem līdz 4096 kopā ar šifrēšanas galveni


def b64(b):
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode("ascii")


def no_b64(s):
    s = str(s or "")
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def jaunas_atslegas():
    """Sūtītāja (VAPID) atslēgu pāris: {"priv": …, "pub": …} (base64url; pub – 65 baiti, tieši tā to prasa pārlūks)."""
    k = ec.generate_private_key(ec.SECP256R1())
    return {"priv": b64(k.private_numbers().private_value.to_bytes(32, "big")), "pub": b64(_publiska(k))}


def _publiska(k):
    return k.public_key().public_bytes(serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint)


def _privata(priv):
    return ec.derive_private_key(int.from_bytes(no_b64(priv), "big"), ec.SECP256R1())


def der_atslegas(v):
    """Vai saglabātais atslēgu pāris ir derīgs (abas daļas ir un sader)."""
    try:
        return GATAVS and b64(_publiska(_privata(v["priv"]))) == v["pub"]
    except Exception:                                        # noqa: BLE001
        return False


def der_adrese(e):
    """Vai adrese ir pārlūka ziņu pakalpojums (https un zināms serveris)."""
    try:
        u = urlsplit(str(e))
    except ValueError:
        return False
    if os.environ.get("NHL_PUSH_TESTS") == "1" and u.hostname in ("127.0.0.1", "localhost"):      # tikai lokāliem testiem
        return True
    h = u.hostname or ""
    return u.scheme == "https" and u.port in (None, 443) and any(h == p or (p[0] == "." and h.endswith(p)) for p in PAKALPOJUMI)


def der_abonements(a):
    """Vai abonements ir lietojams: zināms pakalpojums, 65 baitu publiskā atslēga un 16 baitu noslēpums."""
    try:
        p = no_b64(a["p"])
        return der_adrese(a["e"]) and len(a["e"]) < 1200 and len(p) == 65 and p[0] == 4 and len(no_b64(a["a"])) == 16
    except Exception:                                        # noqa: BLE001
        return False


def zime(e):
    """Īsa zīme telefonam (adreses vietā): to drīkst likt lapā un žurnālā."""
    return hashlib.sha256(str(e).encode("utf-8")).hexdigest()[:12]


def _hkdf(sals, ikm, info, n):
    return hmac.new(hmac.new(sals, ikm, hashlib.sha256).digest(), info + b"\x01", hashlib.sha256).digest()[:n]


def sifret(dati, p256dh, auth, _priv=None, _sals=None):
    """RFC 8291: dati (baiti) → šifrēts saturs (aes128gcm). _priv un _sals – tikai pārbaudei ar standarta piemēru."""
    ua, noslepums = no_b64(p256dh), no_b64(auth)
    k = _privata(_priv) if _priv else ec.generate_private_key(ec.SECP256R1())
    es, sals = _publiska(k), _sals or os.urandom(16)
    kopigs = k.exchange(ec.ECDH(), ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), ua))
    ikm = _hkdf(noslepums, kopigs, b"WebPush: info\x00" + ua + es, 32)
    cek, nonce = _hkdf(sals, ikm, b"Content-Encoding: aes128gcm\x00", 16), _hkdf(sals, ikm, b"Content-Encoding: nonce\x00", 12)
    return sals + struct.pack(">IB", 4096, len(es)) + es + AESGCM(cek).encrypt(nonce, dati + b"\x02", None)


def vapid(adrese, atsl, tagad=None):
    """RFC 8292: galvene Authorization šai pakalpojuma adresei (derīga 12 stundas)."""
    u = urlsplit(adrese)
    j = lambda x: b64(json.dumps(x, separators=(",", ":")).encode("utf-8"))      # noqa: E731
    t = j({"typ": "JWT", "alg": "ES256"}) + "." + j({"aud": f"{u.scheme}://{u.netloc}", "exp": int(tagad or time.time()) + 12 * 3600, "sub": SUTITAJS})
    r, s = utils.decode_dss_signature(_privata(atsl["priv"]).sign(t.encode("ascii"), ec.ECDSA(hashes.SHA256())))
    return f'vapid t={t}.{b64(r.to_bytes(32, "big") + s.to_bytes(32, "big"))}, k={atsl["pub"]}'


def sutit(abonements, zina, atsl, ttl=3600, tema=""):
    """Nosūta ziņu ({"t": virsraksts, "b": teksts, "p": lapa, …}) uz vienu telefonu. Atgriež ("ok" | "beidzies" | "kluda", paskaidrojums).
    "beidzies" – telefonā ziņas izslēgtas vai ikona noņemta: šo abonementu vairs nelietot."""
    if not GATAVS:
        return "kluda", "cryptography is not installed"
    if not der_abonements(abonements):
        return "kluda", "unknown push service"
    dati = json.dumps(zina, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    if len(dati) > MAKS_GARUMS:
        return "kluda", "message too long"
    g = {"TTL": str(int(max(0, ttl))), "Urgency": "high", "Content-Encoding": "aes128gcm", "Content-Type": "application/octet-stream",
         "Authorization": vapid(abonements["e"], atsl), "User-Agent": "nhl-stats"}
    if tema:                                                 # telefons bez tīkla: nepiegādāto iepriekšējo ziņu ar to pašu tēmu aizstāj šī
        g["Topic"] = b64(hashlib.sha256(tema.encode("utf-8")).digest())[:32]
    rq = urllib.request.Request(abonements["e"], data=sifret(dati, abonements["p"], abonements["a"]), headers=g, method="POST")
    try:
        with urllib.request.urlopen(rq, timeout=15) as r:
            return "ok", str(r.status)
    except urllib.error.HTTPError as ex:
        return ("beidzies" if ex.code in (404, 410) else "kluda"), str(ex.code)
    except Exception as ex:                                  # noqa: BLE001
        return "kluda", type(ex).__name__
