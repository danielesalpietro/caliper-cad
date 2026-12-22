# Piano di adeguamento — metodo e struttura di caliper-cad sul modello catapult-v2

> **Stato:** proposta del Supervisor caliper-cad, 20/12/2026. **D1–D6 decise dall'utente il 20/12/2026**
> (§4); il piano è approvato nell'impostazione, nessuna fase ancora eseguita. Fonti: `CLAUDE.md`, `docs/governance.md`,
> `metodo.md`, `docs/workorders-onboarding.md`, `docs/roadmap.md`, `scripts/README.md`,
> `scripts/install-hooks.sh`, `scripts/04_check_docs.sh` e un logbook di
> `catapult-v2-reverse-engineering-lab` (`origin/main` @ `e1b20c2`, letti in sola lettura), più la
> sintesi inviata il 20/12/2026 dalla sessione «Supervisor Catapult v2 coordinamento».

## 1. Cosa fa catapult-v2 (in breve)

| Area | Catapult v2 |
|---|---|
| **Faro** | `CLAUDE.md` a sezioni fisse: §1 scopo e fase · §2 regole (ognuna con **data e issue** della decisione dell'utente) · §3 sistemi e accessi · §4 sessioni e owner · §5 **tabella dei WO** (WO, issue, oggetto, stato) · §6 glossario dei gate · §7 stato breve, con fonte · §8 collegamenti |
| **Documenti vivi** | `docs/governance.md` (fa fede: principi, fasi, gate, ruoli, comunicazione, layout, lezioni, **decisioni aperte D1…Dn**), `metodo.md` (playbook per fase + checklist di sessione), `docs/roadmap.md` (grafo gate/WO + tabella milestone), `docs/workorders-onboarding.md` (prompt di avvio di ogni WO), `docs/glossario.md`, `docs/revisioni/` |
| **Layout** | `report/` (un report per WO, fa fede) · `logbook/AAAA-MM-GG-wo-<n>-<tema>.md` (uno per sessione e giorno, successi **e** insuccessi) · `scripts/NN_<azione>` a blocchi di decine con indice `scripts/README.md` · `bom/` manifest · `private/` esclusa |
| **Ruoli** | Supervisor (owner dei documenti vivi, scrive i prompt, **non esegue**) · una sessione operativa per WO (branch e worktree propri) · Revisore di coerenza dopo ogni ondata · owner esterni che danno il GO **direttamente all'esecutore** |
| **Canali** | la issue fa fede, il messaggio tra sessioni è effimero · sessione bloccata: **un** messaggio al Supervisor + commento sulla issue, poi stop · un finding significativo = una issue alla scoperta |
| **Prove** | ogni affermazione porta la fonte: 🟢 live · 📷 foto · 📄 datasheet · 🔵 simulazione/analisi · ⚪ dedotto · 🌐 web. Simulazione = precondizione, mai prova |
| **Git** | PR sempre; branch `wo-<n>/<tema>` o `claude/<tema>`; **mai squash**; merge solo dall'utente · label `wo`, `gate`, `owner:<sessione>`, `documentazione`, `riferimento` |
| **Gate locali** | hook pre-commit (`scripts/install-hooks.sh`, vale per tutti i worktree, mai `--no-verify`) · `03_check_shareable.sh` · `04_check_docs.sh` (coppie IT/EN, link e percorsi, termini superati, issue aperte citate in `CLAUDE.md`) · `.gitattributes` con `eol=lf` |
| **Regole di processo** | rollback dichiarato prima di ogni passo · prima si legge, poi si scrive · «una fonte per fatto» · date assolute · ogni documento che nomina un gate ne ripete la definizione · WO riattivato dopo settimane → prompt rigenerato dai documenti correnti |

## 2. Dove sta caliper-cad oggi

**Già allineato, anzi più avanti, da tenere com'è:**
- Le 10 direttive di `CLAUDE.md` coprono già quasi tutte le lezioni di catapult (esecuzione osservata,
  rosso→verde, rimisurare nell'ambiente, push incrementale, fix minimale, segreti, costo).
- **CI vera** (`regression.yml`, `publish-images.yml`, `pod-boot-smoke.yml`): catapult non ce l'ha; qui c'è
  codice da testare e i `verify_*.py` sono il contratto. **Non si tocca.**
- **Release, tag e `CHANGELOG.md`**: il repo è **pubblico** e ha già `v0.1.0-beta.1`. Catapult (privato) non ne
  ha; qui restano.
- La «mappa dei documenti» di `CLAUDE.md` è un buon indice: va solo spostata nella struttura nuova.

**Scarti rilevati (osservati il 20/12/2026):**

| # | Scarto | Evidenza |
|---|---|---|
| S1 | Nessun `governance.md` né `metodo.md`: il metodo è sparso tra `CLAUDE.md`, `piano_recupero.md`, `retrospettiva_m6_bringup.md`, `handoff_m6_run1.md` | elenco di `docs/` |
| S2 | `docs/` piatta con 30 file di natura diversa (handoff, logbook per fase, report di run, review, `.docx`/`.html`) | `git ls-files docs` |
| S3 | Logbook **per fase** (`logbook_fase1..7.md`) e non per sessione e giorno | `docs/` |
| S4 | Nessuna tabella WO/milestone viva con issue e stato; lo stato in `CLAUDE.md` è lungo e ricopia `CHANGELOG.md` (viola «una fonte per fatto») | `CLAUDE.md` §Stato |
| S5 | Il canale di supervisione dichiarato in `CLAUDE.md` (#18) è **chiuso**; M8 (#20) non è issue madre di nulla | `gh issue view 18` → CLOSED |
| S6 | Nessuna label di processo: le 6 issue aperte non hanno label; ci sono solo le predefinite | `gh label list` |
| S7 | Decisioni aperte come elenco in prosa, senza numero (D#), data né issue | `CLAUDE.md` §Decisioni aperte |
| S8 | Nessuna etichetta di fonte/livello di prova nelle affermazioni (live vs mock vs dedotto) | report e logbook |
| S9 | Nessun hook pre-commit per i segreti (direttiva 5 oggi solo di processo); `.gitignore` è il template di Visual Studio con due righe CALIPER in coda | `.gitignore` |
| S10 | Nessun `.gitattributes`: script `.sh` modificabili da Windows con CRLF (lezione DSR/catapult) | `ls .gitattributes` |
| S11 | Squash ammesso dalle impostazioni del repo; `develop` senza protezione | API: `allow_squash_merge=true`, protezione 404 |
| S12 | Nessun controllo automatico della documentazione (link rotti, percorsi, issue aperte non citate) | — |
| S13 | Progetto fermo da ~4 mesi (ultimo commit su `develop` 31/08/2026): l'handoff di M8 non esiste e va scritto dai documenti correnti | `git log` |
| S14 | Nessun file di revisione periodica di coerenza (la review tecnica #15 è stata un evento unico) | `docs/` |

## 3. Cosa **non** si importa da catapult

- **Rimozione della CI**: no (vedi §2).
- **Abolire CHANGELOG/release**: no, il repo è pubblico.
- **Doppia lingua IT/EN di tutti i documenti**: no. Qui il README è già in inglese (repo pubblico) e la
  documentazione interna in italiano. Si adotta solo la regola: chi è «condivisibile» lo dichiara in testa.
- **Regola 13 dell'homelab (blocco quantum-safe in coda alle PR)**: non pertinente a caliper; si propone al suo
  posto un blocco **«Debito tecnico e rischi noti»** in coda a ogni PR e issue di finding (proposta, D6).
- **Gate di sicurezza hardware (G0–G5, G-OOB)**: si traduce il *concetto* di gate nei gate di caliper (§5.2),
  non i gate stessi.

## 4. Decisioni dell'utente (20/12/2026)

| # | Decisione | Esito (utente, 20/12/2026) |
|---|---|---|
| **D1** | Modello a **work order** (WO = issue + branch + prompt + report + logbook) | ✅ **WO dentro le milestone.** La milestone M<n> resta l'unità di programma, il WO è l'unità di lavoro; prompt brevi. M8 (#20) è la prima milestone con WO figli: schema L6, bootstrap storico, primo lotto fisico |
| **D2** | Riorganizzazione di `docs/` | ✅ **Solo i documenti nuovi.** I file storici restano dove sono (nessun `git mv`, nessun link rotto); da M8 in poi i report vanno in `report/` e i logbook in `logbook/`. La struttura doppia si dichiara in `docs/governance.md` §layout e nella mappa di `CLAUDE.md` |
| **D3** | Merge e protezione di `develop` | ✅ **Niente squash + protezione.** `allow_squash_merge=false`; su `develop` PR obbligatoria con `regression.yml` come check richiesto. **Le impostazioni le cambia l'utente su GitHub**, non una sessione |
| **D4** | Canale di supervisione al posto di #18 (chiusa) | ✅ **Issue di supervisione fissa**, permanente e valida per tutte le milestone; le issue di milestone (es. #20) restano issue madri di contenuto. Commento su #18 con il rimando |
| **D5** | Etichette di fonte (§5.3) | ✅ **Sì, anche retroattive**: obbligatorie da M8 in poi, e ripassata dei report storici principali (fase F6) |
| **D6** | Blocco in coda a PR e issue di finding | ✅ **«Debito tecnico e rischi noti»**: cosa resta aperto, cosa non è verificato (con l'etichetta di fonte), i rischi già tracciati che la PR tocca (es. #35, #36). Modello in `.github/pull_request_template.md` (F2) |

## 5. Il piano

Ogni fase è **una PR** verso `develop` da un branch `claude/adeguamento-<fase>`, merge (mai squash)
dall'utente. Rollback di ogni fase: `git revert` del merge commit; nessuna fase tocca codice applicativo,
Docker o workflow di CI, quindi nessun run a pagamento e nessun impatto su `regression.yml`.

### F1 — Governance (solo documenti nuovi, nessuno spostamento)

1. `docs/governance.md`: scopo e perimetro · principi (le 10 direttive, ciascuna con la sua origine:
   run0, M6, E2E-8, ecc.) · fasi e gate (§5.2) · ruoli (Supervisor, sessione esecutrice per WO, Revisore,
   owner esterni: chi possiede la Z8, RunPod, Fabrizio per le misure fisiche) · comunicazione («la issue fa
   fede») · layout del repo · lezioni · **decisioni aperte D1…Dn** (le attuali di `CLAUDE.md`, numerate,
   con data e issue: modello L2.5, barriera `apply_preset`, `CALIPER_CPU_LIMIT_S`, #35, #36).
2. `metodo.md` in radice: il ciclo «chiudi la giuntura» di `piano_recupero.md` reso playbook, con la
   **checklist di sessione** (gate chiuso e definizione ripetuta, rollback noto prima dell'azione, checklist
   pre-accensione per i run a pagamento, nessun segreto, logbook aggiornato, finding → issue, fonti marcate).
3. `docs/roadmap.md`: grafo M1→M8 e WO, con criterio di uscita e stato per milestone.
4. `docs/workorders-onboarding.md`: modello di prompt WO (oggetto, fuori ambito, prerequisiti e gate, passi
   con rollback, consegne, criteri di chiusura, regole comuni ripetute) + **prompt dei WO di M8**, rigenerati
   dai documenti correnti (S13).
5. `docs/glossario.md`: L2/L2.5/L3/L6/L7, GO/NO-GO, TC-E2E, gate, spec_key, ecc.
6. `CLAUDE.md` riscritto sulle sezioni fisse di catapult, **breve**: §1 scopo e fase · §2 regole (le 10
   direttive restano, con data e issue) · §3 sistemi e accessi (pod RunPod, Z8, 3090, porte, segreti) ·
   §4 sessioni e owner · §5 tabella WO · §6 glossario dei gate · §7 stato breve che **cita** report e
   CHANGELOG senza ricopiarli · §8 mappa dei documenti e trappole note (invariate nel contenuto).

### F2 — Strumenti e igiene del repo

1. `.gitattributes` con `* text=auto` e `*.sh *.py eol=lf` (S10).
2. `scripts/install-hooks.sh` (via `git rev-parse --git-path`, valido per tutti i worktree): blocca
   `.env` (tranne `.env.example`), `.caliper_env`, `*.pem|key|pfx`, e righe che somigliano a chiavi
   (`sk-…`, `ghp_…`, `OPENAI_API_KEY=` con valore). Mai `--no-verify` (S9).
3. `scripts/verify_docs.py` (PR #48, scritto dalla sessione di documentazione; sostituisce il previsto `04_check_docs.sh`): link Markdown relativi e percorsi citati esistenti, termini superati
   (`scripts/termini-superati.tsv`, es. «#18 canale di supervisione»), issue aperte citate in `CLAUDE.md`.
   Va in `regression.yml` come job **separato** e inizialmente non bloccante (S12) — è una modifica a un
   workflow, quindi la si propone sulla issue e la decide l'utente.
4. `.gitignore`: sostituire il template Visual Studio con uno Python/Docker + le righe CALIPER (S9).
5. Label (S6): `wo`, `milestone`, `gate`, `finding`, `decisione-utente`, `documentazione`, `owner:<sessione>`;
   applicate alle 6 issue aperte.
6. `scripts/README.md`: indice degli script esistenti sparsi (`ops/runpod/*.sh`, `bench/`, `config/gauges/`),
   senza spostarli.
7. `.github/pull_request_template.md` con il blocco finale «Debito tecnico e rischi noti» (D6) e la riga
   «Fonti» (etichette di §5.3); stesso blocco in un modello di issue `finding`.
8. Dopo la PR, a cura dell'utente su GitHub (D3): `allow_squash_merge=false` e protezione di `develop`
   (PR obbligatoria, check richiesto `regression.yml / verify-scripts`). Il Supervisor verifica poi l'esito
   via API e lo registra nella issue di supervisione.

**Verifica:** hook provato rosso→verde (un commit con un finto `.env` deve essere bloccato **prima** di
dichiararlo attivo, direttiva 1); `04_check_docs.sh` eseguito e il suo output riportato nella PR.

### F3 — Layout per i documenti nuovi (D2: i file storici non si spostano)

```
CLAUDE.md  README.md  CHANGELOG.md  metodo.md
docs/       INVARIATA per i file esistenti (handoff_m*, logbook_fase*, report_run0, …);
            nuovi: governance, roadmap, workorders-onboarding, glossario, revisioni/
report/     NUOVA: un report per WO da M8 (report/<milestone>-<area>.md)
logbook/    NUOVA: da M8, AAAA-MM-GG-wo-<n>-<tema>.md; docs/logbook.md resta l'indice per milestone
runs/       invariato (harvest dei run: è la persistenza voluta dalla direttiva 7)
```
- Nessun `git mv`, nessun link rotto. Si creano solo `report/README.md` e `logbook/README.md` (convenzioni
  di nome e rimando ai documenti storici in `docs/`).
- `docs/governance.md` §layout e la mappa dei documenti di `CLAUDE.md` dichiarano la doppia sede:
  «fino a M7 in `docs/`, da M8 in `report/` e `logbook/`».
- `services/`, `ops/`, `config/`, `bench/` **non si toccano**: i percorsi sono usati da Docker, CI e codice.
- F3 è piccola: può confluire nella PR di F1.

### F4 — Issue e canali (dopo D1, D4)

1. **Issue di supervisione fissa** (D4), per esempio «Supervisione — canale permanente del Supervisor»,
   label `owner:supervisor`: decisioni dell'utente con data, blocchi delle sessioni, GO/NO-GO, esiti dei WO.
   Non si chiude a fine milestone. `CLAUDE.md` §4 e `docs/governance.md` la citano al posto di #18.
2. #20 resta issue madre **di contenuto** di M8, con sub-issue WO (`WO-M8.1` schema L6 + validatore,
   `WO-M8.2` bootstrap retroattivo con l'utente/Fabrizio, `WO-M8.3` primo lotto stampato-misurato),
   ciascuna col suo prompt in `docs/workorders-onboarding.md`.
3. Commento su #18 (chiusa) che rimanda alla issue di supervisione.
4. Le decisioni aperte di governance §6 hanno ciascuna una issue con label `decisione-utente`.
5. Le issue si aprono solo quando la PR di F1 è mergiata (i loro testi citano i documenti di F1).

### F5 — Revisione di coerenza

Una sessione Revisore separata (sola lettura) confronta `CLAUDE.md`, governance, roadmap, CHANGELOG, README
e lo stato delle issue; esito in `docs/revisioni/revisione-<AAAA-MM-GG>.md`. Da qui in poi: una revisione dopo
ogni milestone o ondata di WO (S14).

### F6 — Etichette di fonte retroattive (D5)

Ripassata dei documenti storici che fanno fede sui fatti, **senza cambiarne il contenuto**: si aggiunge solo
l'etichetta di fonte alle affermazioni di esito (🟢/🔵/⚪/…), e dove la fonte non si ricostruisce si scrive ⚪
con una nota, non si indovina. Ordine, dal più citato:
1. `docs/report_run0.md`, `docs/report_m7_run0.md`, `docs/logbook_fase6.md` (M6/M7, le prove dal vivo);
2. `docs/review_tecnica.md` (C1–C11: quali criticità sono osservate e quali dedotte);
3. `docs/logbook_fase<1..5>.md` e `docs/logbook_fase7.md`;
4. `README.md` (sezione Status, in inglese: legenda nella stessa lingua).

Ogni documento ripassato: un commit, con il conteggio prima/dopo delle affermazioni ⚪ riportato nella PR.
Lavoro adatto a una sessione esecutrice separata, con un WO proprio (`WO-ADG.6`), mentre il Supervisor
segue F1–F4. Un ⚪ trovato dove il testo dichiarava un esito verde = **finding**, una issue (direttiva 10).

## 5.2 Gate di caliper (proposta per governance §2.3)

| Gate | Definizione |
|---|---|
| **G-CI** | `regression.yml` verde sul branch (verify con mock dichiarati) |
| **G-BOOT** | `pod-boot-smoke` verde sull'immagine che si userà |
| **G-PAY** | checklist pre-accensione `docs/runbook_runpod.md` §0.4 compilata, prima di ogni run a pagamento |
| **G-LIVE** | esito osservato dal vivo nell'ambiente di destinazione, con logbook per TC |
| **G-PHYS** | pezzo stampato e misurato al calibro, registrato nello schema L6 (M8) |

## 5.3 Etichette di fonte (proposta per D5)

🟢 osservato dal vivo (run reale, output davanti) · 🔵 verify con mock dichiarati, simulazione, CI ·
📐 misura fisica (calibro, stampa) · 📄 norma o documentazione (ISO 68-1, docs di CadQuery/Flowise) ·
⚪ dedotto · 🌐 web. Un 🔵 è una precondizione, non una prova di funzionamento in produzione (è la lezione di
M6: le giunture mai esercitate erano tutte 🔵).

## 6. Ordine e dipendenze

```
D1–D6 ✅ ─► F1 governance + F3 layout (una PR) ─► F4 issue (supervisione, WO di M8) ─► WO di M8
       └─► F2 strumenti (PR) ─► impostazioni GitHub (utente, D3)
       └─► F6 fonti retroattive (WO a parte, dopo F1 per la legenda) ─────────────────► F5 revisione
```
F1 e F2 in parallelo (file diversi). F6 parte quando la legenda di §5.3 è in `metodo.md` (F1 mergiata).
F5 chiude, dopo F1–F4 e F6. I WO di M8 partono dopo F1+F4, senza aspettare F2 o F6.

## 7. Rischi del piano stesso

- Doppia sede dei documenti (storici in `docs/`, nuovi in `report/`/`logbook/`, D2): mitigazione = la regola
  è scritta in governance e in `CLAUDE.md`, e `04_check_docs.sh` segnala un report o logbook nuovo creato in
  `docs/`.
- La protezione di `develop` (D3) blocca anche il Supervisor: le correzioni ai documenti vivi passano sempre
  da PR, come già previsto dalla direttiva 3.
- La ripassata retroattiva (F6) può far emergere esiti dichiarati verdi senza prova osservata: è lo scopo,
  ma va trattata come finding, non corretta in silenzio.
- Il modello WO aggiunge carta: per un progetto a una persona va tenuto leggero (un prompt di 30 righe,
  non un capitolato).
- Le sessioni passate citano percorsi vecchi nelle memorie: dopo F3 vanno verificate.
