# CLAUDE.md — faro per ogni sessione CALIPER

Leggi questo file **prima di agire**. Se sei una sessione esecutrice con un work order (WO), leggi PRIMA
questo file, POI la issue del WO. Esiste per curare l'amnesia delle sessioni: le direttive chiave sono QUI,
il dettaglio è nei documenti citati. La governance completa è in `docs/governance.md` (fa fede), il metodo
in `metodo.md`.

> **Regola d'oro:** prima di toccare un'area, leggi il documento che la governa (§8). Non ricostruire da
> zero ciò che è già scritto: è già stato pagato una volta, spesso in ore di GPU. **Una fonte per fatto:**
> questo file riassume e cita, non ricopia; i fatti stanno nei report e nei logbook.

---

## 1. Scopo e fase attuale

Layer di verifica deterministica per CAD generato da LLM: prompt → normalizzazione (L2.5, Ollama locale) →
generazione codice CadQuery (L2, ChatOpenAI) → esecuzione isolata → collaudo con calibri virtuali GO/NO-GO
(booleane OCC) → retry loop → memoria virtuale/fisica (L6/L7, Qdrant) → slicing (L4). Architettura:
`README.md` e `docs/architettura-prototipo-mesh-llm.md`; termini in `docs/glossario.md`.

- **Repo pubblico**, con release: ciò che entra qui è pubblicato.
- **Fase:** M1–M7 e M7+ «Prompt to Part» chiuse, tranne M3 chiusa solo in parte (issue #4 aperta, `docs/roadmap.md`) (dettaglio: `docs/logbook.md` §Milestone e stato,
  `CHANGELOG.md`). Prima release `v0.1.0-beta.1` (26/08/2026). **Prossima: M8** (schema L6 + primo loop
  fisico, #20), con i WO in `docs/roadmap.md`. Progetto fermo dal 31/08/2026 al 20/12/2026: i prompt di M8
  sono stati rigenerati il 20/12/2026.
- **In corso (20/12/2026):** piano di adeguamento di metodo e struttura sul modello di
  `catapult-v2-reverse-engineering-lab` (`docs/piano_adeguamento_metodo.md`, decisioni D1–D6).
- **Scelte esplicite dell'utente da non «correggere»:** nessun controllo di accesso su `/api/generate`
  (chiama GPT a pagamento, pagina pubblica senza limite di frequenza) per accelerare, tracciata in #35
  (25/08/2026); la dashboard **non** è mai gated da `PUBLIC_ACCESS`, altrimenti un OFF da remoto toglierebbe
  l'accesso al pannello che dovrebbe rimetterlo ON.

## 2. Direttive non negoziabili (il metodo che ha funzionato)

Origine di ciascuna in `docs/governance.md` §2.

1. **Niente «pronto» senza un'esecuzione osservata.** Un esito si dichiara solo con l'output reale davanti;
   un fix si dimostra rosso→verde (il rosso osservato PRIMA è la prova che il test morde).
2. **I numeri dipendenti dall'ambiente si rimisurano nell'ambiente.** Budget CPU, timeout, tolleranze: mai
   trasferiti per assunzione (vedi C8 e `docs/logbook_fase6.md`, E2E-8).
3. **Push incrementale sul branch di sessione, sempre.** Mai lavoro solo su una macchina remota (ha salvato
   il run0 e il run1). Mai commit diretti su `develop`; PR create su richiesta dell'utente, i merge li fa
   l'utente. **Mai squash** (D3, 20/12/2026).
4. **Fallimento reale → fix minimale, documentato, dichiarato.** Cambi a codice condiviso o architettura:
   proposta su issue GitHub, non decisione unilaterale.
5. **Segreti solo via env/Secrets** (`/workspace/.caliper_env` sul pod). Mai in chat, mai in argv, mai
   committati. Se uno finisce in chat → revoca immediata.
6. **Checklist pre-accensione prima di OGNI run a pagamento** (`docs/runbook_runpod.md` §0.4). «Build
   verde» ≠ «boot verde»: il gate è `pod-boot-smoke` (parte da solo sui push di contenuto su develop; per
   modifiche solo-workflow, dispatch manuale).
7. **Regola di costo**: blocco di configurazione su macchina a pagamento → harvest + stop, non debug live.
   Harvest VERDE prima di spegnere; un pod volume muore col pod, git è l'unica persistenza.
8. **Mai kill del supervisord principale** (PID 1: giù il container — incidente run0). Riavvii mirati:
   `supervisorctl -s unix:///run/supervisord.sock restart <programma>`.
9. **Handoff autosufficienti, dichiarati in anticipo.** Nessuno step scoperto a macchina accesa. Ogni run
   produce un logbook per-TC (input, comando, output reale, esito).
10. **Onestà prima dell'ottimismo**: un rosso documentato vale più di un verde non provato; le riserve si
    scrivono, non si smussano.
11. **Ogni esito porta la sua fonte** (D5, 20/12/2026): 🟢 live · 🔵 mock/CI · 📐 misura fisica ·
    📄 norma/doc · ⚪ dedotto · 🌐 web. Un 🔵 è una precondizione, mai una prova. Regole in `metodo.md` §2.
12. **Un finding significativo = una issue** al momento della scoperta (label `finding`). In fondo a ogni
    PR e issue di finding: **«Debito tecnico e rischi noti»** (D6, 20/12/2026).
13. **Rollback dichiarato prima di ogni passo** che cambia uno stato; senza rollback noto non si esegue.
    Prima si legge, poi si scrive.

## 3. Sistemi e accessi

| Sistema | Ruolo / vincoli |
|---|---|
| **Pod RunPod** | Bring-up M6; immagine di riferimento build- e boot-validata `ghcr.io/danielesalpietro/caliper-pod:git-fe90a0b`. A pagamento: G-PAY, regola di costo. Accensione e spesa le decide l'utente. Procedura: `docs/runbook_runpod.md`, `ops/runpod/README.md` |
| **POD AI** (D13, 20/12/2026) | Due nodi: **Z8 G4** (RTX PRO 4000) e **Z620** (RTX 5060 Ti 16 GB). CALIPER si testa su **uno dei due**, in una **finestra concessa da `hpc`**. `hpc` è owner del POD AI, responsabile del deploy di nuovi container e della contesa delle GPU tra progetti, e fornisce la configurazione attuale dei nodi (richiesta in corso). Nessun deploy, avvio o arresto di container CALIPER senza il GO diretto di `hpc`. Sui nodi niente rescan PCIe né riavvio della macchina senza chiederlo a `hpc` (regola di `hpc`, 28/12/2026: sul nodo ci sono schede di altri progetti); durante le finestre di manutenzione o backup annunciate da `hpc` non si tocca il nodo, nemmeno per riavviare un singolo container. Nodi condivisi: verificare sempre le porte occupate (`docker ps`); porte host parametrizzate (`QDRANT_PORT`, `QDRANT_GRPC_PORT`, `OLLAMA_PORT`, `FLOWISE_PORT`, PR #38). La Z8 ospitava la topologia Docker di M7/M7+ (allora con RTX 3090, `docs/report_m7_run0.md`): i numeri di M7 **non** si trasferiscono al nuovo nodo (direttiva 2). Da catapult-v2 ⚪: in caso di contesa catapult ha la precedenza su tutte le GPU (regola da confermare con `hpc`) |
| **GitHub** | `develop` è il branch principale; CI: `regression.yml` (verify), `publish-images.yml` (GHCR, tag `:git-<shortsha>`), `pod-boot-smoke.yml` (gate boot) |
| **Segreti** | solo env/Secrets: RunPod Secrets, `/workspace/.caliper_env` sul pod, `.env` locale (mai committato; modello in `.env.example`) |
| **Flag `.env`** | `PUBLIC_ACCESS` (0.0.0.0/127.0.0.1 per Flowise e Open WebUI), `PROMPT_TO_PART_MODE` (RW/RO, 403 anche lato server in RO) |

## 4. Sessioni e owner

- **Supervisor** — sessione «Supervisor Caliper-CAD»: coordina, è owner dei documenti vivi (questo file,
  `docs/governance.md`, `metodo.md`, `docs/roadmap.md`, `docs/workorders-onboarding.md`,
  `docs/glossario.md`), scrive i prompt dei WO, verifica al gate **rieseguendo, non rileggendo**. Non esegue
  i WO.
- **Sessioni esecutrici:** una per WO, branch `claude/wo-m<n>-<k>-<tema>`. Se bloccate su una decisione:
  **un** messaggio al Supervisor + commento sulla issue, poi stop. Il messaggio è effimero, fa fede la issue.
- **Revisore di coerenza:** sessione separata, sola lettura, dopo ogni milestone o ondata di WO
  (`docs/revisioni/`).
- **Canale di supervisione:** issue di supervisione fissa (D4, 20/12/2026), da aprire nella fase F4 del
  piano di adeguamento; sostituisce #18 (canale di M6, **chiusa**). Fino ad allora: #20 per M8.
- **Approvazioni:** solo l'utente, direttamente nella sessione che esegue; un GO riferito da un'altra
  sessione non vale. Misure fisiche e casi storici L6: l'utente e Fabrizio, solo tramite l'utente.

## 5. Work order

| WO | Issue | Oggetto | Stato |
|---|---|---|---|
| WO-M8.0 | da aprire (sub-issue di #20) | bring-up dello stack sul nodo Z620 del POD AI, rimisura budget, TC-E2E-1..7 | **gate del Supervisor superato** (23/12/2026): TC-E2E-1..7 7/7 al primo giro e alla riesecuzione dal vivo al gate, stessi valori (branch `claude/wo-m8-0-bringup-z620`, commit `1ba8962`); finding #40–#44, #49; resta la PR del branch (su richiesta dell'utente) |
| WO-M8.1 | da aprire (sub-issue di #20) | schema L6 formale + validatore + verify in CI | da avviare |
| WO-M8.2 | da aprire | bootstrap retroattivo dei casi storici nello schema | da avviare; dipende da WO-M8.1 e D12 |
| WO-M8.3 | da aprire | primo lotto stampato-misurato, tabella di concordanza virtuale↔fisico | da avviare; dipende da WO-M8.1 e WO-M8.0 |
| WO-ADG.6 | da aprire | etichette di fonte retroattive sui report storici (D5) | da avviare dopo il merge di F1 |

Prompt di avvio: `docs/workorders-onboarding.md`. Dipendenze e milestone: `docs/roadmap.md`.

## 6. Glossario dei gate

**G-CI** `regression.yml` verde sul branch (verify con mock dichiarati) · **G-BOOT** `pod-boot-smoke` verde
sull'immagine che si userà · **G-PAY** checklist pre-accensione `docs/runbook_runpod.md` §0.4 compilata
prima di ogni run a pagamento · **G-LIVE** esito osservato dal vivo nell'ambiente di destinazione, con
logbook per TC · **G-PHYS** pezzo stampato e misurato al calibro, registrato nello schema L6. Ogni report che
nomina un gate ne ripete la definizione (`docs/governance.md` §4).

## 7. Stato (breve; i dettagli stanno nei report)

- **M6** (22/08/2026): suite TC-E2E 9/9 dal vivo su pod RunPod, SIGSEGV risolto — fonte
  `docs/logbook_fase6.md`, `docs/report_run0.md`.
- **M7** (25/08/2026): TC-E2E-1..7 nella topologia Docker reale, 3/3 verifiche di isolamento attive, primo
  G-code — fonte `docs/report_m7_run0.md`, `docs/logbook_fase7.md`.
- **M7+** (25/08/2026): «Prompt to Part» (`services/dashboard/static/prompt-to-part.html`) — fonte
  `CHANGELOG.md` §M7+.
- **Post-beta.1** (PR #38, merge 31/08/2026): porte host parametrizzate, `restart: unless-stopped` uniforme —
  fonte `CHANGELOG.md` §Unreleased.
- **Decisioni aperte** D7–D12 (modello L2.5, barriera `apply_preset`, `CALIPER_CPU_LIMIT_S`, #35, #36, N casi
  storici di M8): `docs/governance.md` §7.2. Decisa D13 (20/12/2026): test sul POD AI in una finestra di `hpc`.
  Decisa D14 (27/12/2026): Fusion 360 come seconda fonte del collaudo virtuale, mai gate, con etichetta
  propria e separata da OCC e 📐 anche nei dati di sviluppo e addestramento; WO-FUS.1 (#54) in parallelo a M8, avviato il 27/12/2026
  (`docs/proposta_d14_fusion360.md` §5).

## 8. Mappa dei documenti — leggi PRIMA di toccare

Fino a M7 report e logbook stanno in `docs/`; **da M8** in `report/` e `logbook/` (D2, 20/12/2026).

| Se devi… | Leggi |
|---|---|
| Capire regole, ruoli, gate, decisioni | `docs/governance.md` (fa fede) + `metodo.md` (ciclo, fonti, checklist di sessione) |
| Avviare o scrivere un WO | `docs/workorders-onboarding.md` + `docs/roadmap.md` |
| Capire il metodo «chiudi la giuntura» e il piano M5–M8 | `docs/piano_recupero.md` |
| Capire le criticità note del codice (C1–C11) | `docs/review_tecnica.md` — la review che ha rifondato il progetto |
| Accendere un pod RunPod | `docs/runbook_runpod.md` (Fase 0 a costo zero, checklist 0.4, regola di costo) + `ops/runpod/README.md` (env, problemi noti) |
| Capire cosa fa il boot del pod | `ops/runpod/start.sh` (affinity da cgroup, bootstrap Flowise automatico, selftest) e `ops/runpod/flowise_bootstrap.py` (validato dal vivo, sequenza nel docstring) |
| Lavorare su executor/limiti/SIGSEGV | `docs/logbook_fase6.md` (diagnosi completa) + knob: `CALIPER_AS_LIMIT_MB`, `CALIPER_STACK_LIMIT_MB`, `CALIPER_CPU_LIMIT_S`, `GAUGE_CHECK_CPU_LIMIT_SECONDS`, `GAUGE_CHECK_TIMEOUT_SECONDS` (default = produzione, override = pod) |
| Sapere cos'è successo nei run RunPod | `docs/report_run0.md`, `docs/logbook_runpod_run0.md`, `docs/logbook_fase6.md` (run1, 9/9), `docs/checklist_post_riavvio_run1.md` |
| Capire perché esistono certe regole | `docs/retrospettiva_m6_bringup.md` (il fallimento di processo che le ha generate) + `docs/governance.md` §2 |
| Eseguire/riscrivere la suite E2E | `docs/handoff_m6.md` (tabella TC-E2E-1..9, la fonte) + `docs/handoff_m6_run1.md` (delta e regole run) |
| Toccare i chatflow Flowise | `services/flowise/chatflows/` (versionati, unica fonte) + `services/flowise/import_chatflows.py`; MAI costruire a mano in UI ciò che è versionato |
| Valutare/cambiare il modello L2.5 | `bench/bench_l25_models.py` (matrice riusabile; metrica decisiva inventati%=0) + risultati in `docs/logbook_fase6.md` §bench |
| Capire una milestone passata (M1–M5) | `docs/handoff_m<N>.md` + `docs/logbook_fase<N>.md` |
| Scrivere un report o un logbook nuovo | `report/README.md`, `logbook/README.md` |
| Vedere lo storico decisioni run-time | issue #18 (M6, chiusa), #15 (review); da F4 la issue di supervisione fissa |

I comandi/verify si scrivono come `verify_*.py` con mock dichiarati e vanno in `regression.yml`: un
comportamento non coperto da un verify è un comportamento non garantito.

## 9. Trappole note (pagate care — non ripagarle)

- RunPod: `nproc` MENTE (visibili ≫ quota cgroup, rapporto ~9x strutturale); env del template solo
  nome=valore; overlay effimero; pod volume ≠ network volume; porta SSH cambia a ogni riavvio; l'app mobile
  GitHub non può lanciare workflow_dispatch.
- Flowise 3.x: account/JWT (le env FLOWISE_USERNAME/PASSWORD 1.x sono inerti); SSRF blocca localhost/IP
  privati (`HTTP_SECURITY_CHECK`); password policy a 4 classi; con Structured Output Parser la prediction
  risponde in `data["json"]`, non `"text"`.
- GitHub Actions: il trigger `workflow_run` può non agganciarsi mai — boot-smoke usa un trigger `push`
  diretto per questo.
- Un modello piccolo obbedisce all'istruzione più vicina: le descrizioni dei campi negli schema devono
  offrire esplicitamente l'opzione «vuoto» (lezione E2E-1).
- Docker `restart: always` vs `unless-stopped`: `always` ignora uno stop manuale precedente e riparte
  comunque al riavvio del demone Docker (es. dopo un reboot host); `unless-stopped` rispetta lo stop
  manuale e resta giù. Se lo stack ha entrambe le policy mescolate senza motivo, un riavvio host produce uno
  stato «metà su» non voluto invece di tutto su o tutto giù (scoperto sulla Z8, PR #38).
- La Z8 è una macchina condivisa, non dedicata a CALIPER: verificare sempre le porte host già occupate da
  altri stack Docker (`docker ps`) prima di assumere che le porte di default del compose siano libere — non
  parametrizzarle a priori (`QDRANT_PORT`/`OLLAMA_PORT`/ecc.) costa un giro di scoperta a ogni nuova
  macchina.
- Il fatto riferito va verificato: «servizio fermato» si controlla, un servizio con riavvio automatico può
  essere ripartito da solo (lezione catapult-v2, 20/12/2026).
- Docker 29 con image store di containerd (`docker info` → `driver-type: io.containerd.snapshotter.v1`):
  blob e snapshot delle immagini stanno nella root di containerd (default `/var/lib/containerd`, sul
  filesystem di root), **non** nella `data-root` di `daemon.json`. «Docker punta al disco grande» non vuol
  dire «le immagini vanno sul disco grande»: lo stack completo pesa ~25–30 GB di immagini e il pull ha
  saturato la root del nodo Z620 (finding #40, 20/12/2026). Prima di ogni `pull` su un nodo nuovo:
  `docker info` (driver-type) + `df -h` del filesystem che ospita davvero il content store.
