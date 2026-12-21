# Report WO-M8.0 — bring-up dello stack sul nodo Z620 del POD AI

> **Fa fede** sui fatti di WO-M8.0. Stato: **in corso**. Fatti: stack, smoke, isolamento, budget e prove senza GPT (c, d), TC-E2E-1, 4 e 7.
> Mancano TC-E2E-1..7 (G-PAY, OK dell'utente) e la mappatura finale delle porte. Aggiornato al 21/12/2026.
> Dettaglio cronologico: [`../logbook/2026-12-20-wo-m8-0-bringup-z620.md`](../logbook/2026-12-20-wo-m8-0-bringup-z620.md),
> [`../logbook/2026-12-21-wo-m8-0-bringup-z620.md`](../logbook/2026-12-21-wo-m8-0-bringup-z620.md).
> Privacy (repo pubblico): niente IP, hostname, percorsi o porte del nodo; «porte assegnate da hpc».

## Oggetto e fuori ambito

- **Oggetto:** portare lo stack Docker Compose di CALIPER sul nodo Z620 del POD AI (decisione D13), verificarlo
  dal vivo e rimisurare i numeri che dipendono dall'ambiente (direttiva 2).
- **Fuori ambito:** logica applicativa; container, reti o porte non assegnate da `hpc`; la Z8.

## Gate

- **G-LIVE**: esito osservato dal vivo nell'ambiente di destinazione, con logbook per TC.
- **G-PAY**: checklist pre-accensione compilata prima di ogni run a pagamento (qui: le chiamate GPT della
  suite TC-E2E), con OK dell'utente dato in questa sessione. **Non ancora dato.**
- **GO di `hpc`**: ricevuto direttamente dall'esecutrice (20/12 deploy; 21/12 ripresa, nome di progetto
  `caliper_m8`, finestra dello sweep).

## Ambiente 🟢

Fingerprint completo: [`../runs/20261221-001605-m8-sweep/env_fingerprint.txt`](../runs/20261221-001605-m8-sweep/env_fingerprint.txt).

