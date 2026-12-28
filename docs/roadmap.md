# Roadmap — milestone, work order, gate e dipendenze

Definizioni dei gate: [`governance.md`](governance.md) §4 (ripeterle in ogni report che li nomina). Il
dettaglio storico di ogni milestone chiusa fa fede in [`logbook.md`](logbook.md) §Milestone e stato e nei
logbook di fase; qui solo grafo, criterio di uscita e stato.

```
M1 isolamento+calibri ─► M2 controlli geometrici ─► M3 sketch-first ─► M4 retrieval/firewall
   ─► review tecnica (#15) ─► M5 fix pack ─► M6 bring-up RunPod ─► M7 topologia Docker ─► M7+ Prompt to Part
                                                                       │
                                     ┌─────────────────────────────────┘
                                     ▼
M8  WO-M8.1 schema L6 + validatore ──► WO-M8.2 bootstrap storico (utente/Fabrizio) ──┐
                         │                                                           ├─► concordanza
                         └──────────► WO-M8.3 primo lotto stampato-misurato (G-PHYS) ─┘   virtuale↔fisico

Trasversale: piano di adeguamento (F1–F6, `piano_adeguamento_metodo.md`), WO-ADG.6 fonti retroattive
Decisioni aperte che pesano su M8: D12 (N casi storici); su lavori successivi: D7, D9, D10 (#35), D11 (#36)
Prerequisito infrastrutturale (D13): finestra su un nodo del POD AI concessa da hpc, per WO-M8.3 e per ogni run vivo
```

## Milestone

| Milestone | Gate di uscita | Criterio di uscita | Stato |
|---|---|---|---|
| M1 Isolamento + calibri | G-CI | protocollo, codice e primo calibro reale M6 verificati | chiusa (PR #7) |
| M2 Controlli geometrici | G-CI | TC1/TC2/TC3 verificati, timeout ricalibrato | chiusa (PR #8) |
| M3 Sketch-first (preset `thread`) | G-CI | schema, compilatore e wiring verificati | chiusa parzialmente (PR #11; end-to-end reale impossibile in sandbox); issue #4 aperta |
| M4 Retrieval, firewall simulato/fisico | G-CI | gate anti-bias reale nel loop, due collezioni Qdrant con `source` | chiusa (PR #14) |
| M5 Fix pack post-review | G-CI | TC-M5-1…8 verdi con rosso pre-fix documentato | chiusa (PR #22) |
| M6 Bring-up RunPod | G-BOOT, G-PAY, G-LIVE | TC-E2E-1…8 documentati, chatflow versionati, harvest verde | chiusa (PR #25, #26; 9/9 TC) |
| M7 Topologia Docker reale | G-LIVE | TC-E2E-1…7 in topologia, 3 verifiche di isolamento attive, primo G-code | chiusa (PR #31) |
| M7+ Prompt to Part | G-LIVE | pagina, 4 download, flag `PUBLIC_ACCESS`/`PROMPT_TO_PART_MODE` | chiusa (PR #33, #34); rischi #35, #36 aperti |
| **M8 L6 + primo loop fisico** | G-CI, G-PHYS | schema L6 versionato con validatore; ≥ N casi storici registrati (D12); ≥ 1 lotto stampato-misurato-registrato; tabella di concordanza virtuale↔fisico | **da avviare** (#20) |

## Work order di M8

Prompt di avvio in [`workorders-onboarding.md`](workorders-onboarding.md). Issue: da aprire nella fase F4
del piano di adeguamento come sub-issue di #20.

| WO | Oggetto | Gate | Dipende da | Chi | Stato |
|---|---|---|---|---|---|
| WO-M8.0 | Bring-up dello stack sul nodo Z620 del POD AI: fix porte/budget del compose, deploy, smoke, isolamento, rimisura budget, TC-E2E-1..7 | G-LIVE, G-PAY | GO diretto di `hpc` (D13; utente ha autorizzato `hpc` il 20/12/2026) | sessione esecutrice + `hpc` | **gate del Supervisor superato** (23/12/2026): TC-E2E-1..7 7/7 al primo giro e alla riesecuzione dal vivo al gate, stessi valori (branch `claude/wo-m8-0-bringup-z620`, commit `1ba8962`); finding #40–#44, #49; resta la PR del branch (su richiesta dell'utente) |
| WO-M8.1 | Schema L6 formale + validatore + verify in CI | G-CI | — | sessione esecutrice | da avviare |
| WO-M8.2 | Bootstrap retroattivo dei casi storici nello schema | G-CI (validatore) | WO-M8.1, D12 | utente + Fabrizio, guidati da una sessione | da avviare |
| WO-M8.3 | Primo lotto: stampa dei pezzi PASS-virtuali di M6/M7, misura, registrazione, concordanza | G-PHYS | WO-M8.1, WO-M8.0 (G-code sul nodo) | utente (stampa e calibro) + sessione | da avviare |

**Parallelismo:** WO-M8.0 e WO-M8.1 sono indipendenti (nodo vs codice/schema) e possono procedere insieme;
WO-M8.2 e WO-M8.3 partono entrambi dopo WO-M8.1 e sono indipendenti tra loro (dati
diversi, stesso schema). WO-M8.1 non dipende da nessuna istanza viva.

## Lavori trasversali

| WO | Oggetto | Stato |
|---|---|---|
| Adeguamento F1+F3 | governance, metodo, roadmap, prompt dei WO, glossario, `report/` e `logbook/`, `CLAUDE.md` | in corso (branch `claude/adeguamento-f1`) |
| Adeguamento F2 | `.gitattributes`, hook pre-commit, controllo dei documenti (`scripts/verify_docs.py`, PR #48), `.gitignore`, label, modello di PR; poi impostazioni GitHub (utente) | da avviare |
| Adeguamento F4 | issue di supervisione fissa, sub-issue di M8, issue `decisione-utente` | dopo il merge di F1 |
| WO-ADG.6 | etichette di fonte retroattive sui report storici (D5) | dopo il merge di F1 |
| WO-QRNG.1 | controllo GO/NO-GO di interferenza su staffa e dima di un progetto esterno (Forge-QRNG-PCIe-card), su STEP forniti da quel progetto; esito come commento sulla loro issue, niente push sul loro repo. Tocca #44 (`clearance_fit` irraggiungibile da prompt) | proposto; issue da aprire (utente); STEP consegnati il 21/12/2026 (4 file, SHA-256 ricalcolati e concordi); parte dopo la chiusura di WO-M8.0 |
| WO-FUS.1 | concordanza OCC↔Fusion 360 sui volumi di interferenza dei calibri, passo per passo sullo sweep; seconda fonte, nessun gate | #54; D14 decisa (27/12/2026, `docs/proposta_d14_fusion360.md` §5): in parallelo a M8; **avviato** il 27/12/2026 col GO dell'utente nella sessione «Connessione Fusion360»; primo esito concorde sui 2 volumi OCC noti, manca il confronto posizione per posizione; finding #53 |
| Adeguamento F5 | revisione di coerenza | per ultima |
