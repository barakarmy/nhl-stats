"""
telegram_picks.py – jauni Picks → Telegram kanāls / grupa (21.12.2026).

Kā tas strādā
  1. prognozes_arhivs.py, saglabājot jaunus picks vēsturē (sezonas/picks_arhivs.csv), katram jaunajam pick sagatavo ziņu
     (pick + spēles apskats: uzvaras varbūtības, sagaidāmie vārti, totāls, vārtsargi, tiesneši) un ieraksta to rindā
     telegram_rinda.json (repozitorijā netiek saglabāts).
  2. Darbplūsma (odds.yml / goalies.yml) PĒC veiksmīgas saglabāšanas GitHub palaiž:  python telegram_picks.py --sutit
     → ziņas tiek nosūtītas un rinda iztukšota. Ja saglabāšana neizdevās, nekas netiek sūtīts (nākamajā palaišanā pick
     tiks saglabāts un nosūtīts tad) – tāpēc viens pick tiek nosūtīts tikai vienreiz.

Iestatījumi (GitHub: Settings → Secrets and variables → Actions → New repository secret)
  TELEGRAM_BOT_TOKEN – bota žetons no @BotFather
  TELEGRAM_CHAT_ID   – kanāla / grupas ID (piem. -1001234567890); kā to atrast – skat. --chat-id
Ja kāda nav, sūtīšana tiek izlaista (darbplūsma neapstājas).

Komandrinda
  python telegram_picks.py --sutit     → nosūta rindu (telegram_rinda.json)
  python telegram_picks.py --tests     → nosūta testa ziņu (pārbauda žetonu un chat ID)
  python telegram_picks.py --chat-id   → parāda čatus, kuros bots pēdējā laikā saņēmis ziņas (lai atrastu TELEGRAM_CHAT_ID)
"""
import html
import json
import os
import sys
from datetime import datetime, timezone

BASE = os.path.dirname(os.path.abspath(__file__))
RINDA = os.path.join(BASE, "telegram_rinda.json")
LIETOTNE = "https://nhl-stats-lv.streamlit.app/predictions?view=picks"
TIRGI = {"1x2": "Regulation 1X2", "ml": "Winner (incl. OT)", "tot": "Total (incl. OT)", "pm": "±1.5 (incl. OT)"}
BK = {"pinnacle": "Pinnacle", "betfair_ex_eu": "Betfair", "betsson": "Betsson", "nordicbet": "NordicBet", "unibet_eu": "Unibet",
      "williamhill": "William Hill", "onexbet": "1xBet", "matchbook": "Matchbook", "everygame": "Everygame", "marathonbet": "Marathonbet",
      "coolbet": "Coolbet", "betonlineag": "BetOnline", "tipico_de": "Tipico", "sport888": "888sport", "betanysports": "BetAnything"}
ST_ZIME = {"Confirmed": "✓", "Expected": "(expected)"}


def _p(x):
    return f"{float(x) * 100:.0f}%"


def veidot_zinu(r, info):
    """Ziņas teksts (Telegram HTML) vienam pick. r – picks arhīva rinda (dict); info – spēles apskats no prognozes_arhivs.py."""
    e = lambda s: html.escape(str(s))                                                   # noqa: E731
    sak = datetime.fromisoformat(str(r["sakums_utc"]).replace("Z", "+00:00"))
    try:
        from zoneinfo import ZoneInfo
        sak_lv = sak.astimezone(ZoneInfo("Europe/Riga"))
    except Exception:                                                                    # noqa: BLE001
        sak_lv = sak
    h, a = r["majas"], r["viesi"]
    rindas = [
        "🏒 <b>NEW PICK</b>",
        f"<b>{e(a)} @ {e(h)}</b> · {sak_lv:%a %d %b %H:%M} (Riga)",
        "",
        f"✅ <b>{e(r['izvele'])}</b> @ <b>{float(r['koef']):.2f}</b> ({e(BK.get(str(r['bukmeikers']), r['bukmeikers']))})"
        + (f" · Pinnacle {float(r['koef_pin']):.2f}" if r.get("koef_pin") not in (None, "") and str(r.get("koef_pin")) != "nan" else ""),
        f"{e(TIRGI.get(r['tirgus'], r['tirgus']))}",
        f"EV <b>{float(r['ev']) * 100:+.1f}%</b> · stake <b>{float(r['likme_pct']) * 100:.1f}%</b> of bankroll",
        f"Model {_p(r['p_modelis'])} · Decision {_p(r['p_lemums'])} · Market {_p(r['p_tirgus'])}",
    ]
    if info:
        rindas += ["", "<b>Game preview</b>"]
        if info.get("ml"):
            rindas.append(f"Win incl. OT: {e(a)} {_p(info['ml']['2'])} · {e(h)} {_p(info['ml']['1'])}")
        if info.get("x12"):
            x = info["x12"]
            rindas.append(f"Regulation: {e(a)} {_p(x['2'])} · draw {_p(x['X'])} · {e(h)} {_p(x['1'])}")
        if info.get("lh") is not None:
            rindas.append(f"Expected goals (regulation): {e(a)} {info['la']:.2f} – {e(h)} {info['lh']:.2f} (total {info['lh'] + info['la']:.2f})")
        if info.get("tot_linija") is not None and info.get("over") is not None:
            rindas.append(f"Total {info['tot_linija']:g} (incl. OT): over {_p(info['over'])} · under {_p(1 - info['over'])}")
        vg = [f"{e(k)} {e(v)} {ST_ZIME.get(s, '(not confirmed)')}" for k, v, s in info.get("vartsargi", []) if v]
        if vg:
            rindas.append("Goalies: " + " · ".join(vg))
        if info.get("tiesnesi"):
            rindas.append("Referees: " + e(", ".join(info["tiesnesi"])))
        if info.get("ticamiba"):
            rindas.append(f"Model confidence: {e({'Augsta': 'high', 'Vidēja': 'medium', 'Zema': 'low'}.get(info['ticamiba'], info['ticamiba']))}")
    rindas += ["", f'<a href="{LIETOTNE}">All picks</a> · <i>Statistical model, not betting advice.</i>']
    return "\n".join(rindas)