| Voce | Valore |
|---|---|
| CPU | 1× Intel Xeon E5-2630 (6 core / 12 thread, 2,3–2,8 GHz, governor `schedutil`), 1 nodo NUMA |
| Container `verifier-executor` | `nproc` 12, `cpu.max` illimitato, affinità 0–11: la quota non mente, a differenza di RunPod |
| RAM | 62 GB |
| GPU | RTX 5060 Ti 16 GB, **condivisa** con altri progetti (Ollama < 6 GB per accordo con `hpc`) |
| Software | kernel 6.8, Docker 29.10 (image store containerd), Compose v5.8, Ollama 0.40.25 |
| Immagini | `ghcr.io/…/caliper-*:git-f53d3e7` (publish e boot-smoke verdi 🔵), `caliper-flowise:3.1.4-patched` costruita sul nodo |
| Progetto Compose | `caliper_m8` (volumi vergini; vedi #41), container `caliper-*` |

## Modifiche al codice

- `docker-compose.yml` e `.env.example`: `STREAM_AGENT_PORT`, `VERIFIER_PORT`, `DASHBOARD_BIND`
  (indipendente da `PUBLIC_ACCESS`, CLAUDE.md §1), `CALIPER_CPU_LIMIT_S`, `GAUGE_CHECK_CPU_LIMIT_SECONDS`
  configurabili via env, **default invariati**. Rosso→verde con `docker compose config` 🟢 (commit `639f2fd`).
- Nessuna modifica alla logica applicativa. I budget del Z620 stanno solo nel `.env` del nodo.

## Esiti

| Verifica | Esito | Fonte |
|---|---|---|
| Bind: tutte le porte host su 127.0.0.1 (condizione del GO di `hpc`) | 8/8 su 127.0.0.1, nessun nuovo listener 0.0.0.0/[::] (`ss -ltnp`); riverificato da `hpc` | 🟢 |
| Spazio disco | immagini ~32 GB scompattate, ~45 GB sul disco dati con lo store; `/` piatta | 🟢 |
| Smoke di ogni servizio | verifier, stream-agent, qdrant, ollama, flowise, open-webui, dashboard, slicer-watcher: tutti OK | 🟢 |
| `PROMPT_TO_PART_MODE=RO` | `POST /api/generate` e `/api/normalize` → 403 lato server | 🟢 |
| Ollama su GPU | `granite4:1b` + `granite-embedding:30m` al 100% GPU, **3851 MiB** | 🟢 |
| Isolamento 1 — rete da `verifier-executor` | `network_mode none`, solo `lo`, `Network is unreachable`, nessun DNS | 🟢 |
| Isolamento 2 — POST al socket-proxy | `POST /containers/create {}` → 403; GET → 200 | 🟢 |
| Isolamento 3 — traversal su `/gauge-check` | rifiutato: `path fuori dalla radice consentita (/models)` | 🟢 |
| Bootstrap Flowise da zero | register 201 → API key → 3 chatflow importati → secondo giro idempotente; credential OpenAI saltata (chiave assente) | 🟢 |
| Budget CPU rimisurati | vedi sotto | 🟢 |
| Limiti e timeout effettivi (prova d) | executor: `RLIMIT_AS` 16384 MB, stack 2 MB, CPU 10/345 s; watcher 210 s (default), HTTP del verifier 200 s, orchestratore 220 s (codice): catena invertita come in #43; `README.md` dichiara 2 GB di `RLIMIT_AS`, l'effettivo è 16 GB | 🟢 |
| Normalizzazione L2.5 di «foro Ø8 con gioco» (prova c) | 3/3 `feature: "hole"`, `tolerance` 0, `tolerance_type` vuoto: `clearance_fit` irraggiungibile, conferma di #44 (chiamata Flowise diretta dal container dashboard, RO non toccato) | 🟢 |
| E2E-1 — L2.5 dal vivo | PASS 3/3: `{thread, M6, pitch 1, tolerance 0.3}`, `tolerance_type`/`measured_as` vuoti (identico a M7) | 🟢 |
| E2E-4 — foro liscio Ø7, bypass L2 | PASS: `/verify` PASS, GO e NO-GO 0,0 mm³; NO-GO senza interferenza → FAIL finale per C2 (regola letta nel codice ⚪) | 🟢 |
| E2E-7 — TIMEOUT strutturato | PASS: `TIMEOUT` via HTTP a 5,1 s con `preflight_diagnostics` e `last_checkpoint` (step 0/21); override rimosso e verificato | 🟢 |
| E2E-2, E2E-3 (GPT) ed E2E-5, E2E-6 (dipendono dai loro record) | **non eseguiti**: OK dell'utente dato, manca la `OPENAI_API_KEY` sul nodo | — |

### Budget CPU (passo f, E2E-8 sul Z620) 🟢

Metodo: processo che fa il lavoro invocato direttamente dentro `verifier-executor` (`gauge_check.py`,
`run_and_measure.py`), CPU dei figli misurata con `getrusage(RUSAGE_CHILDREN)` (non il client HTTP, lezione
di E2E-8). Limiti alzati temporaneamente (1000/2000 s) per non troncare la misura. Pezzo: lo STEP PASS di
E2E-2 di M6. Sweep TC2 a 21 step su 8 mm. Codice del job base: `compile_thread_params_to_code` M6/passo 1,0
(deterministico, nessuna chiamata a GPT). Finestra dedicata concessa da `hpc`, nodo senza altri carichi CPU.
Dati grezzi: [`../runs/20261221-001605-m8-sweep/measurements.jsonl`](../runs/20261221-001605-m8-sweep/measurements.jsonl).

| Caso | rep 1 | rep 2 | rep 3 | worst-case CPU | wall | esito |
|---|---|---|---|---|---|---|
| Job base `/verify` (pitch 1,0) | 5,901 s | 5,649 s | 5,686 s | **5,901 s** | ~3,9–4,1 s | export OK ×3 |
| Gauge-check GO (sweep) | 228,128 s | 228,262 s | 227,760 s | **228,262 s** | ~44,6–45,0 s | PASS, **0,305925 mm³** ×3 |
| Gauge-check NO-GO (sweep) | 17,069 s | 17,057 s | 17,051 s | 17,069 s | ~5,3 s | interferenza **20,158069 mm³** ×3 |

| Variabile | M6 (pod RunPod) | M7 (Z8, 32 core) | **M8 (Z620, 12 thread)** |
|---|---|---|---|
| `CALIPER_CPU_LIMIT_S` | 10 | 25 (worst 13,71 s) | **10** (worst 5,90 s × 1,5 = 8,85 → 10) |
| `GAUGE_CHECK_CPU_LIMIT_SECONDS` | 140 | 405 (worst 267,9 s) | **345** (worst 228,26 s × 1,5 = 342,4 → 345) |
| `CALIPER_AS_LIMIT_MB` / `CALIPER_STACK_LIMIT_MB` | 16384 / 2 | 16384 / 2 | 16384 / 2 (invariati, picco RSS ~0,56 GB) |

Verifica dopo l'applicazione 🟢: con 10/345 attivi, GO via HTTP `/gauge-check` → PASS 0,305925 mm³ (44,7 s);
`/verify` del job base → PASS.

**Lettura** ⚪: geometria **identica** a M6 e M7 (GO 0,305925 / NO-GO 20,158069 mm³), quindi il collaudo è
indipendente dall'ambiente come deve essere. La CPU aggregata **scende** rispetto alla Z8 (228 contro 268 s
nello sweep GO, 5,9 contro 13,7 s nel job base) con wall più alto (45 contro 37 s): meno thread su cui OCC
si allarga, quindi meno overhead di parallelismo. Conferma della direttiva 2: i 405 s della Z8 qui sarebbero
stati un budget largo ma non misurato.

