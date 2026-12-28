"""
xg.py – paredzamo vārtu (xG) modelis no metienu datiem (metieni.py).

xG = varbūtība, ka neblokēts metiens kļūs par vārtiem, pēc tā, NO KURIENES un KĀ tas izdarīts:
attālums un leņķis, metiena veids, atlēciens, ātrais uzbrukums, sastāvs (5v5 / vairākums / mazākums).
Metieni tukšos vārtos un metienu sērija netiek iekļauti (tie neko nepasaka par komandu vai vārtsargu stiprumu);
tukšajiem vārtiem ir atsevišķs vienkāršs modelis (tuksu_xg), lai spēlētājam var parādīt arī visu metienu kopsummu.

Divi modeļi vienā failā (sezonas/vesture/xg_modelis.json):
  "tabulas" (kopš 28.12.2026) – precīzais. Metiena iespēja = σ(b0 + Σ tabula[grupa]): katra grupa ir 2–4 pazīmes, sadalītas intervālos. Atšķirībā no vecā
      katram metiena veidam ir sava attāluma un leņķa līkne, un atlēcienam ņem vērā, cik sen bija iepriekšējais metiens un cik tālu ripa
      pārvietojās uz sāniem (vārtsargs vēl nav paspējis pārbīdīties). Aprēķinam vajag tikai numpy; visus metienus dod kopā (vajag iepriekšējo metienu).
  "koef" – vecā loģistiskā regresija; paliek kā rezerve (vecākam kodam vai tabulai bez vajadzīgajām kolonnām).
Pārbaude uz neredzētas 2025/26 sezonas: log loss 0,2237 → 0,2177, AUC 0,745 → 0,764.

Lokāli (reizi sezonā, pēc metienu vēstures lejupielādes; precīzajam modelim vajag pip install scikit-learn):
    python xg.py --apmacit
→ apmāca uz visām DB sezonām, izņemot pēdējo, pārbauda uz pēdējās (log loss un AUC pret vienkāršu bāzi),
  tad apmāca gala modeli uz visām sezonām → sezonas/vesture/xg_modelis.json

Izmantošana: xg_varbutibas(metieni, modelis) un spelu_xg(metieni) – komandu xG un vārtsargu vārti pret paredzamajiem.
"""
import json
import math
import os
import sys

import numpy as np
import pandas as pd

BASE = os.path.dirname(os.path.abspath(__file__))
MODELA_FAILS = os.path.join(BASE, "sezonas", "vesture", "xg_modelis.json")
VEIDI = ["wrist", "snap", "slap", "backhand", "tip-in", "deflected", "wrap-around", "bat", "poke", "between-legs", "cradle"]
SASTAVI = ["PP", "SH", "EV"]                         # 5v5 = bāze


def _skaitlis(s, d=0.0):
    return pd.to_numeric(s, errors="coerce").fillna(d)


def pazimes(m):
    """Metienu tabula → pazīmju matrica (numpy) un nosaukumi."""
    att = _skaitlis(m["attalums"], 35.0).clip(1, 100).to_numpy()
    len_ = _skaitlis(m["lenkis"], 30.0).clip(0, 90).to_numpy()
    kol = {
        "const": np.ones(len(m)),
        "att": att / 10, "att2": (att / 10) ** 2, "log_att": np.log(att),
        "lenkis": len_ / 10, "lenkis2": (len_ / 10) ** 2, "att_x_lenkis": att / 10 * len_ / 10,
        "atleciens": _skaitlis(m["atleciens"]).to_numpy(), "atrais": _skaitlis(m["atrais"]).to_numpy(),
    }
    kol["atleciens_x_lenkis"] = kol["atleciens"] * len_ / 10
    veids = m["veids"].astype(str).str.lower()
    for v in VEIDI:
        kol[f"veids_{v}"] = (veids == v).astype(float).to_numpy()
    sastavs = m["sastavs"].astype(str)
    for s_ in SASTAVI:
        kol[f"sastavs_{s_}"] = (sastavs == s_).astype(float).to_numpy()
    nos = list(kol)
    return np.column_stack([kol[n] for n in nos]), nos


