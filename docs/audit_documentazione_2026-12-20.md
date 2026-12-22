# Audit della documentazione — 2026-12-20

> **Stato: PROPOSTA.** Nessun documento è stato modificato da questo
> audit: ogni correzione qui sotto è una proposta da approvare.
> Base: `develop` @ `d8fcd55` (dopo PR #38/#39). Metodo: ogni
> affermazione dei documenti è stata confrontata con codice, config,
> `git log` e lo stato delle issue su GitHub. Sono riportati solo
> rilievi verificati, con l'evidenza.

## 0. Sintesi

| Area | Esito |
|---|---|
| `CLAUDE.md`, `CHANGELOG.md`, `docs/logbook.md` | Sostanzialmente allineati; pochi errori di fatto (data della PR #38, M3 "chiusa", mappa dei documenti ferma a M5) |
| `README.md` | **Disallineato**: l'Abstract e il §7 sono fermi a M3/M4; la procedura di installazione (§9) non è quella realmente eseguita in M7 e non porta a una generazione L2 funzionante |
| `docs/architettura-prototipo-mesh-llm.md` + `docs/architecture.html` | **Fermi a prima di M1 (v15)**: ~20 contraddizioni con il codice e con sé stessi |
| `index.html` | Tabella di stato aggiornata; il resto della pagina è vecchio (Abstract, licenza "TBD") |
| `docs/piano_recupero.md`, `docs/review_tecnica.md` | Documenti "vivi" senza stato: descrivono M5–M8 come da fare, C1–C11 come aperte |
| Documenti di run RunPod (`ops/runpod/README.md`, runbook, checklist run1) | Parzialmente vecchi; **uno di questi problemi è una regressione latente nel codice** (§1.1) |
| Handoff, logbook di fase, report | Istantanee corrette ma **senza marcatore "storico"**: alcune sono imperative ("si legge questo, si lavora") e sono citate da `CLAUDE.md` come fonte |

Conteggi verificati: 22 `verify_*.py` nel repo, tutti e 22 eseguiti da
`regression.yml` (nessuno script resta fuori dalla CI).
`services/dashboard/` e `slicer-watcher` non hanno nessun verify.

---

## 1. Problemi di CODICE emersi dall'audit (da proporre su issue — direttiva 4)

Non sono errori di documentazione, ma l'audit li ha trovati
confrontando ciò che dicono i documenti con ciò che fa il codice.
Riguardano codice condiviso: vanno proposti al supervisore, non
corretti in autonomia.

### 1.1 Regressione latente su RunPod: `baseUrl` Ollama nel chatflow L2.5 — **ALTA**
- Il fix M7 (commit `1240094`) ha portato `baseUrl` da
  `http://localhost:11434/` a `http://ollama:11434/`
  (`services/flowise/chatflows/l25-specification-normalization.json`).
  `ollama` è un nome DNS che esiste solo nella rete Compose.
- Il pod importa i chatflow dal checkout di `develop`
  (`ops/runpod/start.sh:218`). Lì Ollama ascolta su `localhost`
  (`ops/runpod/supervisord.conf:35-36`), e né `import_chatflows.py` né
  `flowise_bootstrap.py` riscrivono l'URL.
- **Effetto atteso**: al prossimo pod L2.5 fallisce con `fetch failed`,
  esattamente il sintomo già pagato in M7, ma nella direzione opposta.
  Nessun documento RunPod lo segnala.
- Proposte (sceglie il supervisore):
  - (a) aggiungere `127.0.0.1 ollama` a `/etc/hosts` in `start.sh`;
  - (b) fare in modo che `import_chatflows.py` sostituisca `baseUrl`
    leggendolo da `OLLAMA_BASE_URL`.

  Fino ad allora: nuova voce nella checklist §0.4 del runbook.

### 1.2 Catena di timeout del gauge-check invertita — **MEDIA**
- `services/verifier/app.py:59`: `GAUGE_CHECK_HTTP_TIMEOUT_SECONDS = 200`.
- `services/verifier/executor/watcher.py:87`: `GAUGE_CHECK_TIMEOUT_SECONDS` default **210**.
  Il valore è stato alzato da 150 a 210 nella PR #25 senza toccare `app.py`.
- Il commento in `app.py:46-58` dice che l'HTTP "deve superare con
  margine" il watcher: oggi l'invariante è violato. Un job che supera
  200 s perderebbe il TIMEOUT strutturato (`preflight_diagnostics`,
  `last_checkpoint`). È lo stesso bug trovato in M3, e la domanda aperta
  6 di `review_tecnica.md` lo aveva previsto.
- Oggi non scatta, perché il wall-clock reale è di circa 37 s.
- Proposta: HTTP ≥ 280 s e orchestratore ≥ 300 s, oppure derivarli
  dalla stessa variabile d'ambiente. Aggiungere poi un `verify_*.py`
  che controlli l'ordinamento.

### 1.3 `clearance_fit` non raggiungibile da L2.5 — **MEDIA** (candidata a #36)
- `presets.json`: `clearance_fit` è `defined: true`, con i calibri
  `pin_D8_*`.
- L'enum `feature` dello Structured Output Parser del chatflow L2.5 non
  contiene `clearance_fit`. Da linguaggio naturale non si arriva mai a
  quel preset (la pagina Prompt to Part, per esempio, non può
  produrlo).

### 1.4 Minori
- Il servizio `slicer-watcher` non compare in `SERVICES` della
  dashboard (`services/dashboard/app.py:71-163`): il suo stato non è
  visibile nel pannello.
- `qdrant`, `ollama` e `docker-socket-proxy` sono `:latest` nel compose
  (`docker-compose.yml:53,80,343`), mentre l'immagine pod li pinna
  (Qdrant v1.19.0, Ollama 0.32.15). Anche `billa05/prusacli:latest` non
  è pinnata.
- `publish-images.yml:27` ha ancora come trigger il branch
  `claude/review-tecnica`, ormai superato.
- `ANTHROPIC_API_KEY` è bloccante nel selftest (`start.sh:29`), ma il
  runbook la marca ⚠️ come opzionale.

---

## 2. Correzioni proposte per documento

Priorità:
- **P0**: induce in errore chi esegue (procedura sbagliata, fatto
  falso usato per decidere);
- **P1**: stato vecchio in un documento di ingresso;
- **P2**: imprecisione minore.

### 2.1 `README.md`

| # | P | Dove | Oggi dice | Realtà / evidenza | Proposta |
|---|---|---|---|---|---|
| R1 | P0 | §9 passi 4–5 | Registrazione manuale in Flowise → API key → `docker compose up flowise-init` | `import_chatflows.py` non crea né aggancia la credential OpenAI: i 2 chatflow L2 restano senza modello. In M7 si è usato `ops/runpod/flowise_bootstrap.py` (bootstrap → `flowise-init` → ribootstrap), vedi `docs/logbook_fase7.md:68-74` | Riscrivere i passi 4–5 sulla sequenza reale di M7: `OPENAI_API_KEY` in `.env`, `FLOWISE_URL=http://localhost:${FLOWISE_PORT}` e `CALIPER_ENV_FILE=.env python ops/runpod/flowise_bootstrap.py`, poi `flowise-init`, poi di nuovo il bootstrap. Lasciare la strada manuale come alternativa, includendo il passo "crea la credential OpenAI e agganciala ai nodi ChatOpenAI dei 2 chatflow L2" |
| R2 | P0 | §8 Capacity | "capped at 2 GB per job via `RLIMIT_AS`" | `CALIPER_AS_LIMIT_MB: "16384"` (`docker-compose.yml:206`, ricalibrato in M7) | "capped via `RLIMIT_AS` (16 GB in compose, ricalibrato in M7 — 2 GB causava SIGSEGV)"; rivedere di conseguenza la stima della RAM |
| R3 | P1 | §9 "What's not automated yet" | "Only Livello 2.5 has a chatflow so far — Livello 2 doesn't yet" | 3 chatflow versionati dal M6 (`services/flowise/chatflows/manifest.json`) | Togliere il punto |
| R4 | P1 | idem | `prusaslicer` mount paths "deduced, not inspected" | Verificati in M7, entrypoint corretto (`docker-compose.yml:402-411`) | Togliere il punto |
| R5 | P1 | Abstract | "as of milestones M1–M3 … generation orchestration, ground-truth dataset, and retrieval stages remain largely undeveloped" | Orchestrazione e retrieval implementati e provati dal vivo (M4, M6, M7) | "as of v0.1.0-beta.1 (M1–M7) — verification, generation orchestration and virtual retrieval implemented and live-tested end-to-end for one feature domain; the physical ground-truth dataset (L6) is not yet built (M8)" |
| R6 | P1 | §7 apertura + M3/M4 | "Architecture defined."; M3 "Not yet done: real run with a live model — see open issue #4"; M4 "see open issue #5" | Run live fatto in M6; #5 è **chiusa** | Aggiornare l'apertura; M3: "live L2 generation done in M6 (param_first); sketch_first strategy itself never run live — #4 still open"; M4: togliere "open" |
| R7 | P1 | Contributing | "current milestone (M4 …, issue #5)"; "12+ verification scripts" | Milestone corrente M8 (#20); 22 script | "current milestone (M8, issue #20)"; "the 22 verification scripts" |
| R8 | P1 | Tabella dei servizi §8 | Flowise `flowiseai/flowise`; mancano `slicer-watcher` e `flowise-init` | Immagine `caliper-flowise:3.1.4-patched` costruita in locale (`docker-compose.yml:234`); `slicer-watcher` alle righe :432-441; `flowise-init` alla :291 | Correggere la riga Flowise; aggiungere le due righe |
| R9 | P1 | §9 passo 6 | La tabella di verifica non ha Prompt to Part | Pagina servita dalla dashboard su `/prompt-to-part.html` (`services/dashboard/app.py:851`) | Aggiungere la riga `http://localhost:8000/prompt-to-part.html` |
| R10 | P2 | §7 | "14 through M4, 21 after M5" | 22 | "22 as of v0.1.0-beta.1" |
| R11 | P2 | §9 passo 2 contro §8 | "~10 GB" contro "~13 GB compressed" | — | Un solo numero, scritto in §8, a cui il §9 rimanda |
| R12 | P2 | License | "TBD." | `LICENSE` = MIT, © 2026 DanieleS | "MIT — see [`LICENSE`](LICENSE)" |
| R13 | P2 | §4 | Livelli 3–6 "invoked as Custom Tool/HTTP calls" | Orchestrati da `generate_and_verify.py` fuori da Flowise; Custom Tool scartato in v13 (vedi A7) | "orchestrated by an external script (`generate_and_verify.py`), never from inside a Flowise flow" |

### 2.2 `CLAUDE.md`

| # | P | Dove | Oggi | Proposta |
|---|---|---|---|---|
| C1 | P0 | Stato, "M1–M7 CHIUSE" | M3 è 🟡 in `logbook.md:103`; issue #4 aperta | "M1–M2, M4–M7 chiuse; M3 mergiata ma col criterio originale (sketch_first E2E dal vivo) non soddisfatto — issue #4 aperta, decisione dell'utente: chiuderla o ripianificarla" |
| C2 | P1 | "Fix operativi post-beta.1 (2026-08-26, PR #38)" | I commit sono del 2026-08-30/31 | "(2026-08-31, PR #38)" |
| C3 | P1 | Mappa, riga executor: "(default = produzione, override = pod)" | Falso: i default del codice sono valori storici; la produzione li sovrascrive nel compose, il pod solo AS/STACK (tabella §2.6) | "default nel codice = storici; produzione Docker = `docker-compose.yml` §verifier-executor (M7); pod = `start.sh` (solo AS/STACK) — tabella unica in `ops/runpod/README.md` §Knob" |
| C4 | P1 | Mappa: "Capire una milestone passata (M1–M5)" | Mancano M6 e M7, `CHANGELOG.md`, `report_m7_run0.md` | Aggiungere le righe "M7 / topologia Docker → `logbook_fase7.md` + `report_m7_run0.md` (handoff = issue #19)", "Storico rilasci → `CHANGELOG.md`", "Prompt to Part → `services/dashboard/`, issue #35/#36" |
| C5 | P1 | "issue **#18** (canale di supervisione M6+)" | La #18 è chiusa | "#18 (storico M6); canale M8: #20" |
| C6 | P1 | Trappole/direttiva 7: "un pod volume muore col pod" | Corretto, ma nessun documento spiega il rischio: tutti prescrivono il Network Volume | "…se per errore si crea un *pod volume* invece del Network Volume `caliper-artifacts`, muore col pod: controllare il tipo in creazione" |
| C7 | P2 | Ruoli e canali: "comportamento non coperto da un verify = non garantito" | `services/dashboard/` (RO→403, PUBLIC_ACCESS) senza verify | Dichiarare la riserva in Stato, oppure aprire un task per `verify_dashboard_ro_mode.py` |
| C8 | P2 | Immagine pod di riferimento `git-fe90a0b` | Il run1 è girato su `git-de8d4fb`; dopo `fe90a0b` le immagini includono il chatflow L2.5 per compose (§1.1); nessun documento registra il boot-smoke di `fe90a0b` | Aggiungere il link alla run Actions del boot-smoke e l'avviso del §1.1 |

### 2.3 `CHANGELOG.md` e `docs/logbook.md`

| # | P | Dove | Oggi | Proposta |
|---|---|---|---|---|
| L1 | P1 | `logbook.md` "Un logbook per fase" | Cita solo fase1–4 | Aggiungere fase5, 6, 7, `logbook_runpod_run0.md`, `report_m7_run0.md` |
| L2 | P1 | `logbook.md`, sotto la tabella | "coerentemente con lo stato 'concept / pre-implementazione'" | "pre-release v0.1.0-beta.1" |
| L3 | P1 | `logbook.md`, riga M1 | "Non ancora eseguito dentro il container `verifier-executor` reale" | Aggiungere "→ eseguito in M7 (topologia Docker reale)" |
| L4 | P1 | `logbook.md` riga M5 e `logbook_fase5.md:5` | "(C1-C8, C10) chiusa" | "C1–C7, C10 (C8 rinviata a M6/M7)", coerente con `logbook_fase5.md:461` |
| L5 | P1 | `logbook.md` righe M6/M7 + PPR | "conferma live di C2" | "esiti GO/NO-GO osservati dal vivo; FAIL finale `gauge_check_nogo_no_interference` verificato **nel sorgente**, non eseguito dal loop (orchestratore bypassato, `logbook_fase6.md:831-841`)". Direttiva 1: proporre un E2E-4bis attraverso `generate_and_verify.py` |
| L6 | P1 | Sintesi "9/9" e "TC-E2E-1..7 verde" | E2E-3 è passato solo sui criteri meccanici: il FAIL viene da `RLIMIT_CPU`, non dall'irrealizzabilità geometrica | Aggiungere "(E2E-3 PASS sui soli criteri meccanici del retry loop)" in logbook, CLAUDE.md e README |
| L7 | P2 | "Prima build Docker della storia del progetto" (logbook, CHANGELOG M7, piano, README) | `publish-images.yml` aveva già buildato le 4 immagini in CI prima di M6 (lo dice `piano_recupero.md:148-152`) | "prima build locale e primo `docker compose up` reale" |
| L8 | P2 | CHANGELOG [Unreleased]: "gli altri 10 servizi" | 10 servizi `unless-stopped` **incluso** Flowise → gli altri sono 9 | "gli altri 9" |

### 2.4 `docs/architettura-prototipo-mesh-llm.md` (MD) e `docs/architecture.html` (HTML)

Il documento di architettura è fermo a v15 (pre-M1). Più che correggere
riga per riga conviene **ristrutturarlo**:
- §Stato attuale: una tabella breve «Livello | Stato | Evidenza |
  Milestone» che rimanda a `logbook.md`;
- le voci v1–v15: in un'appendice «Storico decisioni»;
- §Prossimi passi: sostituito con un rimando a M8.

Correzioni puntuali ancora necessarie (verificate):

| # | P | Dove | Oggi | Realtà |
|---|---|---|---|---|
| A1 | P1 | MD:3 | "bozza di progettazione. Nessun codice ancora scritto" | M1–M7 chiuse |
| A2 | P1 | MD:706, MD:192-198 | Verificatore L3 "non ancora scritto", "solo controllo statico" | `/verify` e `/gauge-check` (`services/verifier/app.py:229,264`). Contraddice anche MD:581/626 |
| A3 | P1 | MD:704 | STEP+STL "non implementato" | `run_and_measure.py:159-162` (STEP), STL derivata nella dashboard (`app.py:476`) |
| A4 | P1 | MD:714, MD:740-754 | E2E "mai testata", "primo avvio reale" da fare | M6 9/9, M7 7/7 |
| A5 | P1 | MD:600-603; MD:281 e HTML:452 | "Nessun retry automatico"; "3–5 tentativi" | `MAX_RETRY_ATTEMPTS=3`, temperature 0.0/0.3/0.6 (`retry_policy.py:54`, `generate_and_verify.py:136`) |
| A6 | P1 | MD:616-621 | Solo `thread` definito | `thread`, `clearance_fit`, `snap_fit` sono `defined: true` (`presets.json`) |
| A7 | P1 | MD:100-101, 399-402; HTML:566, 597; `index.html`:300 | L3–L6 "richiamati da Flowise come Custom Tool" | Contraddice la decisione v13 nello stesso MD (:592-597); orchestrati da `generate_and_verify.py` |
| A8 | P1 | MD:205, HTML:469, `config/prusaslicer/caliper-pla.ini:6` | `prusa-slicer-console --export-gcode …` | Il binario è `/app/prusa-slicer` (`docker-compose.yml:411`, `watch.sh`) |
| A9 | P1 | MD:634-641 | Limiti di 10 s / 2 GB | Default nel codice; in produzione 25 s / 16 GB / 405 s (`docker-compose.yml:206-209`) |
| A10 | P1 | MD:701 | Conferma umana di L2.5 "non progettata" | `--confirm` (`verify_confirm_flag.py`), flusso Normalize→Generate in Prompt to Part |
| A11 | P1 | MD:118-121, HTML:575, `index.html`:302 | Dashboard "statica, nessuna logica"; `services/landing/dashboard.html` | FastAPI con `/api/*` (`services/dashboard/app.py`); il path citato non esiste |
| A12 | P1 | HTML:519, MD:249-251 | Retrieval ibrido presentato come esistente | Il filtro esatto non esiste: `qdrant.search` senza `Filter` (`stream-agent/app.py:317`); solo similarità semantica su 2 collezioni |
| A13 | P2 | MD:409 (Rischio #11) | `flowiseai/flowise:latest` | Pinnato a 3.1.4 e patchato (`ops/docker/flowise/Dockerfile`) |
| A14 | P2 | MD:404-408, HTML:531 (Rischio #10) | Il consumer loop dello stream-agent va ancora sostituito | Indexer scritto (M4), 2 collezioni |
| A15 | P2 | MD:150, HTML:419 | "Fase A: GPT/Gemini" | Unico provider cablato: ChatOpenAI `gpt-4o-mini` |
| A16 | P2 | HTML | 10 rischi contro gli 11 del MD; nessuna data né stato | Allineare; aggiungere una riga di stato e tag per nodo (implementato / parziale / M8 / Fase B) |
| A17 | P1 | MD + HTML (mancante) | — | Mancano: gauge-check GO/NO-GO (il cuore del progetto), strategie L2 `free_code`/`sketch_first`/`param_first`, topologia (`verifier-executor`, `docker-socket-proxy`, `slicer-watcher`, `flowise-init`), flag `PUBLIC_ACCESS`/`PROMPT_TO_PART_MODE`, rischio #35 come Rischio #12, porte parametrizzate (PR #38) |
| A18 | P2 | MD:213-215 | Temperature ugello/piatto "DA DEFINIRE" | Ancora vero, ma il primo G-code di M7 usa i default di PrusaSlicer: va dichiarato non valido per il loop fisico M8 |

### 2.5 `index.html`

| # | P | Dove | Oggi | Proposta |
|---|---|---|---|---|
| I1 | P1 | :196-198 | "as of milestones M1–M3" | "as of v0.1.0-beta.1 (M1–M7)"; contraddice la sua stessa tabella (:337) |
| I2 | P2 | :171, :368 | license TBD | MIT |
| I3 | P2 | :170, :315 | badge "early prototype"; "an architecture and a set of open questions" | badge `v0.1.0-beta.1`; "pre-release live-tested end-to-end on one feature domain" |
| I4 | P2 | :354, :361 | "21 after M5"; test locale "optional extra of M6" | 22; "not executed in M6, unscheduled (Phase B, Risk #1)" |

### 2.6 Documentazione operativa (RunPod, CI, calibri)

**Tabella unica dei knob dell'executor**, da mettere in un solo posto
(`ops/runpod/README.md` §Knob) e da citare negli altri documenti invece
di ripetere i numeri:

| Knob | Default nel codice | `docker-compose.yml` (M7) | Pod (`start.sh`) | CI |
|---|---|---|---|---|
| `CALIPER_AS_LIMIT_MB` | 2048 | 16384 | 16384 | — |
| `CALIPER_STACK_LIMIT_MB` | (nessun limite) | 2 | 2 | — |
| `CALIPER_CPU_LIMIT_S` | 10 | 25 | (default 10) | — |
| `GAUGE_CHECK_CPU_LIMIT_SECONDS` | 140 | 405 | (default 140) | 400 |
| `GAUGE_CHECK_TIMEOUT_SECONDS` (wall) | 210 | (default) | (default) | — |
| `GAUGE_CHECK_HTTP_TIMEOUT_SECONDS` | 200 (costante, vedi §1.2) | — | — | — |

| # | P | Dove | Oggi | Proposta |
|---|---|---|---|---|
| O1 | P0 | `ops/runpod/README.md`, runbook §0.4 | Nessun avviso sul `baseUrl` | Nuova voce di checklist: "chatflow L2.5 punta a `ollama:11434` (compose): sul pod va corretto prima dell'import" (fino al fix §1.1) |
| O2 | P1 | `ops/runpod/README.md:43`, `piano_recupero.md:260,280` contro runbook:48,109 | GPU 4090 contro 3090; costi diversi | Un'unica fonte (il runbook); annotare l'hardware reale: run0 RTX 3090 / 256 vCPU visibili; run1 RTX A6000 / 128 visibili, ~13.6 reali |
| O3 | P1 | `ops/runpod/README.md:37` | "(o `:latest` da develop)" | Contraddice il runbook ("mai `:latest`"): "`:latest` solo per prove non riproducibili" |
| O4 | P1 | `ops/runpod/README.md:41` | Porte 3010 e 8000 esposte | Sul pod non c'è nessun servizio su quelle porte (`supervisord.conf`) |
| O5 | P1 | `ops/runpod/README.md:65-78` | "Problemi noti" solo per run0 | Aggiungere quelli di run1 risolti in immagine: SSRF (`HTTP_SECURITY_CHECK`), password a 4 classi, `taskset` da cgroup, `RETRY_LOG_PATH` |
| O6 | P1 | `ops/runpod/README.md:100-106` (Ciclo di vita) | Mancano bootstrap Flowise, taskset, export AS/STACK | Completare la sequenza di boot (`start.sh:198-260`) |
| O7 | P1 | `ops/runpod/README.md:28-31`, `supervisord.conf:8`, `Dockerfile:8` | "isolamento attivo = scope M7" | "eseguito in M7, 3/3" |
| O8 | P1 | runbook:79-80 | Il boot stampa `SELFTEST` | Solo con `--selftest` (gate CI), non al boot normale |
| O9 | P1 | runbook:69, 85-88; README pod :82-84, 107-109 | Fase 2 = M6, `handoff_m6*.md` | Generalizzare: "milestone corrente, handoff del run" |
| O10 | P1 | `config/gauges/README.md:89-96` e `manifest.json` (`verification_status` di `thread_M6_ISO68-1`) | "Non ancora verificato contro un foro filettato reale prodotto dalla pipeline L2" | Verificato in M3 (compilatore), M6 ed M7 E2E-2 (GO 0.305925 mm³ PASS, NO-GO 20.158069 mm³ FAIL) |
| O11 | P2 | `config/gauges/README.md:75-81` | `/gauges` read-only | Vero in compose; sul pod è un symlink scrivibile (`start.sh:127`) |
| O12 | P2 | `regression.yml:6-8, 44-58` (commenti) | "12 script"; limite CPU "100s" | 22; 140 di default nel codice, 405 in compose, 400 in CI |
| O13 | P2 | `start.sh:13`, `agent_bus.sh:17-18` (commenti) | Credential "configurata nella UI"; avvio da `/workspace/agent_bus.sh` | Credential creata in automatico dal bootstrap; avvio automatico da `start.sh` |
| O14 | P2 | `.env.example:57-59` | `FLOWISE_USERNAME`/`FLOWISE_PASSWORD` senza avviso | "Inerti con Flowise 3.x (account/JWT): lasciare vuoti" (trappola già nota in CLAUDE.md) |

### 2.7 `docs/piano_recupero.md` e `docs/review_tecnica.md` (documenti vivi senza stato)

| # | P | Proposta |
|---|---|---|
| V1 | P1 | `piano_recupero.md`: riquadro «Stato al <data> @ <sha>» sotto il titolo e marcatore per fase: M5 ✅ PR #22, M6 ✅ PR #25/#26, M7 ✅ PR #31, M8 ⏳ #20 |
| V2 | P1 | `review_tecnica.md`: banner «Documento storico (2026-08-21)» e un §0 «Stato attuale C1–C11» (tabella §3), mantenuto **solo** lì |
| V3 | P1 | Piano :190 (E2E-7): leva `GAUGE_CHECK_CPU_LIMIT_SECONDS` → **`GAUGE_CHECK_TIMEOUT_SECONDS`** (`logbook_fase6.md:451-515`). Stesso errore in `handoff_m6.md:104`, da segnare con una nota a margine |
| V4 | P1 | Piano :65 (C8): "mitigata per ambiente; il budget wall-clock primario e il pinning dei thread OCC previsti non sono stati realizzati — decisione aperta" |
| V5 | P1 | Piano :188 (E2E-5): la clausola `/chat` con `[physical]`/`[virtual]` non è mai stata eseguita: va dichiarata o ripianificata in M8 |
| V6 | P2 | Piano :157: M7 ha usato la build locale; `docker-compose.ghcr.yml` è incompleto (Flowise patchata non su GHCR) |
| V7 | P2 | Piano :169, :347: chatflow L2 già versionati; Flowise pinnato e patchato; dichiarare i `:latest` rimasti (§1.4) |
| V8 | P2 | Piano :328, :335: "handoff come commento sull'issue", "le sessioni non aprono PR": allineare a CLAUDE.md, direttiva 3 |
| V9 | P2 | Piano :124: "8 test nuovi + 14" contro logbook "7 nuovi/estesi, 21 totali": "8 TC (7 script nuovi + 2 estesi)" |

---

## 3. Stato reale delle criticità C1–C11 (proposta per il §0 di `review_tecnica.md`)

| C | Stato | Evidenza |
|---|---|---|
| C1 bbox vs foro | ✅ Chiusa (M5), confermata dal vivo (M6/M7) | TC-M5-1; `presets.json` thread `dimensional_check: "gauge"`; E2E-2 |
| C2 solo GO nel loop | ✅ Chiusa nel codice (M5); ⚠️ FAIL finale mai osservato attraverso il loop | `generate_and_verify.py:698-705`; `logbook_fase6.md:831-841` |
| C3 `snap_fit` crash | ✅ Chiusa in sandbox (TC-M5-3); mai esercitata dal vivo | `logbook_fase5.md` Blocco C |
| C4 sketch-first fragile | ✅ Chiusa con `param_first` (M5); `sketch_first` mai provata dal vivo (#4 aperta) | `verify_param_first.py` |
| C5 chiave/esclusione memoria | 🟡 Parziale: codice chiuso (M5), provenienza nello schema L6 → M8 | TC-M5-6; #20 |
| C6 id Qdrant | ✅ Chiusa (M5), dal vivo in M6/M7 | `stream-agent/app.py:89-108` |
| C7 verdetto falsificabile | ✅ Chiusa (M5); riserva: `/models` leggibile dal processo non fidato | `logbook_fase5.md:466` |
| C8 budget CPU | 🟡 Mitigata per ambiente, non risolta strutturalmente | 140 s pod / 405 s e 25 s compose; `CALIPER_CPU_LIMIT_S` non calibrato sul caso pesante |
| C9 sistema mai integrato | ✅ Chiusa | M6 9/9, M7 7/7 |
| C10 secondari | 🟡 Parziale | Aperti: `_indexed_files` senza limite (`stream-agent/app.py:130`), watcher seriale, epsilon non versionati coi calibri |
| C11 L6 vuoto / conferma L2.5 | 🟡 Parziale: `--confirm` fatto (M6); L6 vuoto → M8 | `verify_confirm_flag.py`; #20 |

---

## 4. Documenti storici: marcatore mancante

Sono istantanee corrette e **non vanno riscritte**. Manca però un
banner in testa che dica che sono superate. I più rischiosi sono quelli
imperativi o citati da CLAUDE.md come fonte.

Banner proposto (una riga, uguale per tutti):

```
> **STORICO** — <eseguito/scritto> il <data>, <esito, PR #n>. Superato da: <doc>. Non rieseguire come istruzioni.
```

| Documento | Perché serve | Superato da |
|---|---|---|
| `docs/checklist_post_riavvio_run1.md` | **Rischio alto**: caselle `[ ]` aperte su fix ormai committati (PR #25); resta valida solo la §5 `RETRY_LOG_PATH` | `ops/runpod/README.md` §Problemi noti |
| `docs/handoff_m6.md`, `docs/handoff_m6_run1.md` | Imperativi ("si legge questo, si lavora"); CLAUDE.md li indica come fonte della suite; GPU e vCPU valgono solo per run0; leva E2E-7 sbagliata | Da riusare come specifica TC-E2E, con le correzioni note |
| `docs/handoff_m1..m5.md`, `docs/handoff_review.md` | "Prompt pronto, copiabile così com'è" | Milestone chiuse, `review_tecnica.md` |
| `docs/report_run0.md` §8 | "SIGSEGV … NON ancora validato" | `logbook_fase6.md` (risolto) |
| `docs/logbook_runpod_run0.md` | "non ancora mergiato", "Prossimi passi" | run1, PR #24/#25 |
| `docs/logbook_fase6.md` | Placeholder "(in corso)" a :10 e :24-26; sezioni ROSSE senza rimando al loro VERDE (:90 → :613, E2E-3, E2E-7) | Aggiungere una sintesi finale in testa e rimandi "→ superato, vedi §…" |
| `docs/logbook_fase7.md:243-246` | "Nessuna PR aperta/mergiata" | PR #31 mergiata (`report_m7_run0.md:7`) |
| `docs/retrospettiva_m6_bringup.md:83-95` | Azioni 6–8 senza ✅ | Codificate in CLAUDE.md, direttive 9/5/7 |
| `docs/project_plan_review_2026-08-25.{html,docx}` | Istantanea rev.4; :615 attribuisce la verifica al supervisore (era la stessa sessione esecutrice); :736 vCPU errate; :858 "aperto per M7" | Banner "istantanea al 2026-08-25" |
| `docs/bozza_commento_issue18_run1.md:5`, `logbook_fase6.md:8` | Link a `claude/m6-rerun-run1`, branch cancellato | PR #26 / `develop` |

---

## 5. Metodo proposto per mantenere aggiornata la documentazione

Il problema di fondo non è la pigrizia: è che **lo stesso fatto è
scritto in 5–7 posti**. Lo stato delle milestone, per esempio, sta in
README (×3), `index.html`, CLAUDE.md, CHANGELOG, logbook, piano e PPR.
Ogni chiusura di milestone ne aggiorna 3 o 4. La regola scritta in
`logbook.md` §"Processo di handoff e CI" ("aggiornare README e
index.html nella stessa PR") esiste dal M3, ma è un'istruzione, non un
controllo: per la direttiva del progetto stesso, "un comportamento non
coperto da un verify è un comportamento non garantito".

### 5.1 Una fonte per fatto
| Fatto | Fonte unica | Gli altri documenti… |
|---|---|---|
| Stato delle milestone | `docs/logbook.md` §Milestone | riassumono in una riga e linkano |
| Storico dei rilasci | `CHANGELOG.md` | — |
| Stato C1–C11 | `docs/review_tecnica.md` §0 | linkano |
| Knob, budget e timeout | `ops/runpod/README.md` §Knob (tabella §2.6) | citano il nome della variabile, mai il numero |
| Topologia, porte, immagini | `docker-compose.yml` (i commenti sono la documentazione) + tabella dei servizi nel README | l'architettura linka |
| Hardware e costi RunPod | `docs/runbook_runpod.md` | linkano |

### 5.2 Tre classi di documento, dichiarate in testa
- **VIVO**: README, CLAUDE.md, CHANGELOG, logbook.md, architettura,
  piano, runbook, `ops/runpod/README.md`, `config/gauges/README.md`.
  Portano `Ultimo allineamento: <data> @ <sha>`.
- **STORICO**: handoff, logbook di fase, report, checklist, PPR.
  Portano il banner del §4 alla chiusura della milestone; dopo, non si
  toccano più.
- **GENERATO**: `index.html`, `architecture.html`. Idealmente derivati
  da un sorgente (vedi 5.4); finché non lo sono, vanno nella checklist.

### 5.3 Un `verify_docs.py` in `regression.yml`, sulla scia degli altri 22
Controlli deterministici, senza rete (salvo dove indicato), rossi in CI
se falliscono:
1. **Link e percorsi**: ogni path relativo citato nei `.md` e negli
   HTML esiste. La base è già pronta: lo script di controllo link usato
   in questo audit.
2. **Conteggio dei verify**: il numero di `verify_*.py` è uguale al
   numero di step in `regression.yml`, ed è uguale al numero citato in
   README e `index.html`.
3. **Knob**: i valori nella tabella unica coincidono con i default nel
   codice (parse di `os.environ.get(..., "N")`), con `docker-compose.yml`
   e con `start.sh`.
4. **Invarianti dei timeout**: HTTP > wall del watcher > … È il test
   che avrebbe intercettato il §1.2.
5. **Servizi**: ogni servizio del compose compare nella tabella dei
   servizi del README; ogni variabile `${VAR}` del compose compare in
   `.env.example`.
6. **Banner**: ogni `docs/handoff_*`, `docs/report_*` e
   `docs/checklist_*` ha la riga `STORICO` oppure `VIVO`.
7. **Preset ↔ L2.5**: ogni preset `defined: true` compare nell'enum
   `feature` del chatflow L2.5. È il test che avrebbe intercettato il
   §1.3.
8. *(opzionale, con rete)* Le issue citate come "open" nel README sono
   davvero aperte (`gh api`).

Con la regola rosso→verde (direttiva 1): prima di correggere i
documenti, il verify va visto fallire sullo stato attuale. Oggi i
controlli 2, 4, 5 e 7 sono rossi, e questa è la prova che mordono.

### 5.4 Checklist "chiusura milestone" (nel template delle PR e in CLAUDE.md)
```
- [ ] logbook.md: riga milestone aggiornata (fonte primaria)
- [ ] CHANGELOG.md: voce aggiunta
- [ ] README banner + §7, index.html tabella Status: una riga ciascuno, link al logbook
- [ ] CLAUDE.md: "Stato" + Mappa documenti (nuovi doc aggiunti)
- [ ] handoff/logbook della milestone: banner STORICO
- [ ] piano_recupero §Stato e review_tecnica §0, se toccati
- [ ] verify_docs.py verde
```
In più, ogni 2–3 milestone (o prima di ogni release), una sessione
"technical writer" come questa: un audit completo contro il codice,
che produce un documento `docs/audit_documentazione_<data>.md`.

---

## 6. Piano di applicazione proposto

Tutte le PR vanno sul branch di sessione e le mergia l'utente.

1. **PR A — documenti di ingresso (P0+P1)**: README (R1–R13), CLAUDE.md
   (C1–C8), logbook/CHANGELOG (L1–L8), `index.html` (I1–I4),
   `.env.example` (O14).
2. **PR B — operativi**: `ops/runpod/README.md` con la tabella dei knob,
   runbook (O1–O9), calibri (O10–O11), commenti CI e ops (O12–O13).
3. **PR C — banner storici** (§4) + §0 di `review_tecnica.md` +
   §Stato di `piano_recupero.md` (V1–V9).
4. **PR D — architettura**: ristrutturazione MD+HTML (§2.4).
   È la più lunga: va concordata con l'utente.
5. **PR E — `verify_docs.py`** in `regression.yml`, prima visto rosso,
   poi verde dopo A–D.
6. **Issue al supervisore** (codice, direttiva 4): §1.1 `baseUrl`
   pod/compose, §1.2 catena dei timeout, §1.3 `clearance_fit` in L2.5,
   §1.4 pinning delle immagini. Decisione dell'utente: chiudere o
   ripianificare la #4 (sketch_first).

---

## 7. Esito della revisione del Supervisor (2026-12-21)

- Piano A–E approvato con condizioni:
  - A va fatta dopo il merge di `claude/adeguamento-f1` e rebasata su quel branch;
  - E coincide con il loro F2, quindi resta un solo strumento: `verify_docs.py`;
  - C si può fare subito, D per ultima.
- §1.1–§1.3 confermati e aperti come issue `finding`:
  [#42](https://github.com/danielesalpietro/caliper-cad/issues/42) (`baseUrl` pod/compose),
  [#43](https://github.com/danielesalpietro/caliper-cad/issues/43) (catena dei timeout),
  [#44](https://github.com/danielesalpietro/caliper-cad/issues/44) (`clearance_fit` in L2.5).
  Le opzioni di fix sono elencate e non scelte: decide l'utente.
- I documenti di governance appartengono al Supervisor e li aggiorna lui:
  `CLAUDE.md`, `docs/governance.md`, `metodo.md`, `docs/roadmap.md`,
  `docs/workorders-onboarding.md`, `docs/glossario.md`. Le correzioni C1–C2
  del §2.2 sono già applicate su `claude/adeguamento-f1` (`7d09766`).
- Le correzioni puramente fattuali sono applicate subito, nella PR di questo
  branch: R6 (parte #5), R7, R10, R12, I2, I4, L1–L4, L8, O10 (README dei
  calibri), O12, O14, più il link rotto di `bozza_commento_issue18_run1.md`.
- **In attesa dell'osservazione dal vivo** (WO-M8.0 sul nodo Z620, report in
  `report/`):
  - README §8/§9: R1, R2, R3, R4, R8, R9, R11;
  - sintesi M6/M7: L5, L6, L7.

### 7.1 Esiti di WO-M8.0 applicati (2026-12-21)

Fonte: `report/m8-bringup-z620.md` sul branch `claude/wo-m8-0-bringup-z620` (`dd58460`, `80cbc49`).

- **R2** (README §8): `RLIMIT_AS` è 16 GB, misurato nel container; picco RSS ~0,56 GB.
- **R1** (README §9): la procedura validata è il bootstrap
  (`flowise_bootstrap.py` → `flowise-init` → di nuovo il bootstrap). È stata
  eseguita in M7, compresa la credential, e in WO-M8.0 da zero, senza credential
  perché mancava la chiave. Il percorso manuale è dichiarato **non provato**.
  Aggiunto anche l'avviso sui volumi riusati (`COMPOSE_PROJECT_NAME`), dopo
  l'incidente del bootstrap in WO-M8.0.
- Applicate anche:
  - **R3**, **R4**: tolti due punti superati da «What's not automated yet»;
  - **R8**: righe `flowise-init` e `slicer-watcher`, e immagine Flowise patchata;
  - **R9**: URL di Prompt to Part;
  - **R11**: un solo numero per il pull delle immagini.
- **L5** (README, logbook): per C2 il FAIL finale è verificato nel codice, non
  eseguito attraverso il loop, ed è riconfermato così in WO-M8.0.
- **L6** (README): riserva su E2E-3.
- Correzione al §2.6, punto O14: `FLOWISE_USERNAME`/`FLOWISE_PASSWORD` sono inerti
  per Flowise ma **le legge `flowise_bootstrap.py`**. Il commento in
  `.env.example` è stato corretto di conseguenza.
- Restano da fare: **L7** e il `verification_status` del manifest dei calibri.

### 7.2 PR E — `scripts/verify_docs.py` (2026-12-22)

Implementato con i controlli D1–D5 e C1–C2. D1–D5 corrispondono ai punti
1, 2, 5, 6 del §5.3, con l'aggiunta dei termini superati del piano F2.3;
C1–C2 ai punti 4 e 7. Gira come job separato `verify-docs` in
`regression.yml`.

- **Rosso** osservato su `develop` @ `d8fcd55`: D1–D5 tutti FAIL.
- **Verde** dopo le PR #45 e #47, più due correzioni in questa PR:
  il percorso inesistente nell'architettura e il banner su `report_m7_run0.md`.
- **C1 (#43) e C2 (#44)** risultano XFAIL. Una prova di mutazione dimostra
  che diventano FAIL appena il codice viene corretto, così ci si ricorda di
  attivarli.
- **Non implementati:** i knob confrontati con una tabella unica (manca la
  tabella, PR B) e lo stato online delle issue citate.
