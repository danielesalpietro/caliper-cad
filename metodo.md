# Metodo — CALIPER: «chiudi la giuntura»

Playbook operativo. Principi, ruoli, gate e decisioni stanno in [`docs/governance.md`](docs/governance.md),
che fa fede; qui restano il ciclo di lavoro, le regole sulle fonti e le checklist. Origine del metodo:
[`docs/piano_recupero.md`](docs/piano_recupero.md) §1, la retrospettiva del bring-up M6
([`docs/retrospettiva_m6_bringup.md`](docs/retrospettiva_m6_bringup.md)) e il modello di
`catapult-v2-reverse-engineering-lab` (20/12/2026).

## 1. Il ciclo

La lezione centrale della review (C9): **ogni giuntura esercitata per la prima volta ha rivelato un bug; i
bug residui vivono nelle giunture mai esercitate.** Si lavora quindi chiudendo giunture, dal costo di
scoperta più basso al più alto:

| Livello | Ambiente | Costo | Cosa esercita |
|---|---|---|---|
| 1 | sandbox / PC di lavoro, `verify_*.py` con mock dichiarati | zero | logica, contratti, regressioni (🔵) |
| 2 | CI (`regression.yml`, `pod-boot-smoke.yml`) | zero | gli stessi verify in un ambiente pulito, il boot dell'immagine (🔵) |
| 3 | topologia Docker reale (Z8 / RTX 3090) | basso | immagini, mount, rete, isolamento (🟢) |
| 4 | pod RunPod, chiamate GPT reali | **a pagamento** | servizi vivi, generazione L2 reale (🟢) |
| 5 | stampa e misura | tempo umano | concordanza virtuale↔fisico (📐) |

Regole del ciclo (vincolanti, da `piano_recupero.md` §1):
1. **Rosso prima di verde.** Ogni fix parte da un test che riproduce il difetto e fallisce sul codice
   attuale; poi il fix minimale; poi il verde. Il test entra in `regression.yml`, non resta eseguibile a mano.
2. **Verifica nell'ambiente reale più vicino disponibile**, e il claim dichiara sempre *in quale ambiente*.
   La parola «end-to-end» è riservata a esecuzioni con tutti i servizi vivi.
3. **I numeri ambiente-dipendenti si rimisurano nell'ambiente d'uso**, con una riga di misura nel logbook e
   il fingerprint dell'ambiente.
4. **Nessun pod si spegne senza harvest verde** (`ops/runpod/harvest.sh`), con due copie (volume + git).
5. **Il Supervisor riesegue, non rilegge**, prima di dichiarare chiuso un gate.

## 2. Fonti delle affermazioni (D5)

| Etichetta | Significa | Vale come prova? |
|---|---|---|
| 🟢 | osservato dal vivo: run reale, output davanti, comando e ambiente noti | sì, nell'ambiente dichiarato |
| 🔵 | verify con mock dichiarati, simulazione, CI | **no**: precondizione, mai prova di funzionamento in produzione |
| 📐 | misura fisica (calibro, stampa) | sì, per la concordanza virtuale↔fisico |
| 📄 | norma o documentazione ufficiale (ISO 68-1, docs di CadQuery, Flowise, RunPod) | come riferimento, da confermare sul campo |
| ⚪ | dedotto | no: ipotesi da verificare |
| 🌐 | web, paper, issue di progetti terzi | no: esperienza altrui |

Regole d'uso:
- Ogni affermazione **di esito** (PASS/FAIL, «funziona», «risolto», un numero misurato) porta un'etichetta.
  Le descrizioni di design non ne hanno bisogno.
- Un 🟢 dichiara l'ambiente (`🟢 Z8`, `🟢 pod run1`, `🟢 CI`). Un 🔵 dichiara il mock (`🔵 mock Flowise`).
- Vale l'osservato: si rimette in discussione il dedotto, mai l'osservazione. **Tre indizi indipendenti e
  concordi** possono chiudere un ⚪, e lo si scrive.
- Un ⚪ trovato dove un documento dichiarava un esito verde è un **finding** (una issue), non una correzione
  silenziosa.