MODELA_KOL = ["game_id", "period", "period_type", "komanda", "pretinieks", "varti", "attalums", "lenkis", "veids", "atleciens", "atrais", "tuksi",
              "sastavs", "vartsargs",                 # (v1.1.162) metieni.csv kolonnas, kas vajadzīgas xG un prognožu modelim
              "sek", "x", "y", "saviem", "pretiniekiem"]      # (v1.1.181) precīzajam modelim


def _derigi_maska(m):
    return (_skaitlis(m["tuksi"]) == 0) & (m["period_type"].astype(str) != "SO") & m["attalums"].notna()


def derigi(m):
    """Metieni, kas izmantojami xG: bez tukšajiem vārtiem, bez metienu sērijas, ar koordinātām."""
    return m[_derigi_maska(m)]


# ---------------------------------------------------------------- precīzais modelis (v1.1.181): summējamas tabulas
TAB_KOL = {"game_id", "period", "komanda", "sek", "x", "y", "saviem", "pretiniekiem"}        # bez šīm kolonnām – vecais modelis
TAB_VEIDI = ["wrist", "snap", "slap", "backhand", "tip-in", "deflected", "wrap-around"]      # kods = vieta sarakstā; pārējie veidi – pēdējais kods
TAB_ROBEZAS = {                                       # intervālu robežas: att / att_r – attālums (sīki / rupji), len – leņķis, dt – sekundes kopš savas komandas
    "att": [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30, 32, 34, 36, 38, 41, 44, 47, 50, 54, 58, 62, 66, 72, 80, 100, 130],
    "att_r": [4, 6, 8, 10, 13, 17, 22, 28, 35, 45, 60], "len": [2, 5, 8, 12, 16, 20, 25, 30, 35, 40, 46, 52, 60, 70, 80, 90.01],
    "dt": [1, 2, 3, 4, 6, 10, 20, 40], "dt_p": [2, 4, 6, 9, 14, 25, 45],                     # iepriekšējā metiena, dt_p – kopš pretinieka metiena
    "sanis": [.01, 8, 20, 35, 50, 70, 95], "cels": [.01, 5, 12, 25, 40]}                     # atlēcienam: leņķa maiņa (°) un ripas ceļš (pēdas)
TAB_IZMERI = {"veids": 8, "sastavs": 4, "atleciens": 2, "atrais": 2, "skaits": 16}
TAB_GRUPAS = [["att", "len", "veids"], ["att_r", "veids", "sastavs"], ["att_r", "dt", "sanis", "atleciens"], ["att_r", "cels", "dt"],
              ["att_r", "dt_p", "atrais"], ["skaits", "att_r"]]


def _ieprieksejais(m):
    """Katram metienam – ko par to saka iepriekšējais neblokētais metiens tajā pašā spēlē un periodā (ja tas nebija vārti): sekundes kopš savas komandas metiena
    (dt) vai pretinieka metiena (dt_p; 60 = nav bijis vai sen), un atlēcienam (≤ 3 s) – leņķa maiņa grādos (sanis) un ripas ceļš pēdās (cels)."""
    n, sk = len(m), lambda k: _skaitlis(m[k]).to_numpy(float)
    gid, sek, per, x, y, g = sk("game_id"), sk("sek"), sk("period"), sk("x"), sk("y"), sk("varti")
    kom = pd.factorize(m["komanda"])[0]
    o = np.lexsort((np.arange(n), sek, gid))
    p = np.full(n, -1)
    p[o[1:]] = o[:-1]                                                    # iepriekšējais metiens (rindas numurs)
    der = (p >= 0) & (gid[p] == gid) & (per[p] == per) & (g[p] == 0)
    laiks = np.clip(sek - sek[p], 0, 60)
    sava = der & (kom[p] == kom)
    dt, dt_p = np.where(sava, laiks, 60.0), np.where(der & ~sava, laiks, 60.0)
    zy, dx = np.where(x >= 0, y, -y), 89 - np.abs(x)
    len_ = np.degrees(np.arctan2(zy, np.maximum(dx, .1)))
    atl = sava & (dt <= 3)
    return dt, dt_p, np.where(atl, np.abs(len_ - len_[p]), 0.0), np.where(atl, np.hypot(np.abs(x) - np.abs(x[p]), zy - zy[p]), 0.0)


