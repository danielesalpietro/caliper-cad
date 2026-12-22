#!/usr/bin/env python3
"""verify_docs.py — coerenza deterministica tra documentazione e repo.

Nato dall'audit della documentazione (docs/audit_documentazione_2026-12-20.md
§5.3) e unificato con il punto F2.3 del piano di adeguamento del Supervisor
(un solo strumento). Solo stdlib, nessuna rete, eseguibile da qualunque
directory: `python scripts/verify_docs.py` (exit 0 = verde).

Controlli:
  D1  link Markdown relativi e percorsi del repo citati tra backtick esistono
      (file .md vivi e storici: i percorsi storici restano validi, i file non
      si spostano — D2 del piano di adeguamento)
  D2  ogni verify_*.py del repo è eseguito da regression.yml, e il numero
      citato da README.md e index.html è quello reale
  D3  ogni servizio di docker-compose.yml compare nella tabella dei servizi
      del README; ogni ${VAR} del compose compare in .env.example
  D4  handoff, report e checklist in docs/ dichiarano la loro classe
      (banner STORICO o VIVO nelle prime righe)
  D5  termini superati (scripts/termini-superati.tsv) non ricompaiono nei
      documenti vivi
  C1  invariante dei timeout del gauge-check: watcher < HTTP del verifier <
      orchestratore (issue #43)
  C2  ogni preset `defined: true` è emettibile dalla normalizzazione L2.5
      (issue #44)

I controlli C* toccano codice condiviso il cui fix decide l'utente: finché la
issue è aperta stanno in KNOWN_FAILURES e sono riportati come XFAIL (non
rompono la CI). Se un XFAIL diventa verde, il controllo fallisce: va tolto da
KNOWN_FAILURES nella stessa PR del fix, così la protezione si attiva.
"""
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# controllo -> issue che lo tiene aperto (decisione dell'utente, direttiva 4)
KNOWN_FAILURES = {
    "C1": "#43",
    "C2": "#44",
}

# documenti vivi (D5); gli storici citano legittimamente stati superati
LIVE_DOCS = [
    "README.md", "index.html", "CHANGELOG.md", "docs/logbook.md",
    "config/gauges/README.md", "ops/runpod/README.md", "docs/runbook_runpod.md",
    ".env.example",
]

# directory di primo livello che rendono "un percorso del repo" un token tra backtick
# token tra backtick che sembrano percorsi ma non sono file versionati (D1)
NOT_VERSIONED = {
    "services/orchestrator/retry_log.jsonl": "output di runtime, ignorato da git (retry_policy.py)",
    "config/gauges/pin_D8_GO/NOGO_clearance.step": "abbreviazione in prosa di due file GO e NOGO",
    "scripts/04_check_docs.sh": "previsto da F2.3, mai creato: sostituito da scripts/verify_docs.py (#48)",
}

# file che un piano prevede di creare (D1): citarli è lecito finché non esistono.
# Quando esistono, D1 fallisce e chiede di toglierli da qui (l'elenco si svuota da solo).
PLANNED = {
    "scripts/install-hooks.sh": "F2.2 del piano di adeguamento",
    "scripts/README.md": "F2.6 del piano di adeguamento",
    ".github/pull_request_template.md": "F2.7 del piano di adeguamento",
}

REPO_TOP = ("services/", "ops/", "docs/", "config/", "bench/", ".github/", "scripts/", "runs/")
assert all(t.startswith(REPO_TOP) for t in PLANNED), "PLANNED fuori da REPO_TOP: non verrebbe mai controllato"


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


# documenti esclusi da D1: gli audit citano testo proposto e file di altri branch
D1_EXEMPT = ("docs/audit_documentazione_",)


def md_files():
    out = []
    for p in sorted(ROOT.rglob("*.md")):
        rel = p.relative_to(ROOT).as_posix()
        if rel.startswith(("runs/", ".git/")) or "/node_modules/" in rel:
            continue
        out.append(rel)
    return out


# ---------------------------------------------------------------- D1
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
TICK_RE = re.compile(r"`([^`\s]+)`")


def _clean(target):
    target = target.split("#", 1)[0]
    target = re.sub(r":\d+([-,]\d+)*$", "", target)  # file.py:123 / :12-34
    return target.rstrip(".,;)")


def check_d1():
    errors = [f"PLANNED: `{t}` ora esiste ({why}): toglierlo da PLANNED in scripts/verify_docs.py"
              for t, why in PLANNED.items() if (ROOT / t).exists()]
    for rel in md_files():
        if rel.startswith(D1_EXEMPT):
            continue
        base = (ROOT / rel).parent
        text = read(rel)
        for m in LINK_RE.finditer(text):
            t = m.group(1)
            if re.match(r"^[a-z]+:", t) or t.startswith("#") or t.startswith("mailto"):
                continue
            t = _clean(t)
            if not t:
                continue
            if not (base / t).exists():
                errors.append(f"{rel}: link rotto ({m.group(1)})")
        for m in TICK_RE.finditer(text):
            t = _clean(m.group(1))
            if not t.startswith(REPO_TOP) or any(c in t for c in "<>*{}$…") or t in NOT_VERSIONED \
                    or t in PLANNED:
                continue
            if not ((ROOT / t).exists() or (base / t).exists()):
                errors.append(f"{rel}: percorso citato inesistente (`{m.group(1)}`)")
    return errors


