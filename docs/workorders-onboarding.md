# Onboarding dei work order — CALIPER

Supervisor: sessione **«Supervisor Caliper-CAD»** (coordina, non esegue i WO). Ogni WO è sub-issue della
issue madre della sua milestone, ha un branch dedicato e un deliverable proprio. L'utente avvia la sessione
esecutrice **aperta nel repo `caliper-cad`** incollando il prompt del WO; lo stesso prompt va come commento
sulla issue del WO (issue #9). Regole: [`governance.md`](governance.md) §3, checklist: [`../metodo.md`](../metodo.md) §4.

> Un WO riattivato dopo settimane ha il prompt **rigenerato dai documenti correnti**. I prompt di M8 qui
> sotto sono stati scritti il 20/12/2026, dopo una pausa del progetto dal 31/08/2026: verificare i percorsi
> citati prima di eseguire.

**Regole comuni (ripetute in ogni prompt):** leggere PRIMA `CLAUDE.md`, POI la issue; segreti mai in chat,
argv, commit; nessun passo che cambia uno stato senza rollback dichiarato; rosso→verde per ogni fix;
esiti con etichetta di fonte e ambiente; logbook per giorno; finding → issue; PR solo su richiesta
dell'utente, nessun merge; se bloccati, **un** messaggio al Supervisor + commento sulla issue, poi stop.

---

## Modello di prompt

```
Sei una sessione esecutrice (work order WO-M<n>.<k>) del progetto CALIPER (repo caliper-cad, pubblico),
supervisionata dalla sessione "Supervisor Caliper-CAD".

1) Leggi PRIMA CLAUDE.md, POI la issue #<n>, POI: <documenti specifici>.
2) Branch: claude/wo-m<n>-<k>-<tema> da develop aggiornato. Push incrementale.
3) Oggetto: <cosa produrre>.
   Fuori ambito: <cosa NON fare>.
4) Prerequisiti e gate: <gate, con la definizione ripetuta>.
5) Passi (ognuno col suo rollback, dichiarato PRIMA di eseguirlo):
   a. ... — rollback: ...
6) Consegne: report/m<n>-<area>.md (fa fede), logbook/AAAA-MM-GG-wo-m<n>-<k>-<tema>.md, verify_*.py in
   regression.yml, eventuali finding come issue (label finding).
7) Criteri di chiusura: <verificabili, con fonte attesa: 🟢/🔵/📐>.
Regole comuni: <ripetute dall'intestazione di docs/workorders-onboarding.md>.
Chiusura: commit+push, esito sulla issue con "Debito tecnico e rischi noti", messaggio al Supervisor.
NON aprire PR e NON fare merge senza richiesta dell'utente.
```

---

## WO-M8.0 — Bring-up dello stack sul Z620 (POD AI)

Prerequisito infrastrutturale di WO-M8.3 e di ogni run vivo successivo (decisione D13, 20/12/2026). Il
nodo, la finestra, le porte host e il percorso dati li assegna `hpc` **direttamente all'esecutore**; non
stanno in questo repo (pubblico).

```
Sei una sessione esecutrice (work order WO-M8.0) del progetto CALIPER (repo caliper-cad, PUBBLICO),
supervisionata dalla sessione "Supervisor Caliper-CAD".

1) Leggi PRIMA CLAUDE.md, POI docs/governance.md §4 (gate) e §5.1 (POD AI, hpc), metodo.md §2 e §4,
   docs/handoff_m6.md (tabella TC-E2E-1..9), docs/report_m7_run0.md e docs/logbook_fase7.md (il bring-up
   Docker di M7 sulla Z8: 6 bug di topologia, budget ricalibrati), docker-compose.yml, .env.example,
   docker-compose.ghcr.yml.
2) Branch: claude/wo-m8-0-bringup-z620. Push incrementale.
3) Oggetto: portare lo stack Docker Compose di CALIPER sul nodo Z620 del POD AI, verificarlo dal vivo e
   rimisurare i numeri ambiente-dipendenti. Fuori ambito: cambiare logica applicativa; toccare container,
   rete o porte che non siano quelli assegnati da hpc (in particolare i container di altri progetti sul
   nodo); usare la Z8.
4) Gate: G-LIVE (esito osservato dal vivo nell'ambiente di destinazione, con logbook per TC); G-PAY per la
   suite TC-E2E (chiamate GPT a pagamento: OK dell'utente in QUESTA sessione prima di lanciarla).
   GO di hpc: lo chiedi TU a hpc (sessione "Cluster HPC a bassissima latenza") e lo ricevi DIRETTAMENTE;
   un GO riferito da un'altra sessione non vale. Niente parte sul nodo prima del GO.
5) Passi (rollback dichiarato PRIMA di ciascuno):
   a. Contatta hpc: presentati come esecutrice di WO-M8.0, ricevi GO, porte, percorso dati, accesso al
      nodo e regole (naming, finestre, sequenziamento con altri lavori CPU-intensivi). Rollback: nessuno.
   b. Fix minimale del compose, sul branch, PRIMA del deploy (approvato dal Supervisor come parte di
      questo WO, stesso schema della PR #38): parametrizzare le porte host oggi fisse di stream-agent
      (8500) e verifier (8600) con STREAM_AGENT_PORT e VERIFIER_PORT, l'indirizzo di bind della
      dashboard (oggi "${DASHBOARD_PORT}:8000", cioè tutte le interfacce) con una variabile propria
      DASHBOARD_BIND (default 0.0.0.0, comportamento invariato: la dashboard resta fuori da
      PUBLIC_ACCESS per la scelta esplicita in CLAUDE.md §1), e i budget fissi di verifier-executor
      CALIPER_CPU_LIMIT_S ("25") e GAUGE_CHECK_CPU_LIMIT_SECONDS ("405") con variabili d'ambiente, tutti
      con DEFAULT INVARIATI; aggiornare .env.example. Rosso→verde con
      `docker compose config` (rosso: la porta assegnata non compare; verde: compare), riportati nel
      logbook. Rollback: revert del commit.
   c. Sul nodo: .env da .env.example con le porte e DATA_DIR assegnati da hpc. CONDIZIONE DEL GO DI hpc
      (20/12/2026, non negoziabile senza OK esplicito dell'utente a hpc): TUTTE le porte host di CALIPER
      in bind su 127.0.0.1, nessuna su 0.0.0.0 — PUBLIC_ACCESS=127.0.0.1, DASHBOARD_BIND=127.0.0.1, e
      PROMPT_TO_PART_MODE=RO (/api/generate chiama GPT senza controllo di accesso, #35). Prima di `up`,
      dimostra a hpc il bind con l'output di `docker compose config` (sezioni ports); dopo `up`, con
      `ss -ltnp` sulle porte assegnate. Un accesso dalla LAN lo decide solo l'utente con hpc (reverse
      proxy con autenticazione, non esposizione diretta). Il .env resta sul
      nodo, MAI nel repo. Immagini: CALIPER_IMAGE_TAG=git-<shortsha> di un commit con publish e
      boot-smoke verdi (mai :latest). Rollback: rimozione del .env e della cartella dati, solo col GO di hpc.
   d. Deploy: `docker compose -f docker-compose.yml -f docker-compose.ghcr.yml pull` e `up -d`; build
      locale di caliper-flowise (ops/docker/flowise/Dockerfile). Prima del `pull`: `docker info`
      (driver-type) e `df -h` del filesystem del content store reale contro ~25–30 GB di immagini
      (finding #40). Prima di `up`: `docker ps`, `docker volume ls` (volumi `caliper_*` preesistenti = stato di un run vecchio, si decide prima) e porte in ascolto, confrontati con l'assegnazione di hpc. Rollback: `docker compose ... down` (MAI `-v`, MAI
      container non CALIPER).
   e. Smoke di ogni servizio; verifiche di isolamento attive come in M7 (rete bloccata da
      verifier-executor, POST al socket-proxy rifiutata, path traversal su /gauge-check rifiutato).
   f. Rimisura dei budget (direttiva 2): il nodo ha 6 core / 12 thread contro i 32 core di M7; sweep TC2
      completo, 3 ripetizioni, fingerprint dell'ambiente, nuovo budget = worst-case × 1.5, applicato via
      .env sul nodo. Durante questa fase niente altri lavori CPU-intensivi sul nodo (sequenzia con hpc).
   g. Suite TC-E2E-1..7 (G-PAY, OK dell'utente), con le stesse attese di M6/M7; ogni divergenza da M7 è un
      bug di ambiente o topologia → finding. E2E-2: confronto con GO 0.305925 mm³ / NO-GO 20.158069 mm³.
   h. Mappatura finale delle porte host a hpc (che tiene il registro del POD).
6) Consegne: fix del compose + .env.example sul branch; report/m8-bringup-z620.md (fa fede: ambiente,
   budget rimisurati, esiti per TC con fonte); logbook/AAAA-MM-GG-wo-m8-0-bringup-z620.md; harvest
   testuale in runs/; finding come issue. PRIVACY (repo pubblico): nei file versionati NIENTE indirizzi IP,
   hostname, percorsi del nodo, nomi di container di altri progetti, porte del registro del POD: si scrive
   "nodo Z620 del POD AI" e "porte assegnate da hpc".
7) Criteri di chiusura: stack su con 🟢 smoke di ogni servizio; 3/3 isolamento 🟢; budget rimisurati 🟢 con
   fingerprint; TC-E2E-1..7 con esito documentato; mappatura porte consegnata a hpc.
Regole comuni: segreti mai in chat/argv/commit (la OPENAI_API_KEY sta solo nel .env del nodo, inserita
dall'utente); mai debug live a pagamento (blocco → stop e harvest); finding → issue; se bloccata, UN
messaggio al Supervisor + commento sulla issue, poi stop.
Chiusura: commit+push, esito sulla issue con "Debito tecnico e rischi noti", messaggio al Supervisor.
NON aprire PR e NON fare merge senza richiesta dell'utente.
```

## WO-M8.1 — Schema L6 formale + validatore

```
Sei una sessione esecutrice (work order WO-M8.1) del progetto CALIPER (repo caliper-cad, pubblico),
supervisionata dalla sessione "Supervisor Caliper-CAD".

1) Leggi PRIMA CLAUDE.md, POI la issue di WO-M8.1 (sub-issue di #20) e #20, POI:
   docs/piano_recupero.md §3/M8, docs/review_tecnica.md C5 e C11, docs/governance.md §4 (gate),
   metodo.md §2 (fonti). Codice che oggi legge i casi L6: services/stream-agent/app.py (scansione di
   DATASET_DIR, file *.json, source=physical) e services/orchestrator/virtual_memory.py
   (_iter_physical_cases, has_physical_failure); in docker-compose.yml L6_DATASET_DIR=/data/dataset.
2) Branch: claude/wo-m8-1-schema-l6 da develop aggiornato. Push incrementale.
3) Oggetto: schema formale del Livello 6 (un caso fisico = un file JSON) con validatore e verify.
   Campi obbligatori (piano_recupero §3/M8): spec arricchita (incl. thread_standard per il matching di
   geometry_key), provenienza (l2_strategy / generator), macchina, materiale/batch, data, misura, esito,
   checker_version. Chiudi l'ambiguità specifica_strutturata/spec ed esito/outcome con UN nome per campo,
   e dichiara come si leggono i file esistenti con i nomi vecchi (compatibilità o migrazione: proposta).
   Fuori ambito: registrare casi reali (WO-M8.2/M8.3); cambiare la logica del gate anti-bias; toccare
   Docker o i chatflow.
4) Gate: G-CI — regression.yml verde sul branch (verify con mock dichiarati).
5) Passi:
   a. Inventario dei campi oggi letti da stream-agent e virtual_memory (sola lettura) — rollback: nessuno.
   b. Test rosso: verify_l6_schema.py che fallisce sul codice attuale (nessuno schema/validatore) — rollback:
      revert del commit.
   c. Schema (JSON Schema o dataclass, motivare la scelta) + validatore + fixture valide e invalide
      (campo mancante, esito non ammesso, checker_version assente) — rollback: revert.
   d. Aggancio del validatore dove i casi vengono letti, senza cambiare il comportamento sui casi validi;
      un caso invalido viene scartato con un log esplicito, mai indicizzato in silenzio — rollback: revert.
   e. Il verify entra in regression.yml come step esplicito — rollback: revert.
   Un cambio a codice condiviso (stream-agent, virtual_memory) è una PROPOSTA sulla issue prima del commit.
6) Consegne: schema + validatore versionati, verify in CI, report/m8-schema-l6.md (fa fede: campi, scelte,
   compatibilità), logbook/AAAA-MM-GG-wo-m8-1-schema-l6.md.
7) Criteri di chiusura: verify rosso osservato prima (🔵, riportato nel logbook) e verde dopo (🔵 CI, link
   alla run); fixture invalide rifiutate; nessuna regressione negli altri verify.
Regole comuni: segreti mai in chat/argv/commit; rollback prima di ogni passo; esiti con etichetta di fonte;
finding → issue; se bloccata, UN messaggio al Supervisor + commento sulla issue, poi stop.
Chiusura: commit+push, esito sulla issue con "Debito tecnico e rischi noti", messaggio al Supervisor.
NON aprire PR e NON fare merge senza richiesta dell'utente.
```

## WO-M8.2 — Bootstrap retroattivo dei casi storici

```
Sei una sessione esecutrice (work order WO-M8.2) del progetto CALIPER (repo caliper-cad, pubblico),
supervisionata dalla sessione "Supervisor Caliper-CAD". Lavoro guidato: i dati li fornisce l'utente
(casi già validati da Fabrizio, raggiungibile solo tramite l'utente).

1) Leggi PRIMA CLAUDE.md, POI la issue di WO-M8.2 e #20, POI report/m8-schema-l6.md (schema di WO-M8.1),
   docs/review_tecnica.md (Rischio #8, bias di sopravvivenza), metodo.md §2.
2) Branch: claude/wo-m8-2-bootstrap-l6. Push incrementale.
3) Oggetto: registrare nello schema L6 i casi storici già validati fisicamente, FAIL inclusi se esistono.
   Fuori ambito: modificare lo schema (eventuali lacune → proposta sulla issue di WO-M8.1); inventare
   campi mancanti (un campo che l'utente non conosce resta vuoto/ignoto, dichiarato, mai stimato).
4) Prerequisiti: WO-M8.1 mergiato; decisione D12 (N casi minimi) presa dall'utente. Gate: G-CI (ogni caso
   passa il validatore).
5) Passi:
   a. Con l'utente: elenco dei casi disponibili, con ciò che si sa di ciascuno — rollback: nessuno.
   b. Un file per caso, validato — rollback: rimozione del file.
   c. Se non esistono FAIL storici: dichiarare il bias di sopravvivenza nel report, non ometterlo.
   d. Verifica che stream-agent li indicizzi (🔵 con mock o 🟢 sullo stack vivo, dichiarare quale) —
      rollback: nessuno (sola lettura).
   Dati personali o di terzi non necessari: fuori dal repo (pubblico).
6) Consegne: casi L6 validati, report/m8-bootstrap-l6.md (elenco, provenienza, lacune, bias),
   logbook/AAAA-MM-GG-wo-m8-2-bootstrap-l6.md.
7) Criteri di chiusura: ≥ N casi (D12) validati; ogni caso con provenienza; bias dichiarato.
Regole comuni e chiusura: come nel modello. NON aprire PR e NON fare merge senza richiesta dell'utente.
```

## WO-M8.3 — Primo lotto fisico e concordanza virtuale↔fisico

```
Sei una sessione esecutrice (work order WO-M8.3) del progetto CALIPER (repo caliper-cad, pubblico),
supervisionata dalla sessione "Supervisor Caliper-CAD". La stampa e la misura le fa l'utente.

1) Leggi PRIMA CLAUDE.md, POI la issue di WO-M8.3 e #20, POI report/m8-schema-l6.md,
   docs/report_m7_run0.md (primo G-code, profilo config/prusaslicer/caliper-pla.ini),
   docs/logbook_fase6.md (numeri GO/NO-GO di E2E-2), metodo.md §2.
2) Branch: claude/wo-m8-3-lotto-fisico. Push incrementale.
3) Oggetto: stampare i pezzi PASS-virtuali di M6/M7 (e, se l'utente vuole, un FAIL-virtuale noto come
   controllo), misurarli al calibro, registrarli nello schema L6, produrre la tabella di concordanza
   virtuale↔fisico (domanda aperta #2 della review, la domanda fondante del progetto).
   Fuori ambito: cambiare tolleranze o calibri per "far tornare" la concordanza; la discordanza è un
   risultato, va registrata (finding), non corretta.
4) Prerequisiti: WO-M8.1 mergiato. Gate: G-PHYS — pezzo stampato e misurato al calibro, registrato nello
   schema L6 (definizione da ripetere nel report).
5) Passi:
   a. Scelta dei pezzi e del protocollo di misura con l'utente (cosa si misura, con che strumento, quante
      ripetizioni) PRIMA di stampare — rollback: nessuno.
   b. G-code con lo stack (slicer-watcher / PrusaSlicer) sul nodo del POD AI concesso da hpc, nella sua
      finestra e con il suo GO diretto (decisione D13, docs/governance.md §5.1); deploy dei container
      secondo le regole di hpc; verificare prima porte e servizi (docker ps). Profilo:
      config/prusaslicer/caliper-pla.ini — rollback: arresto dei container CALIPER avviati, nessun altro
      stato cambiato oltre ai file prodotti.
   c. Stampa e misura (utente) — 📐; registrazione validata — rollback: rimozione del file.
   d. Tabella di concordanza nel report e voce nel logbook.
6) Consegne: casi L6 del lotto, report/m8-concordanza.md (protocollo, misure 📐, tabella, discordanze),
   logbook/AAAA-MM-GG-wo-m8-3-lotto-fisico.md, finding per ogni discordanza.
7) Criteri di chiusura: ≥ 1 lotto stampato-misurato-registrato; tabella di concordanza con fonti.
Regole comuni e chiusura: come nel modello. NON aprire PR e NON fare merge senza richiesta dell'utente.
```

## WO-ADG.6 — Etichette di fonte retroattive (D5)

```
Sei una sessione esecutrice (work order WO-ADG.6, piano di adeguamento) del progetto CALIPER (repo
caliper-cad, pubblico), supervisionata dalla sessione "Supervisor Caliper-CAD".

1) Leggi PRIMA CLAUDE.md, POI la sua issue, POI metodo.md §2 (legenda e regole) e
   docs/piano_adeguamento_metodo.md §5 F6.
2) Branch: claude/wo-adg-6-fonti. Un commit per documento.
3) Oggetto: aggiungere le etichette di fonte alle affermazioni di ESITO dei documenti storici, senza
   cambiarne il contenuto. Ordine: docs/report_run0.md, docs/report_m7_run0.md, docs/logbook_fase6.md;
   poi docs/review_tecnica.md; poi docs/logbook_fase1..5.md e docs/logbook_fase7.md; infine README.md
   (sezione Status, legenda in inglese).
   Fuori ambito: correggere esiti, riscrivere frasi, spostare file (D2: gli storici restano in docs/).
4) Regole: dove la fonte non si ricostruisce dal documento, dai runs/ o dalla storia git, si scrive ⚪ con
   una nota, non si indovina. Un ⚪ dove il testo dichiarava un esito verde = finding (issue).
   Nelle colonne di STATO (es. tabella milestone di docs/logbook.md) 🟢/🟡 restano stato: non toccarle.
5) Consegne: i documenti etichettati; nella PR, per ogni documento, il conteggio di affermazioni etichettate
   per tipo (🟢/🔵/📐/📄/⚪/🌐); logbook/AAAA-MM-GG-wo-adg-6-fonti.md.
6) Criteri di chiusura: tutti i documenti dell'elenco ripassati; finding aperti per i ⚪ critici.
Regole comuni e chiusura: come nel modello. NON aprire PR e NON fare merge senza richiesta dell'utente.
```