def _kodi(m, robezas):
    """Pazīmju kodi (intervāla numurs) katram metienam; m – visi metieni pēc kārtas (vajag iepriekšējo)."""
    dt, dt_p, sanis, cels = _ieprieksejais(m)
    ko = lambda k, v: np.searchsorted(np.array(robezas[k], float), np.nan_to_num(v), side="right")
    att, len_ = _skaitlis(m["attalums"], 35.0).to_numpy(float), _skaitlis(m["lenkis"], 30.0).to_numpy(float)
    vk = {v: i for i, v in enumerate(TAB_VEIDI)}
    skaits = lambda k: _skaitlis(m[k], 5).clip(3, 6).to_numpy(int) - 3
    return {"att": ko("att", att), "att_r": ko("att_r", att), "len": ko("len", len_), "dt": ko("dt", dt), "dt_p": ko("dt_p", dt_p), "sanis": ko("sanis", sanis),
            "cels": ko("cels", cels), "veids": m["veids"].astype(str).str.lower().map(vk).fillna(len(TAB_VEIDI)).to_numpy(int),
            "sastavs": m["sastavs"].astype(str).map({"5v5": 0, "PP": 1, "SH": 2, "EV": 3}).fillna(0).to_numpy(int),
            "atleciens": (_skaitlis(m["atleciens"]) > 0).to_numpy(int), "atrais": (_skaitlis(m["atrais"]) > 0).to_numpy(int),
            "skaits": skaits("saviem") * 4 + skaits("pretiniekiem")}


def _tab_izmers(k, robezas):
    return TAB_IZMERI.get(k) or len(robezas[k]) + 1


def _apmacit_tabulas(m):
    """Pakāpenisko koku modelis (scikit-learn), kurā vienā kokā drīkst būt tikai vienas grupas pazīmes – tāpēc to precīzi var pārrakstīt kā tabulu summu."""
    from sklearn.ensemble import HistGradientBoostingClassifier
    kodi, mk = _kodi(m, TAB_ROBEZAS), _derigi_maska(m).to_numpy()
    X = np.column_stack([kodi[k] for g in TAB_GRUPAS for k in g]).astype(np.float32)[mk]
    y, grupas, i = _skaitlis(m["varti"]).to_numpy(int)[mk], [], 0
    for g in TAB_GRUPAS:
        grupas.append(set(range(i, i + len(g))))
        i += len(g)
    h = HistGradientBoostingClassifier(max_iter=420, learning_rate=.045, max_leaf_nodes=12, min_samples_leaf=250, l2_regularization=8.0,
                                       interaction_cst=grupas, early_stopping=False, random_state=0).fit(X, y)
    b0, tabulas = float(h.decision_function(np.zeros((1, i), np.float32))[0]), []
    for g, kol in zip(TAB_GRUPAS, grupas):
        izm = [_tab_izmers(k, TAB_ROBEZAS) for k in g]
        Z = np.zeros((int(np.prod(izm)), i), np.float32)
        Z[:, min(kol):max(kol) + 1] = np.stack(np.meshgrid(*[np.arange(v) for v in izm], indexing="ij"), -1).reshape(-1, len(g))
        tabulas.append([round(float(v), 3) for v in h.decision_function(Z) - b0])
    return {"b0": b0, "robezas": TAB_ROBEZAS, "grupas": TAB_GRUPAS, "tabulas": tabulas}


def _apmacit_tuksos(m, l2=0.5):
    """Metieni tukšos vārtos: loģistiskā regresija pēc attāluma un leņķa → 4 koeficienti."""
    from scipy.optimize import minimize
    m = m[(_skaitlis(m["tuksi"]) == 1) & (m["period_type"].astype(str) != "SO") & m["attalums"].notna()]
    if len(m) < 200:
        return None
    X, y = _tuksu_pazimes(m), _skaitlis(m["varti"]).to_numpy()
    f = lambda w: np.sum(np.logaddexp(0, X @ w)) - np.sum(y * (X @ w)) + l2 * np.sum(w[1:] ** 2)
    return [round(float(v), 4) for v in minimize(f, np.zeros(4), method="BFGS").x]


