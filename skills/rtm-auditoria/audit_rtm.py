#!/usr/bin/env python3
"""Auditoría y regeneración de la Matriz de Trazabilidad (RTM) de AsambleaSegura.

Fuentes de verdad:
  - docs/specs/sdd/requisitos.md  -> requisitos (RF-xx, NFR-xx)
  - docs/specs/features/*.feature -> escenarios Gherkin, enlazados por etiquetas @RF-xx / @NFR-xx
  - docs/specs/rtm.csv            -> matriz derivada

Uso:
  python3 skills/rtm-auditoria/audit_rtm.py --check   # audita y falla (código 1) si hay inconsistencias
  python3 skills/rtm-auditoria/audit_rtm.py --regen   # recalcula rtm.csv desde las fuentes

Solo usa la biblioteca estándar.
"""

import argparse
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "docs" / "specs"
REQ_FILE = ROOT / "sdd" / "requisitos.md"
FEATURES_DIR = ROOT / "features"
RTM_FILE = ROOT / "rtm.csv"

CAMPOS = ["id", "tipo", "requisito", "contexto", "fuente", "prioridad",
          "feature", "escenarios", "componente", "estado"]
SEP = " | "
ID_RE = re.compile(r"^(RF|NFR)-\d{2}$")


def parse_requisitos():
    """Devuelve {id: {...}} leyendo las tablas de requisitos.md."""
    reqs = {}
    for line in REQ_FILE.read_text(encoding="utf-8").splitlines():
        if not line.startswith("| RF-") and not line.startswith("| NFR-"):
            continue
        cols = [c.strip() for c in line.strip().strip("|").split("|")]
        rid = cols[0]
        if not ID_RE.match(rid):
            continue
        if rid.startswith("RF-"):
            reqs[rid] = {"tipo": "RF", "requisito": cols[1], "contexto": cols[2],
                         "fuente": cols[3], "prioridad": cols[4]}
        else:
            reqs[rid] = {"tipo": "NFR", "requisito": f"{cols[1]}: {cols[3]} ({cols[2]})",
                         "contexto": "Transversal", "fuente": "-", "prioridad": "Alta",
                         "atributo": cols[1]}
    return reqs


def parse_features():
    """Devuelve la lista de escenarios con su archivo, nombre, etiquetas y cuerpo."""
    scenarios = []
    for path in sorted(FEATURES_DIR.glob("*.feature")):
        tags, current = [], None
        for raw in path.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if re.match(r"^(@[\w-]+\s*)+$", line):
                tags.extend(t.lstrip("@") for t in line.split())
                continue
            m = re.match(r"^(Escenario|Esquema del escenario):\s*(.+)$", line)
            if m:
                current = {"file": path.name, "name": m.group(2).strip(),
                           "tags": set(tags), "body": []}
                scenarios.append(current)
                tags = []
                continue
            if line.startswith("Antecedentes:"):
                current = None
            if current is not None:
                current["body"].append(line)
    return scenarios


def derive(reqs, scenarios):
    """Calcula, por requisito, los escenarios y archivos que lo cubren."""
    cov = {rid: {"escenarios": [], "features": []} for rid in reqs}
    for sc in scenarios:
        for tag in sc["tags"]:
            if tag in cov:
                cov[tag]["escenarios"].append(sc["name"])
                if sc["file"] not in cov[tag]["features"]:
                    cov[tag]["features"].append(sc["file"])
    return cov


def read_rtm():
    if not RTM_FILE.exists():
        return {}
    with RTM_FILE.open(encoding="utf-8", newline="") as fh:
        return {row["id"]: row for row in csv.DictReader(fh)}


def check(reqs, scenarios):
    errors, warnings = [], []
    cov = derive(reqs, scenarios)
    rtm = read_rtm()

    names = [s["name"] for s in scenarios]
    for dup in sorted({n for n in names if names.count(n) > 1}):
        errors.append(f"Escenario duplicado: '{dup}'")

    for sc in scenarios:
        req_tags = {t for t in sc["tags"] if ID_RE.match(t)}
        if not req_tags:
            errors.append(f"Escenario sin etiqueta de requisito: '{sc['name']}' ({sc['file']})")
        for t in req_tags - set(reqs):
            errors.append(f"Etiqueta @{t} no existe en requisitos.md: '{sc['name']}'")
        body = " ".join(sc["body"]).lower()
        if "hallazgo" in body and "cita" not in body:
            errors.append(f"Hallazgo sin cita normativa: '{sc['name']}'")
        if any(t.startswith("NFR-") for t in req_tags):
            if not re.search(r"\d", body):
                errors.append(f"NFR sin umbral numérico: '{sc['name']}'")
            attr = " ".join(reqs[t].get("atributo", "") for t in req_tags if t in reqs).lower()
            if "latencia" in attr and not ("percentil 95" in body and "percentil 99" in body):
                errors.append(f"NFR de latencia sin P95 y P99: '{sc['name']}'")

    for rid, info in cov.items():
        if not info["escenarios"]:
            errors.append(f"Requisito {rid} sin escenarios Gherkin")
        if rid not in rtm:
            errors.append(f"Requisito {rid} ausente en rtm.csv")
        else:
            stored = [s for s in rtm[rid]["escenarios"].split(SEP) if s]
            if sorted(stored) != sorted(info["escenarios"]):
                errors.append(f"RTM desactualizada para {rid}: ejecutar --regen")
    for rid in set(rtm) - set(reqs):
        errors.append(f"RTM contiene {rid}, que no existe en requisitos.md")
    return errors, warnings, cov


def regen(reqs, scenarios):
    cov = derive(reqs, scenarios)
    previous = read_rtm()
    rows = []
    for rid, meta in reqs.items():
        old = previous.get(rid, {})
        rows.append({
            "id": rid, "tipo": meta["tipo"], "requisito": meta["requisito"],
            "contexto": meta["contexto"], "fuente": meta["fuente"], "prioridad": meta["prioridad"],
            "feature": ", ".join(cov[rid]["features"]),
            "escenarios": SEP.join(cov[rid]["escenarios"]),
            "componente": old.get("componente") or "por asignar",
            "estado": old.get("estado") or "Especificado",
        })
    with RTM_FILE.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=CAMPOS)
        writer.writeheader()
        writer.writerows(rows)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="auditar consistencia")
    mode.add_argument("--regen", action="store_true", help="regenerar rtm.csv")
    args = parser.parse_args()

    reqs, scenarios = parse_requisitos(), parse_features()
    if args.regen:
        rows = regen(reqs, scenarios)
        print(f"rtm.csv regenerada: {len(rows)} requisitos, {len(scenarios)} escenarios.")
        return 0

    errors, _, cov = check(reqs, scenarios)
    print(f"Requisitos: {len(reqs)} | Escenarios: {len(scenarios)} | "
          f"Cobertura: {sum(1 for v in cov.values() if v['escenarios'])}/{len(reqs)}")
    for e in errors:
        print(f"  ERROR: {e}")
    print("RESULTADO:", "OK, sin inconsistencias" if not errors else f"{len(errors)} inconsistencia(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