# ---------------------------------------------------------------- D2
def check_d2():
    errors = []
    files = sorted(p for p in ROOT.rglob("verify_*.py")
                   if not p.relative_to(ROOT).as_posix().startswith(("runs/", "scripts/")))
    names = {p.name for p in files}
    wf = read(".github/workflows/regression.yml")
    ran = set(re.findall(r"python (verify_[A-Za-z0-9_]+\.py)", wf))
    for n in sorted(names - ran):
        errors.append(f"regression.yml: {n} non è eseguito in CI")
    for n in sorted(ran - names):
        errors.append(f"regression.yml: esegue {n}, che non esiste")
    n = len(files)
    if f"the {n} verification scripts" not in read("README.md"):
        errors.append(f"README.md §Contributing: non cita 'the {n} verification scripts' (conteggio reale {n})")
    if f"{n} today" not in read("index.html"):
        errors.append(f"index.html §Status: non cita '{n} today' (conteggio reale {n})")
    return errors


# ---------------------------------------------------------------- D3
def compose_services():
    lines = read("docker-compose.yml").splitlines()
    out, inside = [], False
    for ln in lines:
        if re.match(r"^services:\s*$", ln):
            inside = True
            continue
        if inside and re.match(r"^\S", ln) and not ln.startswith("#"):
            inside = False
        m = re.match(r"^  ([a-z0-9][a-z0-9_-]*):\s*$", ln) if inside else None
        if m:
            out.append(m.group(1))
    return out


def check_d3():
    errors = []
    readme = read("README.md")
    for s in compose_services():
        if not re.search(r"^\| `" + re.escape(s) + r"` \|", readme, re.M):
            errors.append(f"README.md §8: servizio `{s}` del compose assente dalla tabella dei servizi")
    env = read(".env.example")
    defined = set(re.findall(r"^#?\s*([A-Z][A-Z0-9_]*)=", env, re.M))
    for v in sorted(set(re.findall(r"\$\{([A-Z][A-Z0-9_]*)", read("docker-compose.yml")))):
        if v not in defined:
            errors.append(f".env.example: manca {v}, usata in docker-compose.yml")
    return errors


# ---------------------------------------------------------------- D4
def check_d4():
    errors = []
    for p in sorted((ROOT / "docs").glob("*.md")):
        if not p.name.startswith(("handoff_", "report_", "checklist_")):
            continue
        head = "\n".join(p.read_text(encoding="utf-8").splitlines()[:8])
        if not re.search(r"\*\*(STORICO|VIVO)\*\*", head):
            errors.append(f"docs/{p.name}: manca il banner **STORICO**/**VIVO** nelle prime 8 righe")
    return errors


# ---------------------------------------------------------------- D5
def check_d5():
    errors = []
    tsv = ROOT / "scripts" / "termini-superati.tsv"
    for ln in tsv.read_text(encoding="utf-8").splitlines():
        if not ln.strip() or ln.startswith("#"):
            continue
        term, why = ln.split("\t", 1)
        for rel in LIVE_DOCS:
            if (ROOT / rel).exists() and term in read(rel):
                errors.append(f"{rel}: termine superato «{term}» — {why}")
    return errors


# ---------------------------------------------------------------- C1
def _int(rel, pattern):
    m = re.search(pattern, read(rel), re.S)
    if not m:
        raise SystemExit(f"verify_docs: pattern non trovato in {rel}: {pattern}")
    return int(m.group(1))


def check_c1():
    watcher = _int("services/verifier/executor/watcher.py",
                   r'GAUGE_CHECK_TIMEOUT_SECONDS",\s*"(\d+)"')
    http = _int("services/verifier/app.py", r"GAUGE_CHECK_HTTP_TIMEOUT_SECONDS\s*=\s*(\d+)")
    orch = _int("services/orchestrator/generate_and_verify.py",
                r'/gauge-check".*?urlopen\(req,\s*timeout=(\d+)\)')
    if not (watcher < http < orch):
        return [f"timeout gauge-check non crescenti: watcher {watcher}s, HTTP verifier {http}s, "
                f"orchestratore {orch}s (serve watcher < HTTP < orchestratore)"]
    return []


# ---------------------------------------------------------------- C2
def check_c2():
    presets = json.loads(read("services/orchestrator/presets.json"))
    defined = [k for k, v in presets.items() if isinstance(v, dict) and v.get("defined")]
    flow = read("services/flowise/chatflows/l25-specification-normalization.json")
    m = re.search(r"Use one of: ([a-z_, ]+)\.", flow)
    if not m:
        return ["chatflow L2.5: elenco dei valori di `feature` non trovato nel prompt"]
    allowed = {x.strip() for x in m.group(1).split(",")}
    return [f"preset `{p}` è defined: true ma L2.5 non può emetterlo (feature ammesse: {sorted(allowed)})"
            for p in defined if p not in allowed]


# ---------------------------------------------------------------- main
CHECKS = [
    ("D1", "link e percorsi", check_d1),
    ("D2", "verify in CI e conteggi", check_d2),
    ("D3", "servizi e variabili del compose", check_d3),
    ("D4", "banner di classe", check_d4),
    ("D5", "termini superati", check_d5),
    ("C1", "ordine dei timeout del gauge-check", check_c1),
    ("C2", "preset raggiungibili da L2.5", check_c2),
]


def main():
    os.chdir(ROOT)
    failed = False
    for cid, name, fn in CHECKS:
        errs = fn()
        known = KNOWN_FAILURES.get(cid)
        if errs and known:
            print(f"XFAIL {cid} {name} — noto, {known}")
            for e in errs:
                print(f"      {e}")
        elif errs:
            failed = True
            print(f"FAIL  {cid} {name} ({len(errs)})")
            for e in errs:
                print(f"      {e}")
        elif known:
            failed = True
            print(f"FAIL  {cid} {name} — ora è verde: togliere {cid} da KNOWN_FAILURES ({known})")
        else:
            print(f"PASS  {cid} {name}")
    print("RISULTATO:", "ROSSO" if failed else "VERDE")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