def _tuksu_pazimes(m):
    att = _skaitlis(m["attalums"], 60.0).clip(3, 200).to_numpy(float)
    return np.column_stack([np.ones(len(m)), att / 50, np.log(att), _skaitlis(m["lenkis"], 30.0).to_numpy(float) / 45])


def tuksu_xg(m, modelis):
    """(v1.1.181) xG metieniem tukšos vārtos (pārējiem NaN); None – modelī tādu koeficientu nav."""
    w = (modelis or {}).get("tuksi")
    if not w:
        return None
    mk = ((_skaitlis(m["tuksi"]) == 1) & (m["period_type"].astype(str) != "SO") & m["attalums"].notna()).to_numpy()
    out = np.full(len(m), np.nan)
    out[mk] = 1 / (1 + np.exp(-(_tuksu_pazimes(m[mk]) @ np.array(w, float))))
    return pd.Series(out, index=m.index)


def apmacit(m, l2=1.0, precizais=True):
    """Loģistiskā regresija (L2) → {'nosaukumi': [...], 'koef': [...]}; ja ir scikit-learn, klāt arī precīzais modelis un tukšo vārtu koeficienti."""
    from scipy.optimize import minimize
    visi = m
    m = derigi(m)
    X, nos = pazimes(m)
    y = _skaitlis(m["varti"]).to_numpy()

    def f(w):
        z = X @ w
        p = 1 / (1 + np.exp(-z))
        p = np.clip(p, 1e-9, 1 - 1e-9)
        ll = -np.sum(y * np.log(p) + (1 - y) * np.log(1 - p)) + l2 * np.sum(w[1:] ** 2)
        g = X.T @ (p - y)
        g[1:] += 2 * l2 * w[1:]
        return ll, g
    w0 = np.zeros(X.shape[1])
    w0[0] = math.log(max(1e-3, y.mean()) / (1 - max(1e-3, y.mean())))
    w = minimize(f, w0, jac=True, method="L-BFGS-B", options={"maxiter": 1000}).x
    out = {"nosaukumi": nos, "koef": [float(v) for v in w]}
    if precizais and TAB_KOL <= set(visi.columns):
        out["tuksi"] = _apmacit_tuksos(visi)
        try:
            out.update(_apmacit_tabulas(visi))
        except ImportError:
            print("  Precīzais xG modelis izlaists: vajag scikit-learn (pip install scikit-learn).")
    return out


def xg_varbutibas(m, modelis):
    """xG katram metienam (tukšie vārti un metienu sērija → NaN). m – visi spēles metieni (precīzajam modelim vajag arī iepriekšējo metienu)."""
    if modelis and modelis.get("tabulas") and TAB_KOL <= set(m.columns):
        mk, kodi, z = _derigi_maska(m).to_numpy(), _kodi(m, modelis["robezas"]), np.full(len(m), float(modelis["b0"]))
        for g, t in zip(modelis["grupas"], modelis["tabulas"]):
            z += np.array(t, float).reshape([_tab_izmers(k, modelis["robezas"]) for k in g])[tuple(kodi[k] for k in g)]
        return pd.Series(np.where(mk, 1 / (1 + np.exp(-z)), np.nan), index=m.index)
    out = pd.Series(np.nan, index=m.index)
    d = m.loc[_derigi_maska(m), ["attalums", "lenkis", "atleciens", "atrais", "veids", "sastavs"]]
    if d.empty or not modelis:
        return out
    svari, z = dict(zip(modelis["nosaukumi"], modelis["koef"])), np.empty(len(d))
    for i in range(0, len(d), 50_000):                   # (v1.1.162) pa daļām: četru sezonu metieniem pazīmju matrica aizņēma ap 150 MB
        X, nos = pazimes(d.iloc[i:i + 50_000])
        z[i:i + len(X)] = X @ np.array([svari.get(n, 0.0) for n in nos])
    out.loc[d.index] = 1 / (1 + np.exp(-z))
    return out


