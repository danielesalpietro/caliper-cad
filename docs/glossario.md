# Glossario — CALIPER

Termini di progetto e di processo. Per l'architettura completa: [`architettura-prototipo-mesh-llm.md`](architettura-prototipo-mesh-llm.md);
per i gate: [`governance.md`](governance.md) §4; per le fonti: [`../metodo.md`](../metodo.md) §2.

## Livelli dell'architettura

| Termine | Significato |
|---|---|
| **L2.5** | Normalizzazione: prompt in linguaggio naturale → spec strutturata (JSON), via chatflow Flowise su Ollama locale. Regola «non indovinare»: un campo non detto dall'utente resta vuoto |
| **L2** | Generazione del codice CadQuery dalla spec, via ChatOpenAI (GPT) in Flowise; strategie `free_code`, `sketch_first`, `param_first` (default per le feature con preset, proposta P3) |
| **L3** | Verifica deterministica: esecuzione isolata (`verifier-executor`, `network_mode: none`) + misura separata dal codice non fidato (P5) + collaudo GO/NO-GO con booleane OCC |
| **L4** | Slicing: STEP/STL → G-code (PrusaSlicer, `billa05/prusacli`, servizio `slicer-watcher`) |
| **L6** | Memoria **fisica**: casi stampati e misurati (ground truth), file JSON in `L6_DATASET_DIR`; schema formale in M8 |
| **L7** | Retrieval su Qdrant con due collezioni separate, `source: physical` e `source: virtual` |
| **Log virtuale** | `retry_log.jsonl`: i tentativi del loop, con `feature`, `spec_key`, esito e `checker_version` |

## Collaudo

| Termine | Significato |
|---|---|
| **Calibro GO / NO-GO** | Calibri virtuali STEP (`config/gauges/`): il GO deve entrare (residuo d'interferenza ≤ soglia), il NO-GO non deve entrare (interferenza > soglia). La coppia copre entrambi i lati della banda di tolleranza (C2) |
| **Contratto dimensionale** | Per-feature (proposta P2a): per `thread` il collaudo GO/NO-GO è la misura del foro; il bounding box resta solo sanity check |
| **Sweep** | Rotazione/traslazione del calibro a passi (21 step) per la filettatura; risoluzione minima misurata in E2E-9 |
| **Preset** | `services/orchestrator/presets.json`: parametri di una feature (`thread` definito; altri `defined: false`, #36) |
| **`spec_key` / `geometry_key`** | Chiavi della memoria virtuale (`retry_policy.py`, `virtual_memory.py`): identificano il caso per il gate anti-bias (C5) |
| **Gate anti-bias** | Regola di M4: una strategia con FAIL ripetuti per la stessa chiave è esclusa prima di chiamare L2, con corroborazione fisica da L6 |
| **`checker_version`** | Versione del verificatore scritta in ogni record: rende revocabile un'esclusione decisa da un checker difettoso |

## Prove e run

| Termine | Significato |
|---|---|
| **TC-M5-n** | Test case di M5, sandbox, con rosso pre-fix documentato (`piano_recupero.md` §3/M5) |
| **TC-E2E-n** | Test case end-to-end vivi di M6/M7 (`handoff_m6.md`, `piano_recupero.md` §3/M6) |
| **Harvest** | `ops/runpod/harvest.sh`: raccolta e verifica degli artefatti prima di spegnere un pod; esce non-zero se manca qualcosa |
| **Fingerprint** | `env_fingerprint.json`: core, RAM, GPU, versioni, commit; obbligatorio per i numeri ambiente-dipendenti |
| **run0 / run1** | I due run di M6 su RunPod (`logbook_runpod_run0.md`, `logbook_fase6.md`) |
| **Giuntura** | Punto di contatto tra componenti mai esercitato insieme; ogni giuntura esercitata la prima volta ha rivelato un bug (C9) |

## Processo

| Termine | Significato |
|---|---|
| **Milestone (M<n>)** | Unità di programma con issue madre e criterio di accettazione |
| **Work order (WO-M<n>.<k>)** | Unità di lavoro dentro una milestone: issue, branch, prompt, report, logbook, PR (`governance.md` §3) |
| **Gate** | G-CI, G-BOOT, G-PAY, G-LIVE, G-PHYS (`governance.md` §4) |
| **C1–C11** | Criticità della review tecnica (`review_tecnica.md`, issue #15) |
| **P1–P7** | Proposte alternative della review tecnica |
| **Rischio #n** | Registro dei rischi dell'architettura (`architettura-prototipo-mesh-llm.md` §Rischi e revisioni) |
| **D<n>** | Decisione dell'utente, decisa o aperta (`governance.md` §7) |
| **POD AI** | Insieme di due nodi GPU dell'homelab gestito da `hpc`: Z8 G4 (RTX PRO 4000) e Z620 (RTX 5060 Ti 16 GB). CALIPER ci si testa in finestre concesse da `hpc` (D13) |
| **Z8** | HP Z8 G4, nodo del POD AI, condiviso con altri progetti: ci ha girato la topologia Docker di M7/M7+ (allora con RTX 3090) |
| **`hpc`** | Sessione owner del POD AI: concede le finestre, fa o autorizza il deploy dei container, arbitra la contesa delle GPU |
