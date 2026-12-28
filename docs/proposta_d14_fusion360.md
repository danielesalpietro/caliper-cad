# Proposta D14 — Fusion 360 come controllo indipendente del collaudo virtuale

> Stato: **decisa** il 27/12/2026 (§5; `docs/governance.md` §7.1). Scritta dal Supervisor il
> 27/12/2026 su richiesta dell'utente. Il §3 raccoglie le risposte della sessione locale «Connessione
> Fusion360», attiva dal 26/12/2026.

## 1. Domanda

È utile inserire nel flusso di CALIPER fasi di verifica, test e calibrazione eseguite in Fusion 360, tramite un
connettore o un server MCP? Se sì, dove vanno e con quale peso?

## 2. Proposta

Fusion 360 entra come **controllo indipendente e opzionale**: una seconda opinione da mettere accanto al
collaudo di CALIPER. **Non** entra come fase della catena e **non** diventa mai un gate.

### 2.1 Perché non come fase della catena

Il valore di CALIPER sta nel collaudo deterministico e ripetibile: verificatore isolato senza rete
(`network_mode: none`), un `verify_*.py` in CI per ogni comportamento, esiti rieseguibili al gate. Fusion 360
rompe questi requisiti ⚪:

- richiede licenza, interfaccia grafica e account con cloud Autodesk;
- non gira nel container isolato, né in CI, né sul POD AI;
- si aggiorna da solo, quindi un risultato vale solo per la versione registrata: ripetibile tra esecuzioni
  sulla stessa versione 🟢 (su solidi semplici, §3), non garantito tra versioni ⚪.

Un esito ottenuto in Fusion non può quindi chiudere G-CI né G-LIVE. Non sostituisce nemmeno la misura al
calibro (G-PHYS).

### 2.2 Dove serve

| # | Uso | Valore | Note |
|---|---|---|---|
| U1 | **Concordanza dei volumi di interferenza**: sugli stessi STEP (pezzo e calibro GO/NO-GO) rifare in Fusion l'intersezione dei corpi e confrontare il volume con quello di OpenCascade | alto: due motori geometrici diversi (OCC e il motore di Fusion) rendono visibile un errore sistematico del verificatore, il rischio che la regola anti-bias in `retry_policy.py` già prevede («se il verificatore ha un bug sistematico…») | candidati: E2E-2 (GO 0,305925 / NO-GO 20,158069 mm³), E2E-4 (0,0 / 0,0 mm³), calibri di `sweep` |
| U2 | **Calibri di riferimento**: modellare in Fusion filetti e fori dalle sue tabelle ISO e confrontarli con i calibri generati da CALIPER | medio: seconda fonte 📄 sulla geometria nominale | dipende da come Fusion modella i filetti (cosmetici o reali) ⚪ |
| U3 | **Doppia verifica per WO-QRNG.1**: interferenze su staffa e dima di Forge-QRNG prima di consegnare l'esito | medio: l'esito esce dal progetto, conviene confermarlo | gli STEP sono di un altro progetto: vanno caricati sul cloud Autodesk solo con il consenso dell'utente |
| U4 | **Calibrazione fisica (WO-M8.3)**: Fusion indica le quote da misurare e le sezioni | basso | la misura resta 📐 al calibro; Fusion non la sostituisce |

### 2.3 Come si inquadra nel metodo

- **Etichetta di fonte:** un esito ottenuto in Fusion e osservato è 🟢 di un **altro strumento**. Il report deve
  sempre scrivere «🟢 Fusion 360 (versione)», mai il solo 🟢, e tenerlo separato dalle colonne di CALIPER.
- **Gate:** nessuno. Una discordanza OCC↔Fusion oltre la soglia apre una issue `finding`; non fa fallire
  nulla in automatico.
- **Soglia di concordanza:** da fissare nel WO con i dati alla mano, mai a priori (direttiva 2). La propongo
  relativa al volume e assoluta sotto 1 mm³, perché vicino allo zero un confronto in percentuale non regge.
- **Dove gira:** sul PC dell'utente, comandato da una persona o da Claude via add-in/server MCP locale. Mai sul
  POD AI, mai in CI.
- **Privacy:** repo pubblico. Nei report vanno numeri e versioni, mai account, percorsi locali o link al cloud
  Autodesk.

