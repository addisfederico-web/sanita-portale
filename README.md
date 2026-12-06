# sanita-portale-immobiliare

Strutture sanitarie in Italia dal portale Open Data del Ministero della Salute: farmacie, parafarmacie, ospedali e posti letto, strutture di ricovero, case di cura accreditate, consultori, ASL e corrispondenza ASL-comuni.

## File

| Cartella | Contenuto |
|---|---|
| `dati/farmacie/farmacie.csv` | Tutte le farmacie con indirizzo, comune (codice Istat), coordinate, tipologia, date di apertura e chiusura (file corrente) |
| `dati/parafarmacie/parafarmacie.csv` | Parafarmacie, stesso formato (file corrente) |
| `dati/posti_letto_stabilimento/` | Posti letto per stabilimento ospedaliero e disciplina, un file per anno |
| `dati/posti_letto_struttura/` | Posti letto per struttura ospedaliera, un file per anno |
| `dati/strutture_ricovero_asl/`, `dati/strutture_ricovero_anagrafe/` | Strutture di ricovero pubbliche ed equiparate: anagrafe e attività |
| `dati/case_di_cura_accreditate/` | Case di cura accreditate per ASL |
| `dati/consultori/` | Consultori familiari |
| `dati/asl/`, `dati/asl_comuni/`, `dati/strutture_asl/` | Aziende sanitarie locali, comuni serviti, strutture e attività |
| `dati/ao_aou_irccs/` | Aziende ospedaliere, universitarie e IRCCS pubblici |
| `dati/stato.json` | File elaborati, con nome originale e link |

I file sono quelli del Ministero convertiti in UTF-8 con separatore virgola; le colonne restano quelle originali. Le farmacie chiuse restano nel file con la data di chiusura valorizzata.

## Aggiornamento

Il workflow gira ogni mercoledì e riscrive un file solo se il contenuto è cambiato. Fonte: Ministero della Salute, licenza CC-BY 4.0.
