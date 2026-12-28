# Governance — CALIPER (caliper-cad)

> **Governance del progetto, rev 1 (20/12/2026).** Redatta dal Supervisor Caliper-CAD sul modello di
> `catapult-v2-reverse-engineering-lab` (a sua volta derivato da `dsr2030-reverse-engineering-lab`),
> adattato a un progetto software con CI, release pubbliche e run a pagamento. Decisioni di adozione
> D1–D6 prese dall'utente il 20/12/2026 (`docs/piano_adeguamento_metodo.md` §4). **Questo documento fa
> fede** su principi, ruoli, canali, gate e decisioni; `CLAUDE.md` lo riassume, `metodo.md` lo rende
> operativo. Le decisioni aperte sono in fondo (§7).

---

## 1. Scopo e perimetro

- **Oggetto:** CALIPER, layer di verifica deterministica per CAD generato da LLM: prompt → normalizzazione
  (L2.5) → generazione CadQuery (L2) → esecuzione isolata → collaudo con calibri virtuali GO/NO-GO (L3) →
  retry loop → memoria virtuale/fisica (L6/L7) → slicing (L4). Architettura: `README.md` e
  [`architettura-prototipo-mesh-llm.md`](architettura-prototipo-mesh-llm.md).
- **Domanda fondante:** il collaudo virtuale concorda con la misura fisica? (domanda aperta #2 della review
  tecnica, scope di M8.)
- **Natura del repo:** **pubblico** su GitHub, con release (`v0.1.0-beta.1`, 26/08/2026). Ciò che entra nel
  repo è pubblicato: segreti, host privati e dati personali mai (§2, principio 5).
- **Fuori perimetro di questo documento:** le scelte di architettura del codice, che restano in
  `docs/architettura-prototipo-mesh-llm.md` e nelle issue di proposta.

## 2. Principi

I principi sono le direttive non negoziabili di `CLAUDE.md` §2; qui con la loro origine, perché una regola
senza la sua cicatrice viene smussata.

| # | Principio | Origine |
|---|---|---|
| 1 | **Niente «pronto» senza un'esecuzione osservata**; un fix si dimostra rosso→verde, col rosso osservato prima | review tecnica C9 (`review_tecnica.md`), piano di recupero §1 regola 1 |
| 2 | **I numeri dipendenti dall'ambiente si rimisurano nell'ambiente** (budget CPU, timeout, tolleranze) | C8; E2E-8 in `logbook_fase6.md`; ricalibrazione M7 su host a 32 core |
| 3 | **Push incrementale sul branch di sessione**; mai lavoro solo su una macchina remota; mai commit diretti su `develop`; PR su richiesta dell'utente, merge solo dall'utente | run0 e run1 salvati dal push; `piano_recupero.md` §6 |
| 4 | **Fallimento reale → fix minimale, documentato, dichiarato**; cambi a codice condiviso o architettura: proposta su issue, non decisione unilaterale | M5–M7 |
| 5 | **Segreti solo via env/Secrets**; mai in chat, argv o commit; se uno finisce in chat → revoca immediata | incidente run0 (`retrospettiva_m6_bringup.md` punto 7) |
| 6 | **Checklist pre-accensione prima di ogni run a pagamento** (`runbook_runpod.md` §0.4); «build verde» ≠ «boot verde» | retrospettiva M6 punti 1–4 |
| 7 | **Regola di costo**: blocco di configurazione su macchina a pagamento → harvest + stop, non debug live; harvest verde prima di spegnere | retrospettiva M6 punto 8 |
| 8 | **Mai kill del supervisord principale** (PID 1); riavvii mirati con `supervisorctl` | incidente run0 |
| 9 | **Handoff autosufficienti, dichiarati in anticipo**; nessuno step scoperto a macchina accesa; un logbook per TC | retrospettiva M6 punti 6 e 9; issue #9 |
| 10 | **Onestà prima dell'ottimismo**: un rosso documentato vale più di un verde non provato | retrospettiva M6 |
| 11 | **Ogni affermazione di esito porta la sua fonte** (§2.1); un 🔵 è una precondizione, mai una prova | D5, 20/12/2026; lezione di M6: le giunture mai esercitate erano tutte 🔵 |
| 12 | **Una fonte per fatto**: ogni fatto ha un documento che fa fede (di solito il report del WO); gli altri lo citano, non lo ricopiano | modello catapult-v2, 20/12/2026 |
| 13 | **Un finding significativo = una issue**, aperta al momento della scoperta (label `finding`) | modello catapult-v2, 20/12/2026 |

### 2.1 Etichette di fonte (D5)

