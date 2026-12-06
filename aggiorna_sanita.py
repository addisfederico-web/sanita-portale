"""Strutture sanitarie (Ministero della Salute - portale Open Data, dati.salute.gov.it).

L'elenco dei dataset e dei file si legge dal catalogo del portale (page-data.json). Si scaricano i
dataset scelti in DATASET (per titolo), tutti gli anni disponibili, e si salvano in UTF-8 con
separatore virgola. Un file viene riscritto solo se il contenuto è cambiato.

Uscita: dati/<dataset>/<file>.csv  (per farmacie e parafarmacie, che il Ministero aggiorna ogni giorno
con un nome file datato, si tiene un solo file corrente: farmacie.csv / parafarmacie.csv)
        dati/stato.json
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import re
import sys
import time
from pathlib import Path

import ssl

import requests
from requests.adapters import HTTPAdapter

PORTALE = "https://www.dati.salute.gov.it"
CATALOGO = PORTALE + "/page-data/index/page-data.json"
# cartella -> (espressione sul titolo del dataset, tieni solo il file più recente)
DATASET = {
    "farmacie": (r"^farmacie$", True),
    "parafarmacie": (r"^parafarmacie$", True),
    "posti_letto_stabilimento": (r"posti letto per stabilimento ospedaliero", False),
    "posti_letto_struttura": (r"posti letto per struttura ospedaliera", False),
    "strutture_ricovero_asl": (r"strutture di ricovero.*territorio", False),
    "strutture_ricovero_anagrafe": (r"anagrafe.*strutture di ricovero|strutture di ricovero.*anagrafe", False),
    "case_di_cura_accreditate": (r"case di cura accreditate", False),
    "consultori": (r"^consultori familiari", False),
    "asl": (r"aziende sanitarie locali", False),
    "asl_comuni": (r"corrispondenze asl.comuni", False),
    "strutture_asl": (r"strutture e attivit. asl", False),
    "ao_aou_irccs": (r"^(ao, aou e irccs|aziende ospedaliere, aziende ospedaliere universitarie e irccs)", False),
}
DATI = Path("dati")
STATO = DATI / "stato.json"
class TLSCompatibile(HTTPAdapter):
    """Il server del portale rifiuta l'handshake con il livello di sicurezza predefinito di OpenSSL 3:
    si accettano anche le cifrature più vecchie che usa (solo per questo sito)."""
    def init_poolmanager(self, *a, **kw):
        ctx = ssl.create_default_context()
        ctx.set_ciphers("DEFAULT@SECLEVEL=1")
        ctx.options |= getattr(ssl, "OP_LEGACY_SERVER_CONNECT", 0x4)
        kw["ssl_context"] = ctx
        return super().init_poolmanager(*a, **kw)


S = requests.Session()
S.mount("https://www.dati.salute.gov.it", TLSCompatibile())
S.headers.update({"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) dati-sanita/1.0", "Accept": "text/csv,application/json,*/*"})


def decodifica(b: bytes) -> str:
    for enc in ("utf-8-sig", "cp1252"):
        try:
            return b.decode(enc)
        except UnicodeDecodeError:
            pass
    return b.decode("latin-1")


def main() -> int:
    DATI.mkdir(exist_ok=True)
    stato = json.loads(STATO.read_text(encoding="utf-8")) if STATO.exists() else {}
    nodi = S.get(CATALOGO, timeout=120).json()["result"]["data"]["allNodeDataset"]["nodes"]
    print(f"dataset nel catalogo: {len(nodi)}")
    trovati = {k: [] for k in DATASET}
    for n in nodi:
        titolo = (n.get("title") or "").strip().lower()
        for k, (rx, _) in DATASET.items():
            if re.search(rx, titolo):
                for f in (n.get("relationships", {}).get("field_listafile") or []):
                    if (f.get("filename") or "").lower().endswith(".csv") and f.get("url"):
                        trovati[k].append((f["filename"], f["url"] if f["url"].startswith("http") else PORTALE + f["url"],
                                           n.get("title")))
    for k, files in trovati.items():
        if not files:
            print(f"{k}: nessun file trovato")
            continue
        if DATASET[k][1]:
            files = [sorted(files)[-1]]
        for nome, url, titolo in sorted(set(files)):
            uscita = (DATI / k / (f"{k}.csv" if DATASET[k][1] else re.sub(r"[^A-Za-z0-9_.-]+", "_", nome)))
            try:
                r = S.get(url, timeout=300)
                r.raise_for_status()
            except requests.RequestException as e:
                print(f"  {k} {nome}: download fallito ({str(e)[:80]})")
                continue
            testo = decodifica(r.content)
            sep = ";" if testo[:5000].count(";") > testo[:5000].count(",") else ","
            righe = [x for x in csv.reader(io.StringIO(testo), delimiter=sep) if any(c.strip() for c in x)]
            buf = io.StringIO()
            csv.writer(buf).writerows([[c.strip() for c in x] for x in righe])
            impronta = hashlib.sha256(buf.getvalue().encode()).hexdigest()
            chiave = f"{k}/{uscita.name}"
            if uscita.exists() and stato.get(chiave, {}).get("sha256") == impronta:
                continue
            uscita.parent.mkdir(parents=True, exist_ok=True)
            uscita.write_text(buf.getvalue(), encoding="utf-8")
            stato[chiave] = {"sha256": impronta, "file_originale": nome, "dataset": titolo, "righe": len(righe) - 1,
                             "url": url}
            print(f"  {chiave}: {len(righe) - 1} righe ({titolo})")
            time.sleep(1)
    STATO.write_text(json.dumps(stato, indent=1, ensure_ascii=False), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