## 3. Collegamento a Fusion

Risposte della sessione «Connessione Fusion360» al Supervisor, 27/12/2026. Sono dati riferiti, non riosservati
dal Supervisor; le etichette di fonte sono quelle della sessione.

- **Collegamento 🟢:** server MCP «Autodesk_Fusion», già disponibile nella sessione Claude dell'app desktop. Non
  l'ha scritto la sessione e non c'è un nostro repo dietro.
  - Strumenti: `read`, `execute`, `update`, `electronics_read`. `execute` esegue script Python o TypeScript con
    l'API di Fusion dentro l'istanza aperta.
  - Istanza: Fusion 2707.1.23 in locale su Windows 10, con l'interfaccia aperta; il processo non è in ascolto su
    porte TCP.
  - Che sia il server ufficiale di Autodesk è dedotto dal nome ⚪; il trasporto tra Claude e Fusion non è noto.
- **Intersezione e volume via API, senza passi manuali 🟢:** con `TemporaryBRepManager` (corpi in memoria,
  script in sola lettura), 3 ripetizioni identiche, circa 15 ms per 3 intersezioni.
  - Cubo/cubo: 4200,0 mm³ (atteso 4200).
  - Cilindro/cubo: 1570,7963267948292 mm³ (atteso 1570,7963267948965).
  - Lama spessa 0,01 mm: 3,9999999999995595 mm³ (atteso 4,0).
  - Corpi disgiunti: 0 facce, volume 0.
  - Unità: l'API lavora in cm e cm³, quindi i volumi vanno moltiplicati per 1000.
- **Import STEP ⚪:** `importManager.createSTEPImportOptions` esiste nell'API ma non è stato provato. La catena
  completa STEP → intersezione → volume **non è ancora dimostrata**.
- **Limiti 🟢:**
  - serve Fusion aperto;
  - gli script che scrivono non partono se c'è una finestra di comando aperta;
  - un documento «Part» accetta un solo componente, ma corpi separati nella radice funzionano;
  - il salvataggio va nel progetto cloud Autodesk. In un documento salvato la sessione ha trovato una modifica
    non sua che aveva rotto un pezzo, quindi per ogni prova serve **un documento nuovo, da non salvare**.
- **Non verificato ⚪:** tipo di licenza e vincoli, uso offline, se un import locale carica qualcosa sul cloud,
  esecuzione senza interfaccia, stabilità dei numeri tra versioni. Fusion si aggiorna da solo, quindi la
  versione va registrata con ogni esito.
- **Esiti:** nessun confronto con OpenCascade, nessun GO/NO-GO, nessun pezzo stampato.
- **Parere della sessione:** adatto come seconda fonte, non come gate. Prima di decidere servono 2–3 coppie STEP
  con volume OCC già noto, tra cui un caso a contatto (volume 0) e uno quasi tangente, e una soglia di accordo
  fissata prima di vedere i risultati. La prova la fa solo con l'OK dell'utente.

Connettori al 27/12/2026 🟢 (ricerca del Supervisor nel registro dei connettori di Claude): il registro non ha
un connettore che apra i modelli di Fusion; «Autodesk Product Help» dà accesso solo alla documentazione. Il
server «Autodesk_Fusion» è disponibile nell'app desktop, non nel registro.

## 4. Work order che ne deriverebbe

**WO-FUS.1 — concordanza OCC↔Fusion sui calibri** (in parallelo a M8, D14c):

- input versionato, con SHA-256 ricalcolati prima di ogni prova:
  - pezzo di E2E-2 di M6, `runs/20260822-182307-tc-e2/workspace/caliper-runs/20260822-182307-tc-e2/parts/` (volumi OCC
    noti 📄: GO 0,305925 mm³, NO-GO 20,158069 mm³, `docs/logbook_fase6.md`);
  - calibri `config/gauges/thread_M6_{GO,NOGO}_ISO68-1.step` e `config/gauges/pin_D8_{GO,NOGO}_clearance.step`;
  - come chiede la sessione Fusion, almeno un caso a contatto (volume 0) e uno quasi tangente;