- **Attenzione all'omonimia:** nelle colonne di *stato* dei documenti storici (es. la tabella delle milestone
  in `docs/logbook.md`) 🟢/🟡 indicano lo stato della milestone, non la fonte. Le etichette di fonte valgono
  per le affermazioni nel testo.
- In `README.md` (inglese) la legenda va nella stessa lingua: 🟢 observed live · 🔵 mocked/CI · 📐 physical
  measurement · 📄 standard/docs · ⚪ inferred · 🌐 web.

## 3. Forme del lavoro

- **Script di verifica:** `verify_<cosa>.py` accanto al codice che verifica, con i mock dichiarati in testa,
  registrato come step esplicito in `regression.yml` (un comportamento non coperto da un verify è un
  comportamento non garantito).
- **Report** (da M8): `report/m<n>-<area>.md`, uno per WO; fa fede sui fatti del WO. Ripete la definizione di
  ogni gate che nomina. In fondo, «Debito tecnico e rischi noti».
- **Logbook** (da M8): `logbook/AAAA-MM-GG-wo-m<n>-<k>-<tema>.md`, uno per sessione e per giorno, con
  **richieste dell'utente, fatto, insuccessi e correzioni, prossimi passi**; per i run, una voce per TC
  (input, comando, output reale, esito, fonte).
- **Run:** artefatti testuali curati in `runs/<AAAAMMGG-HHMMSS>-<tag>/` (harvest), binari sul volume con
  sha256 nel manifest.
- **Finding:** una issue al momento della scoperta, label `finding`, con l'ambiente e la fonte nel corpo.

## 4. Checklist di ogni sessione esecutrice

- [ ] Letti `CLAUDE.md`, poi la issue del WO, poi i documenti indicati dal prompt.
- [ ] Branch del WO (`claude/wo-m<n>-<k>-<tema>`), push incrementale.
- [ ] Gate richiesti chiusi; definizione ripetuta nel report.
- [ ] **Rollback noto prima di ogni passo** che cambia uno stato (servizio, container, volume, impostazione):
      senza rollback noto non si esegue.
- [ ] Prima si legge, poi si scrive (stato dei servizi, porte occupate con `docker ps`, variabili presenti).
- [ ] **Nodo nuovo, prima di ogni `docker pull`/`build`:** `docker info` (driver-type: con l'image store di
      containerd le immagini stanno nella root di containerd, non in `data-root`) e `df -h` del filesystem che
      ospita davvero il content store, confrontati con la dimensione delle immagini (finding #40).
- [ ] **Nodo nuovo, prima di ogni `up`:** `docker volume ls` (e `docker network ls`): un volume con lo stesso
      nome di progetto viene riusato in silenzio, con lo stato di un run precedente (DB Flowise, punti Qdrant).
      Se esiste, si decide prima: riuso dichiarato o nome di progetto nuovo; mai cancellare ciò che non è tuo
      (WO-M8.0, 21/12/2026).
- [ ] **Run a pagamento:** G-PAY, checklist `docs/runbook_runpod.md` §0.4 compilata e OK dell'utente in
      sessione; regola di costo (blocco → harvest + stop).
- [ ] Nessun segreto in chat, argv, commit o log versionati.
- [ ] Esiti con etichetta di fonte e ambiente; numeri ambiente-dipendenti rimisurati.
- [ ] Finding → issue; logbook aggiornato con successi **e** insuccessi.
- [ ] Fine turno: cosa resta aperto, cosa non è verificato, commento sulla issue del WO.
- [ ] PR solo su richiesta dell'utente; nessun merge.

## 5. Checklist del Supervisor a chiusura di un WO

- [ ] Riesecuzione (o verifica degli artefatti per i run a pagamento) degli esiti dichiarati.
- [ ] Tabella dei WO in `CLAUDE.md` §5 e `docs/roadmap.md` aggiornate.
- [ ] Decisioni dell'utente emerse registrate con data e issue (`docs/governance.md` §7).
- [ ] A chiusura di milestone: `docs/logbook.md`, `CHANGELOG.md`, status di `README.md` e `index.html` nella
      stessa PR; revisione di coerenza (Revisore).
