# Piano di adeguamento — metodo e struttura di caliper-cad sul modello catapult-v2

> **Stato:** proposta del Supervisor caliper-cad, 20/12/2026. Nessuna modifica eseguita: il piano
> parte solo dopo le decisioni dell'utente in §4. Fonti: `CLAUDE.md`, `docs/governance.md`,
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

## 4. Decisioni richieste all'utente (prima di partire)

| # | Decisione | Proposta del Supervisor |
|---|---|---|
| **D1** | Adottare il modello a **work order** (WO = issue + branch + prompt + report + logbook) dentro le milestone esistenti | Sì: la milestone M<n> resta l'unità di programma, il WO è l'unità di lavoro. M8 diventa la prima madre (#20) con WO figli (schema L6, bootstrap, lotto fisico) |
| **D2** | Riorganizzare `docs/` in `docs/` + `report/` + `logbook/` con `git mv` | Sì, ma in una PR **separata** e solo dopo che il controllo dei link (F2) è verde, così si vede cosa si rompe. I logbook di fase storici si spostano **senza** essere spezzati per giorno |
| **D3** | Vietare lo squash (impostazione del repo) e proteggere `develop` | Sì: `allow_squash_merge=false`. Lo cambia l'utente nelle impostazioni (non lo fa una sessione). Protezione di `develop` con PR obbligatoria: a scelta dell'utente |
| **D4** | Nuovo canale di supervisione al posto di #18 (chiuso) | #20 (M8) come issue madre e canale per M8 |
| **D5** | Etichette di fonte nei documenti | Adattate a caliper (§5.3) e obbligatorie da M8 in poi; nessuna riscrittura retroattiva dei documenti storici |
| **D6** | Blocco in coda alle PR e issue di finding | «Debito tecnico e rischi noti» |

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
3. `scripts/04_check_docs.sh` adattato: link Markdown relativi e percorsi citati esistenti, termini superati
   (`scripts/termini-superati.tsv`, es. «#18 canale di supervisione»), issue aperte citate in `CLAUDE.md`.
   Va in `regression.yml` come job **separato** e inizialmente non bloccante (S12) — è una modifica a un
   workflow, quindi la si propone sulla issue e la decide l'utente.
4. `.gitignore`: sostituire il template Visual Studio con uno Python/Docker + le righe CALIPER (S9).
5. Label (S6): `wo`, `milestone`, `gate`, `finding`, `decisione-utente`, `documentazione`, `owner:<sessione>`;
   applicate alle 6 issue aperte.
6. `scripts/README.md`: indice degli script esistenti sparsi (`ops/runpod/*.sh`, `bench/`, `config/gauges/`),
   senza spostarli.

**Verifica:** hook provato rosso→verde (un commit con un finto `.env` deve essere bloccato **prima** di
dichiararlo attivo, direttiva 1); `04_check_docs.sh` eseguito e il suo output riportato nella PR.

### F3 — Riorganizzazione del layout (dopo D2)

```
CLAUDE.md  README.md  CHANGELOG.md  metodo.md
docs/       governance, roadmap, workorders-onboarding, glossario, architettura, piano_recupero,
            review_tecnica, runbook_runpod, retrospettiva, revisioni/
docs/handoff/   handoff_m1..m6_run1 (i prompt storici dei WO)
report/     report_run0, report_m7_run0, hardware_fingerprint_run1, … (un report per WO da M8)
logbook/    logbook.md (indice per milestone), logbook_fase1..7 e runpod_run0 storici;
            da M8: AAAA-MM-GG-wo-<n>-<tema>.md
runs/       invariato (harvest dei run: è la persistenza voluta dalla direttiva 7)
```
- Tutto con `git mv` (la storia dei file resta), link aggiornati nello stesso commit, `04_check_docs.sh`
  verde prima della PR. Il `.docx` della Project Plan Review resta in `docs/` (o in una release, a scelta).
- `services/`, `ops/`, `config/`, `bench/` **non si toccano**: i percorsi sono usati da Docker, CI e codice.

### F4 — Issue e canali (dopo D1, D4)

1. #20 diventa issue madre di M8 con sub-issue WO (`WO-M8.1` schema L6 + validatore, `WO-M8.2` bootstrap
   retroattivo con l'utente/Fabrizio, `WO-M8.3` primo lotto stampato-misurato), ciascuna col suo prompt in
   `docs/workorders-onboarding.md`.
2. Commento su #18 (chiusa) che rimanda al nuovo canale.
3. Le decisioni aperte D1…Dn di governance §6 hanno ciascuna una issue con label `decisione-utente`.

### F5 — Revisione di coerenza

Una sessione Revisore separata (sola lettura) confronta `CLAUDE.md`, governance, roadmap, CHANGELOG, README
e lo stato delle issue; esito in `docs/revisioni/revisione-AAAA-MM-GG.md`. Da qui in poi: una revisione dopo
ogni milestone o ondata di WO (S14).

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
D1–D6 (utente) ─► F1 governance ─► F2 strumenti ─► F3 layout ─► F5 revisione
                         └──────────► F4 issue M8 ─► (WO di M8, sessioni esecutrici)
```
F1 e F2 possono procedere in parallelo (file diversi). F3 solo dopo F2 (serve il controllo dei link).
I WO di M8 possono partire subito dopo F1+F4: non aspettano F3.

## 7. Rischi del piano stesso

- Il riordino di `docs/` rompe i link esterni (issue, release notes, README su GitHub che puntano a
  `docs/logbook_fase6.md`, ecc.): mitigazione = file segnaposto con il rimando nei 3–4 percorsi più citati,
  oppure accettare la rottura sulle issue chiuse. Da decidere in D2.
- Il modello WO aggiunge carta: per un progetto a una persona va tenuto leggero (un prompt di 30 righe,
  non un capitolato).
- Le sessioni passate citano percorsi vecchi nelle memorie: dopo F3 vanno verificate.