🟢 osservato dal vivo (run reale, output davanti) · 🔵 verify con mock dichiarati, simulazione, CI ·
📐 misura fisica (calibro, stampa) · 📄 norma o documentazione (ISO 68-1, docs di CadQuery/Flowise) ·
⚪ dedotto · 🌐 web e paper. Regole d'uso in `metodo.md` §2. Obbligatorie nei documenti nuovi dal
20/12/2026; i report storici principali si ripassano (fase F6 del piano di adeguamento).

## 3. Programma: milestone e work order (D1)

- **Milestone** `M<n>`: unità di programma, con issue madre di contenuto (es. #20 per M8), criterio di
  accettazione e voce in `docs/roadmap.md`. Restano la cronologia ufficiale (`docs/logbook.md`,
  `CHANGELOG.md`).
- **Work order** `WO-M<n>.<k>`: unità di lavoro dentro una milestone. Ogni WO ha:
  - una **sub-issue** della madre (label `wo`);
  - un **prompt di avvio** in [`workorders-onboarding.md`](workorders-onboarding.md) (oggetto, fuori ambito,
    prerequisiti e gate, passi con rollback, consegne, criteri di chiusura);
  - un **branch** `claude/wo-m<n>-<k>-<tema>` (sotto `claude/**` perché `regression.yml` giri sui push);
  - un **report** in `report/` (fa fede sui fatti del WO) e un **logbook** per sessione e per giorno in
    `logbook/`;
  - una **PR** verso `develop`, aperta su richiesta dell'utente e mergiata solo dall'utente.
- I WO senza milestone (lavori trasversali, es. l'adeguamento di metodo) usano `WO-<sigla>.<k>`
  (es. `WO-ADG.6`).
- Un WO riattivato dopo settimane ha il **prompt rigenerato dai documenti correnti** (lezione DSR/catapult).
- Il prompt di un WO va anche come **commento autosufficiente sulla sua issue**, non solo come file su un
  branch (issue #9).

## 4. Gate

Validi per tutti i WO. Ogni report che nomina un gate **ne ripete la definizione**.

| Gate | Definizione | Chi lo dichiara chiuso |
|---|---|---|
| **G-CI** | `regression.yml` verde sul branch (verify con mock dichiarati) | CI; la sessione riporta il link alla run |
| **G-BOOT** | `pod-boot-smoke` verde sull'immagine che si userà (stesso `:git-<sha>` del publish) | CI |
| **G-PAY** | checklist pre-accensione `runbook_runpod.md` §0.4 compilata, prima di **ogni** run a pagamento (pod GPU, chiamate GPT in volume) | sessione esecutrice, con OK dell'utente |
| **G-LIVE** | esito osservato dal vivo nell'ambiente di destinazione, con logbook per TC | sessione esecutrice; il Supervisor riesegue o verifica gli artefatti |
| **G-PHYS** | pezzo stampato e misurato al calibro, registrato nello schema L6 | utente (misura fisica), registrazione guidata da una sessione |

## 5. Struttura

### 5.1 Ruoli

- **Supervisor** (sessione «Supervisor Caliper-CAD»): owner dei documenti vivi (`CLAUDE.md`, questo file,
  `metodo.md`, `docs/roadmap.md`, `docs/workorders-onboarding.md`, `docs/glossario.md`, tabella dei WO).
  Scrive i prompt dei WO, traccia gate e dipendenze, **verifica al gate rieseguendo, non rileggendo**
  (`piano_recupero.md` §1 regola 5). **Non esegue i WO**: se lo fa perde la visione d'insieme.
- **Sessioni esecutrici:** una per WO, aperta dall'utente col prompt del Supervisor, nel proprio branch e
  worktree. Leggono prima `CLAUDE.md`, poi la issue del WO. Propongono, non decidono, sui cambi a codice
  condiviso. Su pod RunPod la sessione esecutrice gira **dentro il pod**.
- **Revisore di coerenza:** sessione separata, sola lettura, dopo ogni milestone o ondata di WO; esito in
  `docs/revisioni/revisione-<AAAA-MM-GG>.md`.
- **Owner esterni delle risorse:** danno il GO sulle loro risorse **direttamente all'esecutore**:
  - **POD AI** (decisione dell'utente del 20/12/2026, D13): due nodi, **Z8 G4** (RTX PRO 4000) e **Z620**
    (RTX 5060 Ti 16 GB). CALIPER si testa su **uno dei due nodi**, in una **finestra concessa da `hpc`**.
    `hpc` è owner del POD AI ed è responsabile del **deploy di nuovi container** e della **contesa delle
    GPU** tra progetti e repo; fornisce la configurazione attuale dei nodi. Ogni deploy, avvio o arresto di
    container CALIPER sul POD AI richiede il GO di `hpc` dato direttamente all'esecutore (o il deploy lo fa
    `hpc`), più l'OK dell'utente per ciò che costa. Prima di occupare porte o risorse si verifica `docker ps`.
    Risposta di `hpc` del 20/12/2026: nodo proposto per CALIPER il **Z620** (GPU più libera, nessun
    servizio critico; sequenziato da `hpc` con altri lavori in arrivo sullo stesso nodo); la Z8 è il nodo
    più carico. Precedenza GPU (regola impostata dall'utente): sulla Z8 la simulazione quantistica
    dell'utente e catapult-v2; in contesa catapult-v2 ha la precedenza. Deploy: dopo l'autorizzazione
    dell'utente nella sessione di `hpc`, `hpc` dà il GO diretto all'esecutore e assegna nodo, finestra e
    **porte host libere dall'inventario** (mai i default); `restart: unless-stopped` e dati in `./data`
    accettati. Versioni esatte (driver, CUDA, Container Toolkit), RAM e porte occupate arrivano
    dall'inventario live di `hpc`. Gli indirizzi e i dettagli dei nodi **non** entrano in questo repo
    (pubblico): restano nelle sessioni e nei documenti privati dell'homelab.
  - **RunPod**: l'utente (spesa e accensione dei pod).
  - **Misure fisiche e casi storici L6**: l'utente e Fabrizio (citato in #20), raggiungibile solo tramite
    l'utente.
- **Utente:** unico che approva; decide merge, spese, impostazioni del repo e decisioni aperte (§7).

### 5.2 Comunicazione (D4)

- **La issue fa fede; il messaggio tra sessioni è effimero.** Ogni blocco, decisione o fine lavoro produce un
  commento sulla issue del WO; i messaggi tra sessioni si riportano lì.
- **Issue di supervisione fissa** (D4, 20/12/2026): canale permanente del Supervisor per decisioni
  dell'utente con data, blocchi, GO/NO-GO ed esiti dei WO; non si chiude a fine milestone. Sostituisce #18
  (canale di M6, chiusa). Da aprire nella fase F4; **fino ad allora** si usano #20 per M8 e la PR della
  fase in corso.
- **Sessione bloccata:** **un** messaggio al Supervisor + un commento sulla issue, poi si ferma.
- **Approvazioni:** solo l'utente approva, e direttamente nella sessione che esegue; un GO riferito da
  un'altra sessione non vale. Gli owner esterni danno il GO direttamente all'esecutore.
- **Coda di PR e issue di finding (D6):** blocco **«Debito tecnico e rischi noti»**: cosa resta aperto,
  cosa non è verificato (con l'etichetta di fonte), i rischi già tracciati che la PR tocca (es. #35, #36).

### 5.3 Lingua

- `README.md` e note di rilascio in **inglese** (repo pubblico); documentazione interna, logbook, prompt dei
  WO, issue di processo in **italiano**.
- Date **assolute**: GG/MM/AAAA nei documenti di governance, AAAA-MM-GG nei nomi di file e nei documenti
  storici che già lo usano; mai «ieri» o «la settimana scorsa».

### 5.4 Layout del repo (D2: i file storici non si spostano)

```
CLAUDE.md              faro di ogni sessione (breve; cita, non ricopia)
README.md  CHANGELOG.md  LICENSE  index.html
metodo.md              playbook: ciclo «chiudi la giuntura», fonti, checklist di sessione
docs/                  documenti vivi: governance, roadmap, workorders-onboarding, glossario,
                       architettura, piano_recupero, review_tecnica, runbook_runpod, revisioni/
                       + documenti STORICI fino a M7: handoff_m*, logbook_fase*, report_*, ecc.
report/                da M8: un report per WO, report/m<n>-<area>.md
logbook/               da M8: AAAA-MM-GG-wo-m<n>-<k>-<tema>.md (uno per sessione e giorno)
runs/                  harvest dei run (persistenza voluta, principio 7)
services/ ops/ config/ bench/   codice e configurazione (percorsi usati da Docker, CI e codice)
.github/workflows/     regression.yml, publish-images.yml, pod-boot-smoke.yml
```

La sede doppia è voluta (D2, 20/12/2026): **fino a M7** report e logbook stanno in `docs/`; **da M8** in
`report/` e `logbook/`. `docs/logbook.md` resta l'indice cronologico per milestone.

### 5.5 Git, PR e release

- `develop` riceve solo PR; branch `claude/<tema>` o `claude/wo-m<n>-<k>-<tema>`.
- **Mai squash** (D3): merge commit o rebase, la storia dei passi conta. Impostazioni del repo
  (`allow_squash_merge=false`, protezione di `develop` con PR obbligatoria e check `regression.yml`)
  **le cambia l'utente su GitHub**.
- Non mischiare apertura e merge della PR in un solo comando: il merge è una decisione dell'utente.
- Release: tag su `develop`, note derivate da `CHANGELOG.md` con i rischi noti in evidenza.
- Quando lo stato di una milestone cambia, nella stessa PR si aggiornano `docs/logbook.md`, lo status di
  `README.md` e la tabella di `index.html` (regola di `docs/logbook.md` §Processo).
- Label: `wo`, `milestone`, `gate`, `finding`, `decisione-utente`, `documentazione`, `owner:<sessione>`
  (fase F2 del piano di adeguamento).

## 6. Lezioni applicate

- Ogni giuntura esercitata per la prima volta ha rivelato un bug (C9): il lavoro si ordina chiudendo giunture
  dal costo di scoperta più basso al più alto.
- «Build verde» ≠ «boot verde»: un'immagine mai avviata non è pronta (retrospettiva M6).
- Il supervisore che salta la preparazione commette lo stesso errore che la review aveva trovato nel codice
  (retrospettiva M6, causa radice).
- Un handoff solo su un branch non mergiato non arriva alla sessione successiva (issue #9).
- Il fatto riferito va verificato: «servizio fermato» si controlla (lezione catapult-v2, 20/12/2026).
- Le procedure si correggono subito dopo un incidente, nello stesso giorno, con data e issue.
- Ogni sessione chiude il turno dicendo cosa resta aperto e cosa non è verificato.
- Windows: `.gitattributes` con `eol=lf` per gli script; CRLF fa fallire le sostituzioni in silenzio (fase F2).

## 7. Decisioni dell'utente

### 7.1 Decise

| # | Decisione | Data | Riferimento |
|---|---|---|---|
| D1 | Work order dentro le milestone | 20/12/2026 | `piano_adeguamento_metodo.md` §4 |
| D2 | Layout: solo i documenti nuovi in `report/` e `logbook/`, storici invariati | 20/12/2026 | idem |
| D3 | Niente squash + protezione di `develop` (impostazioni a cura dell'utente) | 20/12/2026 | idem |
| D4 | Issue di supervisione fissa al posto di #18 | 20/12/2026 | idem |
| D5 | Etichette di fonte, anche retroattive | 20/12/2026 | idem |
| D6 | Coda «Debito tecnico e rischi noti» in PR e issue di finding | 20/12/2026 | idem |
| D13 | Lo stack CALIPER si testa su uno dei due nodi del POD AI (Z8 G4 con RTX PRO 4000, Z620 con RTX 5060 Ti 16 GB), in una finestra chiesta a `hpc`, che è responsabile del deploy di nuovi container e della contesa delle GPU e fornisce la configurazione dei nodi | 20/12/2026 | §5.1; nodo proposto da `hpc`: Z620, in attesa del GO dell'utente a `hpc` |
| D14 | Fusion 360 come seconda fonte del collaudo virtuale, mai gate, soprattutto in sviluppo e addestramento per migliorare i risultati futuri (D14a); consenso a caricare sul cloud Autodesk gli STEP di CALIPER e, per WO-QRNG.1, quelli di Forge-QRNG (D14b); WO-FUS.1 in parallelo a M8, per scelta del Supervisor su delega dell'utente (D14c) | 27/12/2026 | `docs/proposta_d14_fusion360.md` §5 |

Le scelte esplicite precedenti restano valide e tracciate nella loro sede: nessun controllo di accesso su
`/api/generate` per accelerare (#35, 25/08/2026); dashboard mai gated da `PUBLIC_ACCESS` (`CLAUDE.md` §1).

### 7.2 Aperte

| # | Decisione | Proposta / stato | Riferimento |
|---|---|---|---|
| D7 | Modello L2.5 | re-bench con `bench/bench_l25_models.py` sullo schema post-fix, poi decide l'utente; metrica decisiva inventati% = 0 | `logbook_fase6.md` §bench |
| D8 | Barriera in `apply_preset` (campo dell'utente vs campo inventato) | da proporre su issue | `logbook_fase6.md` (`apply_preset()`) |
| D9 | Ricalibrazione di `CALIPER_CPU_LIMIT_S` sul caso pesante (E2E-3) | oggi 25 s, tarato sul caso base | `logbook_fase7.md`, `report_m7_run0.md` |
| D10 | Controllo di accesso per `/api/generate` | rinviato per scelta esplicita | #35 |
| D11 | Generalizzazione del dominio geometrico (un solo `operation.type`, preset `defined: false`) | review a 360° da fare con l'utente | #36 |
| D12 | N casi storici da registrare nello schema L6 per chiudere M8 | da decidere con l'utente | #20 |

Ogni decisione aperta avrà una issue con label `decisione-utente` (fase F4).
