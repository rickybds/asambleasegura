#!/usr/bin/env python3
"""Escáner de impacto de un cambio en el modelo de dominio (DDD) sobre las especificaciones.

Dado uno o más términos del Lenguaje Ubicuo, lista dónde aparecen:
glosario/dominio, requisitos, escenarios Gherkin (con sus etiquetas) y la RTM.
Sirve de base para que el asistente proponga cambios acotados, sin reescribir todo.

Uso:
  python3 skills/ddd-impacto-bdd/impact_scan.py "segunda convocatoria" "coeficiente"

Solo usa la biblioteca estándar. No modifica archivos.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "docs" / "specs"
DOMINIO = ROOT / "02-dominio-ddd.md"
REQ = ROOT / "sdd" / "requisitos.md"
FEATURES = ROOT / "features"
RTM = ROOT / "rtm.csv"


def norm(text):
    return text.lower()


def scan_lines(path, term):
    hits = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if term in norm(line):
            hits.append((n, line.strip()[:110]))
    return hits


def scan_scenarios(term):
    found = []
    for path in sorted(FEATURES.glob("*.feature")):
        tags, current = [], None
        blocks = []
        for raw in path.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if re.match(r"^(@[\w-]+\s*)+$", line):
                tags.extend(t.lstrip("@") for t in line.split())
                continue
            m = re.match(r"^(Escenario|Esquema del escenario):\s*(.+)$", line)
            if m:
                current = {"file": path.name, "name": m.group(2), "tags": sorted(set(tags)), "text": m.group(2)}
                blocks.append(current)
                tags = []
            elif current is not None:
                current["text"] += " " + line
        found.extend(b for b in blocks if term in norm(b["text"]))
    return found


def main(terms):
    if not terms:
        print(__doc__)
        return 1
    impacted_req, impacted_sc = set(), []
    for raw in terms:
        term = norm(raw)
        print(f"\n=== Término: '{raw}' ===")
        for label, path in (("Dominio/glosario", DOMINIO), ("Requisitos", REQ), ("RTM", RTM)):
            hits = scan_lines(path, term)
            print(f"- {label} ({path.name}): {len(hits)} coincidencia(s)")
            for n, text in hits[:6]:
                print(f"    L{n}: {text}")
            if label == "Requisitos":
                for _, text in hits:
                    m = re.match(r"\|\s*((?:RF|NFR)-\d{2})\s*\|", text)
                    if m:
                        impacted_req.add(m.group(1))
        scs = scan_scenarios(term)
        print(f"- Escenarios Gherkin: {len(scs)}")
        for sc in scs:
            print(f"    [{sc['file']}] {sc['name']}  tags={sc['tags']}")
            impacted_req.update(sc["tags"])
            impacted_sc.append(sc["name"])
    print("\n=== Resumen de impacto ===")
    print(f"Requisitos a revisar: {', '.join(sorted(impacted_req)) or 'ninguno'}")
    print(f"Escenarios a revisar: {len(set(impacted_sc))}")
    print("Siguiente paso: proponer el diff mínimo, actualizar la RTM con "
          "'skills/rtm-auditoria/audit_rtm.py --regen' y auditar con '--check'.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
