"""Erzeugt die Bilder (SVG und PNG) zu den Diagrammen in docs/diagramme/.

Der Mermaid-Block in der jeweiligen Markdown-Datei ist die einzige Quelle.
Aufruf ohne Argumente rendert das Pipeline-Sequenzdiagramm:

    python scripts/diagramme-rendern.py

Mit Pfad als Argument wird das angegebene Diagramm gerendert:

    python scripts/diagramme-rendern.py docs/diagramme/klassendiagramm.md

Die Bilder landen immer in docs/diagramme/.

Voraussetzung: Node.js mit npx. Das Paket @mermaid-js/mermaid-cli wird beim
ersten Lauf automatisch geladen und danach aus dem Cache verwendet.
"""

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
ZIEL_ORDNER = WURZEL / "docs" / "diagramme"
STANDARD_QUELLE = ZIEL_ORDNER / "pipeline-sequenz.md"
FORMATE = ("svg", "png")


def main():
    quelle = Path(sys.argv[1]).expanduser().resolve() if len(sys.argv) > 1 else STANDARD_QUELLE

    if not quelle.exists():
        raise SystemExit(f"Quelle fehlt: {quelle}")

    text = quelle.read_text(encoding="utf-8")
    bloecke = re.findall(r"```mermaid\n(.*?)\n```", text, re.S)
    if not bloecke:
        raise SystemExit(f"Kein Mermaid-Block in {quelle.name} gefunden")

    basis_name = quelle.stem

    # Passenden Mermaid-Block auswählen
    if "sequenz" in basis_name.lower():
        sequenz = [b for b in bloecke if b.lstrip().startswith("sequenceDiagram")]
        block = sequenz[0] if sequenz else bloecke[0]
    elif "klassen" in basis_name.lower():
        klassen = [b for b in bloecke if b.lstrip().startswith("classDiagram")]
        block = klassen[0] if klassen else bloecke[0]
    elif len(bloecke) == 1:
        block = bloecke[0]
    else:
        block = bloecke[0]

    if shutil.which("npx") is None:
        raise SystemExit("npx nicht gefunden. Node.js installieren: https://nodejs.org")

    with tempfile.TemporaryDirectory() as temporaer:
        quelle_mmd = Path(temporaer) / "diagramm.mmd"
        quelle_mmd.write_text(block + "\n", encoding="utf-8")

        for endung in FORMATE:
            ziel = ZIEL_ORDNER / f"{basis_name}.{endung}"
            befehl = [
                "npx", "-y", "@mermaid-js/mermaid-cli",
                "-i", str(quelle_mmd),
                "-o", str(ziel),
                "-b", "white",
            ]
            lauf = subprocess.run(befehl, shell=True)
            if lauf.returncode != 0:
                raise SystemExit(f"Rendern nach {endung} fehlgeschlagen")
            groesse = ziel.stat().st_size / 1024
            print(f"{ziel.relative_to(WURZEL)}  {groesse:.1f} KiB")


if __name__ == "__main__":
    main()
