# Sequenzdiagramm der Pipeline

Ablauf vom Commit bis zur Rückmeldung, mit beiden Ausgängen. Erfüllt das
Must-Kriterium aus Szenario C, Teil 1: „Sie haben ein Sequenzdiagramm für Ihre
Pipeline erstellt. Bitte beziehen Sie die Entwicklung, Qualitätssicherung und
die verwendeten Protokolle mit ein."

```mermaid
sequenceDiagram
    autonumber
    participant E as Entwickler
    participant R as Lokales Repository
    participant G as GitHub
    participant A as GitHub Actions
    participant U as CI-Runner
    participant Y as PyPI
    participant P as pytest

    E->>R: git add und git commit
    E->>G: git push origin main
    Note over E,G: HTTPS mit TLS, Port 443
    G->>A: push-Ereignis startet den Workflow
    A->>U: Matrix erzeugt zwei Jobs
    U->>G: actions/checkout@v4
    Note over U,G: HTTPS, Port 443
    U->>Y: pip install -r requirements.txt
    Note over U,Y: HTTPS, Port 443
    U->>P: python -m pytest -W error
    P-->>U: Tests bestanden oder Fehler
    alt alle Tests bestanden
        U->>G: Status success
        G-->>E: grüne Markierung am Commit
    else mindestens ein Test fehlgeschlagen
        U->>G: Status failure
        G-->>E: rote Markierung und Log
        E->>R: Fehler lokal beheben
        Note over E: erneut committen, zurück zu Schritt 2
    end
```

Die Bilder `pipeline-sequenz.svg` und `pipeline-sequenz.png` entstehen aus diesem Block:

```powershell
python scripts/diagramme-rendern.py
```

## Beteiligte

| Beteiligter | Rolle | Anforderungsteil |
|:---|:---|:---|
| Entwickler | schreibt Code, committet, pusht | Entwicklung |
| Lokales Repository | Arbeitskopie und Historie | Entwicklung |
| GitHub | Remote-Repository, nimmt den Push an, zeigt Status | Protokoll und Transport |
| GitHub Actions | wertet das `push`-Ereignis aus, startet den Workflow | Qualitätssicherung |
| CI-Runner | führt die Schritte aus, einmal auf Ubuntu und einmal auf Windows | Qualitätssicherung |
| PyPI | liefert die Pakete aus `requirements.txt` | Protokoll und Transport |
| pytest | führt die Tests der Suite aus, `-W error` macht Warnungen zu Fehlern | Qualitätssicherung |

## Protokolle

| Verbindung | Protokoll | Port | Verschlüsselung |
|:---|:---|:---|:---|
| Entwickler → GitHub (`git push`) | Git über HTTPS | 443 | TLS |
| CI-Runner → GitHub (`checkout`, Statusmeldung) | HTTPS, REST-API | 443 | TLS |
| CI-Runner → PyPI (`pip install`) | HTTPS | 443 | TLS |
| GitHub → Entwickler (Statusanzeige) | HTTPS | 443 | TLS |

Alle Verbindungen laufen ausgehend über Port 443. Die Pipeline öffnet keine
eingehenden Ports und braucht keine Zugangsdaten im Klartext.