def novertet(m, modelis):
    mk = _derigi_maska(m)
    d = m[mk]
    p = np.clip(xg_varbutibas(m, modelis)[mk].to_numpy(), 1e-9, 1 - 1e-9)
    y = _skaitlis(d["varti"]).to_numpy()
    b = y.mean()
    ll = float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))
    ll_b = float(-np.mean(y * np.log(b) + (1 - y) * np.log(1 - b)))
    # AUC (Manna–Vitnija)
    r = pd.Series(p).rank().to_numpy()
    n1, n0 = y.sum(), len(y) - y.sum()
    auc = float((r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)) if n1 and n0 else float("nan")
    return {"metieni": int(len(y)), "varti": int(y.sum()), "xg_kopa": float(p.sum()), "logloss": ll, "logloss_baze": ll_b, "auc": auc}


def ielasit_modeli(fails=MODELA_FAILS):
    if not os.path.exists(fails):
        return None
    try:
        with open(fails, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def spelu_xg(m, modelis, tikai_pamatlaiks=True):
    """
    Spēļu kopsavilkums no metieniem:
      komandas – game_id, komanda, xgf, xga, gf, ga (bez tukšajiem vārtiem; pēc noklusējuma tikai 1.–3. periods);
      vartsargi – game_id, vartsargs, komanda (kuru aizsargā), xga, ga (tikai metieni pret šo vārtsargu).
    """
    if m is None or m.empty or not modelis:
        return None, None
    if tikai_pamatlaiks:
        m = m[_skaitlis(m["period"]) <= 3]
    x = xg_varbutibas(m, modelis)
    der = x.notna()
    m = m.loc[der, ["game_id", "komanda", "pretinieks", "vartsargs", "varti"]]
    m = m.assign(xg=x[der], varti=_skaitlis(m["varti"]))
    uzbr = m.groupby(["game_id", "komanda"]).agg(xgf=("xg", "sum"), gf=("varti", "sum")).reset_index()
    aizs = m.groupby(["game_id", "pretinieks"]).agg(xga=("xg", "sum"), ga=("varti", "sum")).reset_index().rename(columns={"pretinieks": "komanda"})
    kom = uzbr.merge(aizs, on=["game_id", "komanda"], how="outer").fillna(0)
    vm = m[m["vartsargs"].astype(str).str.len() > 0]
    vart = vm.groupby(["game_id", "vartsargs", "pretinieks"]).agg(xga=("xg", "sum"), ga=("varti", "sum")).reset_index() \
        .rename(columns={"pretinieks": "komanda"})
    vart["vartsargs"] = pd.to_numeric(vart["vartsargs"], errors="coerce").astype("Int64")
    return kom, vart


def xg_dalas(metieni, modelis):
    """(v1.1.162) modela_xg smagā daļa: (komandas, vārtsargi, vārti tukšos vārtos) pa spēlēm no metienu tabulas. Pabeigto sezonu rezultātu lietotne
    glabā kešatmiņā, tāpēc pēc katras spēļu dienas modelis pārlasa tikai šīs sezonas metienus."""
    m = metieni[_skaitlis(metieni["period"]) <= 3]
    m = m.assign(game_id=pd.to_numeric(m["game_id"], errors="coerce").astype("int64"), varti=_skaitlis(m["varti"]))
    en = m[_skaitlis(m["tuksi"]) == 1].groupby(["game_id", "komanda"])["varti"].sum().rename("en").reset_index()
    kom, vart = spelu_xg(m, modelis, tikai_pamatlaiks=True)
    return kom, vart, en


def modela_xg(metieni, modelis, speles, prieks_svars=400.0, dalas=()):
    """
    xG dati Puasona modelim (pamatlaiks, 1.–3. periods):
      komandas – game_id, komanda, xg (normalizēts), en (vārti tukšos vārtos);
      vartsargi – game_id, playerId, komanda (kuru aizsargā), xga (normalizēts), ga.
    Normalizācija: xG × (līgas vārti / līgas xG) šajā sezonā LĪDZ ŠAI DIENAI (+ iepriekšējās sezonas attiecība kā sākuma
    pieņēmums ar svaru prieks_svars), lai xG būtu tajā pašā mērogā kā vārti un pārbaudē netiktu izmantota nākotne.
    speles – modeļa spēļu tabula (game_id, datums, sezona); dalas – jau sagatavotas xg_dalas (iepriekšējās sezonas, vecākā pirmā), ko pievieno metieni rindām.
    """
    if not modelis or speles is None or speles.empty:
        return None, None
    d_ = list(dalas) + ([xg_dalas(metieni, modelis)] if metieni is not None and not metieni.empty else [])
    d_ = [x for x in d_ if x[0] is not None]
    if not d_:
        return None, None
    kom, vart, en = d_[0] if len(d_) == 1 else (pd.concat([x[i] for x in d_], ignore_index=True) for i in range(3))
    sp = speles[["game_id", "datums", "sezona"]].drop_duplicates("game_id")
    # līgas attiecība (vārti / xG) pa dienām katrā sezonā – tikai no iepriekšējām dienām
    dien = kom.merge(sp, on="game_id").groupby(["sezona", "datums"]).agg(g=("gf", "sum"), x=("xgf", "sum")).reset_index().sort_values(["sezona", "datums"])
    faktori, iepr_attieciba = {}, 1.0
    for sez, d in dien.groupby("sezona", sort=True):
        cg = cx = 0.0
        for r in d.itertuples(index=False):
            faktori[(sez, r.datums)] = (cg + prieks_svars * iepr_attieciba) / (cx + prieks_svars)
            cg += r.g
            cx += r.x
        iepr_attieciba = cg / cx if cx > 0 else 1.0
    kom = kom.merge(sp, on="game_id")
    kom["f"] = [faktori.get((s_, d_), 1.0) for s_, d_ in zip(kom["sezona"], kom["datums"])]
    kom["xg"] = kom["xgf"] * kom["f"]
    kom = kom.merge(en, on=["game_id", "komanda"], how="left").fillna({"en": 0})
    vart = vart.merge(kom[["game_id", "f"]].drop_duplicates("game_id"), on="game_id", how="left").fillna({"f": 1.0})
    vart["xga"] = vart["xga"] * vart["f"]
    return (kom[["game_id", "komanda", "xg", "en"]],
            vart.rename(columns={"vartsargs": "playerId"})[["game_id", "playerId", "komanda", "xga", "ga"]])


def main():
    if "--apmacit" not in sys.argv:
        print(__doc__)
        return 0
    vest = os.path.join(BASE, "sezonas", "vesture")
    sezonas = sorted(d for d in os.listdir(vest) if d.isdigit() and os.path.exists(os.path.join(vest, d, "metieni.csv")))
    if len(sezonas) < 2:
        print("Vajag metienus vismaz 2 sezonām (python metieni.py 20232024 20242025 20252026).")
        return 1
    dati = {s: pd.read_csv(os.path.join(vest, s, "metieni.csv"), low_memory=False) for s in sezonas}
    for s, d in dati.items():
        print(f"{s}: {len(d)} metieni, {int(_skaitlis(d['varti']).sum())} vārti")
    # godīga pārbaude: apmāca bez pēdējās sezonas, pārbauda uz pēdējās
    treni = pd.concat([dati[s] for s in sezonas[:-1]], ignore_index=True)
    mod_p = apmacit(treni)
    p = novertet(dati[sezonas[-1]], mod_p)
    v = novertet(dati[sezonas[-1]], {k: mod_p[k] for k in ("nosaukumi", "koef")})
    print(f"\nPārbaude uz {sezonas[-1]} ({p['metieni']} metieni): log loss {p['logloss']:.4f} (bāze {p['logloss_baze']:.4f}), "
          f"AUC {p['auc']:.3f}; xG kopā {p['xg_kopa']:.0f} pret {p['varti']} vārtiem; vecais modelis – {v['logloss']:.4f}, AUC {v['auc']:.3f}")
    gala = apmacit(pd.concat(dati.values(), ignore_index=True))
    gala.update({"sezonas": sezonas, "parbaude": p, "izveidots": pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M UTC")})
    with open(MODELA_FAILS, "w", encoding="utf-8") as f:
        json.dump(gala, f, ensure_ascii=False)
    print(f"Saglabāts: {MODELA_FAILS}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