def pievienot_rindai(zinas):
    """Pievieno ziņas rindai (telegram_rinda.json)."""
    if not zinas:
        return
    esosas = []
    if os.path.exists(RINDA):
        try:
            with open(RINDA, encoding="utf-8") as f:
                esosas = json.load(f)
        except (OSError, ValueError):
            esosas = []
    with open(RINDA, "w", encoding="utf-8") as f:
        json.dump(esosas + list(zinas), f, ensure_ascii=False, indent=1)


def _iestatijumi():
    return os.environ.get("TELEGRAM_BOT_TOKEN", "").strip(), os.environ.get("TELEGRAM_CHAT_ID", "").strip()


def sutit(teksts, token, chat):
    import requests
    try:
        r = requests.post(f"https://api.telegram.org/bot{token}/sendMessage",
                          data={"chat_id": chat, "text": teksts, "parse_mode": "HTML", "disable_web_page_preview": "true"}, timeout=20)
        if r.status_code == 200 and r.json().get("ok"):
            return True
        print(f"Telegram: HTTP {r.status_code} – {r.json().get('description', '') if r.headers.get('content-type', '').startswith('application/json') else ''}")
    except Exception as ex:                                                              # noqa: BLE001
        print(f"Telegram: {type(ex).__name__}")                                          # žetons netiek izdrukāts
    return False


def main():
    token, chat = _iestatijumi()
    if "--chat-id" in sys.argv:
        if not token:
            print("Nav TELEGRAM_BOT_TOKEN.")
            return 1
        import requests
        d = requests.get(f"https://api.telegram.org/bot{token}/getUpdates", timeout=20).json()
        cati = {}
        for u in d.get("result", []):
            for k in ("message", "channel_post", "my_chat_member", "edited_message"):
                c = (u.get(k) or {}).get("chat")
                if c:
                    cati[c["id"]] = f"{c.get('type')} · {c.get('title') or c.get('username') or ''}"
        print("\n".join(f"{i}  {t}" for i, t in cati.items()) or "Nav ziņu – uzraksti kanālā/grupā jebkuru ziņu un mēģini vēlreiz.")
        return 0
    if not token or not chat:
        print("Telegram: nav TELEGRAM_BOT_TOKEN vai TELEGRAM_CHAT_ID – sūtīšana izlaista.")
        return 0
    if "--tests" in sys.argv:
        ok = sutit(f"✅ Ice Math picks bot is connected · {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC", token, chat)
        print("Testa ziņa nosūtīta." if ok else "Testa ziņu nosūtīt neizdevās.")
        return 0 if ok else 1
    if not os.path.exists(RINDA):
        print("Telegram: jaunu picks nav.")
        return 0
    with open(RINDA, encoding="utf-8") as f:
        zinas = json.load(f)
    neizdevas = [z for z in zinas if not sutit(z, token, chat)]
    print(f"Telegram: nosūtīti {len(zinas) - len(neizdevas)} no {len(zinas)} picks.")
    if neizdevas:
        with open(RINDA, "w", encoding="utf-8") as f:
            json.dump(neizdevas, f, ensure_ascii=False, indent=1)
    else:
        os.remove(RINDA)
    return 0


if __name__ == "__main__":
    sys.exit(main())