## Riserve

- `CALIPER_CPU_LIMIT_S=10` è tarato sul caso base. Il caso pesante di E2E-3 (`pitch 0,05`) quasi certamente
  fallirà per budget (SIGKILL) e non per invalidità geometrica: stessa riserva di M6 e M7, decisione già
  lasciata aperta al Supervisor.
- Primo caricamento a freddo di `granite4:1b`: **144 s**. Può far scadere il timeout del primo E2E-1 via
  Flowise: va misurato con un warm-up dichiarato prima della suite.
- La GPU è condivisa: in caso di contesa `hpc` può chiedere di rilasciare la VRAM (keep_alive di Ollama
  5 min).

## Debito tecnico e rischi noti

- TC-E2E-2, 3, 5, 6 non eseguiti: OK dell'utente dato (21/12), manca la `OPENAI_API_KEY` nel `.env` del nodo,
  inserita dall'utente.
- Immagini di terzi non pinnate (`ollama:latest`, `open-webui:main`, `qdrant:latest`,
  `docker-socket-proxy:latest`, `prusacli:latest`).
- Il default della dashboard passa da bind implicito a `0.0.0.0` esplicito: probabile perdita del bind IPv6
  (⚪, da verificare dal vivo in un ambiente con default).
- #40 (store containerd su `/`): risolto sul nodo da `hpc`; resta la voce di checklist.
- #41 (volumi M7 preesistenti riusati, `.env` di M7 con chiavi a permessi larghi): decisione dell'utente con
  `hpc` su permessi e rotazione.
- #43 confermato dal vivo (watcher 210 s > HTTP 200 s): non scatta oggi (GO ~45 s di wall), fix da decidere.
- #44 confermato dal vivo: da prompt non si arriva a `clearance_fit`.
- `README.md` §8 dichiara `RLIMIT_AS` a 2 GB per job; il compose lo porta a 16 GB: documentazione da
  allineare (fuori ambito del WO).
- `name: caliper` fisso nel compose: ogni deploy successivo sulla stessa macchina collide con lo stato
  precedente, salvo override del nome di progetto.