- **il collaudo dei filetti non è una sola intersezione** 📄 (`services/verifier/executor/gauge_check.py`,
  `run_sweep`): è uno sweep elicoidale di N passi, in cui a ogni passo il calibro è traslato in z di
  `offset_mm` e ruotato di `offset_mm / pitch × 360°`; il volume dichiarato è il **massimo** sui passi. Il
  confronto va quindi fatto **passo per passo** con le stesse posizioni, non solo sul massimo;
- soglia di accordo fissata e versionata **prima** di vedere i risultati Fusion;
- output: tabella di concordanza (caso, volume OCC, volume Fusion, scarto) in `report/`, logbook per caso;
- primo passo del WO, il prerequisito non ancora dimostrato: import STEP via API, poi intersezione e volume su
  una coppia di cui si conosce il volume OCC. Se non riesce senza passi manuali, il WO si riduce a una prova
  manuale dichiarata;
- ogni prova in un documento Fusion nuovo, mai salvato; versione di Fusion registrata con ogni esito;
- gate: nessuno; un logbook per caso con input, comando e output reale.

## 5. Decisioni dell'utente (27/12/2026)

- **D14a — sì.** Fusion entra come seconda fonte non vincolante, «soprattutto in fase di sviluppo e
  addestramento per rendere migliori i nostri risultati futuri» (parole dell'utente). Conseguenze per il
  metodo:
  - resta **mai gate**: un esito Fusion non promuove né boccia un pezzo; una discordanza apre un finding;
  - quando un esito Fusion entra in un dato usato per sviluppo o addestramento (memoria L6/L7, casi di
    taratura, confronto tra modelli), porta l'etichetta «🟢 Fusion 360 (versione)» ed è tenuto **separato**
    dall'esito OCC e dalla misura fisica 📐, mai fuso con essi né usato come loro sostituto;
  - la misura fisica resta l'unica verità sul pezzo stampato (G-PHYS).
- **D14b — sì.** Consenso a caricare sul cloud Autodesk gli STEP di CALIPER e, per U3/WO-QRNG.1, quelli di
  Forge-QRNG. Restano le regole di riservatezza del §2.3: nei documenti Fusion nessun nome di nodo,
  indirizzo, percorso del POD AI o segreto.
- **D14c — in parallelo a M8**, scelta del Supervisor su delega dell'utente. Motivi ⚪: WO-FUS.1 gira sul PC
  dell'utente, non chiede una finestra a `hpc` né GPU, non costa run a pagamento e non tocca i file di
  WO-M8.1 (schema L6 e validatore). Vincolo: finché lo schema L6 di WO-M8.1 non esiste, la tabella di
  concordanza va in `report/` in formato provvisorio dichiarato e si migra nello schema quando è pronto.
  Il primo passo resta la prova dell'import STEP e della catena completa (§4).

L'avvio di WO-FUS.1 richiede comunque il GO dell'utente **direttamente** nella sessione che lo esegue
(`docs/governance.md` §5.2): un GO riferito dal Supervisor non vale.

## Debito tecnico e rischi noti

- Una dipendenza da software proprietario e da cloud sta fuori dal perimetro di riproducibilità di CALIPER.
  Va tenuta opzionale, altrimenti diventa un punto unico di guasto.
- Le versioni di Fusion si aggiornano da sole ⚪: una concordanza vale solo per la versione registrata.
- Non ancora dimostrati: import STEP e catena completa; licenza, uso offline, caricamento sul cloud durante un
  import locale. Il server MCP «Autodesk_Fusion» non è nostro: aggiornamenti e comportamento non sono
  sotto il nostro controllo.
- Le intersezioni di prova di Fusion sono ripetibili su solidi semplici (3/3 identiche 🟢 riferito); sui
  filetti, con superfici elicoidali e casi quasi tangenti, non è ancora detto.
- Uso in sviluppo e addestramento (D14a): se gli esiti Fusion finissero nei dati di addestramento senza
  etichetta, o fusi con OCC, il modello imparerebbe un riferimento non verificato al calibro. Per questo
  l'etichetta propria e la separazione da OCC e 📐 sono obbligatorie (§5); va previsto nello schema L6
  (WO-M8.1) un campo per la fonte di ogni esito.
- In parallelo a M8 (D14c), WO-FUS.1 produce dati prima che esista lo schema L6: il formato provvisorio va
  migrato, altrimenti restano due formati.
