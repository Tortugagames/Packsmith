# Packsmith – Versionshistorie

Stand 2026-12-03. Zusammenfassung der tatsächlich veröffentlichten stabilen GitHub-Releases; ältere Details nach Bedarf im jeweiligen Tag prüfen. Keine erfundenen Release-Einträge für nicht vorliegende Versionen. [Alle Releases](https://github.com/Tortugagames/Packsmith/releases).

## [1.8.2](https://github.com/Tortugagames/Packsmith/releases/tag/v1.8.2) – Workspace & Usability
- Studio-/Projekt-Navigation und eigener Erstellen-Tab, keine obere Pfadauswahl; manuelle Modpacks weiterhin erreichbar.
- Größere abgerundete Buttons und Panels, lokaler Entwurf mit Wiederherstellung und bestätigtem vollständigem Reset, Modkarten und Versionsauswahl.
- Quellen-/projektbezogene 404- und Planprüfung; keine automatische Ersatzinstallation. Lokale Rasterdiagramme, Flows, Graphen und Tabellenpolitur. Englische Questbooks als Agentvorgabe.
- Neue Regressionstests einschließlich öffentlichem Katalog-Smoke-Test. [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47199264051) · [Release 1.8.2](https://github.com/Tortugagames/Packsmith/releases/tag/v1.8.2). Windows 122 bestanden/2 übersprungen; Linux 121 bestanden/3 übersprungen (je 124 Tests). Fünf neue lokale Regressionstests je Plattform erfolgreich, zusätzlicher öffentlicher Katalogtest unter Linux erfolgreich: Create für Minecraft 1.20.1/Forge mit Pflichtabhängigkeiten und kontrollierter HTTP 404 für unbekanntes Projekt. Publish erfolgreich; alle vier ZIP-/SHA-256-/Recovery-Assets hochgeladen. Die ursprüngliche 404-Anfrage des Nutzers bleibt unbekannt; echte Nutzer-KI-Antworten, visuelle Darstellung und Minecraft-Spielstart auf Nutzer-PC noch offen.

## [1.8.1](https://github.com/Tortugagames/Packsmith/releases/tag/v1.8.1) – Chat & Theme Studio
- Theme-Dialogkorrektur, Obsidian und Deep Ocean, sieben Themes.
- Inline-Katalogbilder, Markdown-Tabellen, begrenzte Balken- und Ablaufvisualisierungen; verständlichere Antworten.
- Mehrstufiger Konzeptchat mit Abbruch und Übernahme in die neu erstellte Instanz; erweiterte Versionsfelder optional, Installationsplan getrennt.
- Fortschrittsbalken im Footer, animiertes Assistenten-Symbol; neue Regressionstests. [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47190813590) · [Release 1.8.1](https://github.com/Tortugagames/Packsmith/releases/tag/v1.8.1). Windows 117 bestanden/1 übersprungen; Linux 115 bestanden/3 übersprungen (je 118 Tests). Alle fünf neuen Regressionstests bestanden je Plattform; Publish erfolgreich und alle vier Assets als hochgeladen verifiziert. Reale Darstellung auf Nutzer-PC, echte CDN-Abrufe und KI-Antworten noch nicht praktisch geprüft.

## [1.8.0](https://github.com/Tortugagames/Packsmith/releases/tag/v1.8.0) – Prism Studio
- Prism-Instanzübersicht und konfigurierbare Launcher-Verbindung, neue Instanzen aus bestätigtem Plan, optionaler KI-Konzeptentwurf, Modrinth-Suche, gemeinsame Versionen/Loader und Pflichtabhängigkeiten.
- Prüfsummen, sichere Dateinamen, isolierte neue Instanzen; kontrollierter Start und Auswertung neuer Test-Logs.
- Elf neue Regressionstests für Dateisicherheit, Versionswahl, Plan-Konflikte, CLI, GUI und Planbestätigung. [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47183982113): Windows 112 bestanden/1 übersprungen, Linux 110 bestanden/3 übersprungen (je 113 Tests); Publish erfolgreich, ZIP/SHA-256 und Recovery/SHA-256 verifiziert hochgeladen. Netzwerk und Launcher simuliert; tatsächliche Prism-/Minecraft-Ausführung und Nutzerkonto noch nicht praktisch geprüft.

## [1.7.5](https://github.com/Tortugagames/Packsmith/releases/tag/v1.7.5) – Performance
- Persistenter stat-basierter Mod-Metadaten-Cache; neue, geänderte und umbenannte Dateien erkennen, manuelle Neuanalyse möglich.
- Chat/Inventar im Worker, Modlogos bei Bedarf, begrenzter Tk-Bildcache, Modmarkierung ohne Karten-Neuaufbau, Such-Debounce, verzögerter Aufbau versteckter Karten und inkrementelles Chatrendering.
- Hüpfender Grasblock als globale Arbeitsanimation. Design, Datenformate, KI und Recovery beibehalten.
- [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47046829628): Windows 101/102 bestanden, 1 übersprungen; Linux 99/102 bestanden, 3 übersprungen; Veröffentlichung erfolgreich.

### Synthetische Benchmarks aus der Windows-CI
| Anzahl Modarchive | Kalt (ms) | Warm (ms) |
| ---: | ---: | ---: |
| 100 | 49,3 | 6,8 |
| 300 | 126,5 | 18,5 |
| 600 | 277,9 | 38,8 |

Beim Warmtest keine erneuten JAR-Metadaten-Parser-Aufrufe. Chatrendering bei 10/100/500 gespeicherten Nachrichten: 26,7/44,5/47,1 ms (max. 16 initial sichtbar). Keine Messung realer Nutzer-Modpacks, Gesamtstartzeit, RAM oder Modellantwortzeit.

## [1.7.4](https://github.com/Tortugagames/Packsmith/releases/tag/v1.7.4) – Soft Studio
Deutlich sichtbare Rundungen, kompakte Buttons, geformte eigene Chatblasen, weichere Panels und Statusbereich. Windows-Regressionsfehler beim Bulk-Chatladen vor Veröffentlichung behoben. Nutzer bestätigte Funktion.

## [1.7.3](https://github.com/Tortugagames/Packsmith/releases/tag/v1.7.3) – Chat Studio
Rundungen auf stabiler Basis, rechtsbündige Nachrichten, ausgerichtete Texttabellen, Kopier-Kontextmenü, Sprung ans Ende, Kompatibilitätsmodus. Nutzer fand Rundungen noch zu schwach.

## [1.7.2](https://github.com/Tortugagames/Packsmith/releases/tag/v1.7.2) – Recovery
Eigenständiges Recovery 1.0.0, dynamische Versionsliste, Reparatur/Downgrade/Upgrade, Offline-ZIP, Integritätsprüfung, Transaktionen/Rollback, eigene Startmenü-Verknüpfung. Interner Update-Handoff vereinheitlicht. Nutzer bestätigte erfolgreichen Einsatz.

## [1.7.1](https://github.com/Tortugagames/Packsmith/releases/tag/v1.7.1) – Startup Hotfix
Einzelne native Chat-Textfläche, letzte 16 Nachrichten zuerst, späterer Aufbau versteckter Karten, sicherer Start, Windows-Drop deaktiviert, temporär vereinfachte Rundungen. Nutzer bestätigte stabilen Start.

## [1.7.0](https://github.com/Tortugagames/Packsmith/releases/tag/v1.7.0) – Chat Experience
Fünf Themes, Live-Streaming, Stoppen mit Rücknahme neuer Vorschläge, Arbeitsfortschritt, Kopieren, Anhänge, Chat-Seitenleiste, Modellwahl und wachsender Composer. Bekannter Windows-Startfehler: nicht empfohlen.

## [1.6.1](https://github.com/Tortugagames/Packsmith/releases/tag/v1.6.1) – Antwort-Hotfix
SSE-Textfragmente und Ausgabeelemente zusammenführen, vollständige Toolcalls validieren, Diagnose für leere Antworten, unbrauchbare Dialogpaare nicht erneut senden. Nutzer bestätigte Funktion.

## [1.6.0](https://github.com/Tortugagames/Packsmith/releases/tag/v1.6.0) – Studio Refinement
Markdown-Chat, Tastaturbedienung, Modkarten/Mehrfachauswahl, Chatlöschung, automatische Versions-/Loader-Erkennung, reduzierter Workspace, erweiterte Wissensreferenzen.

## [1.5.1](https://github.com/Tortugagames/Packsmith/releases/tag/v1.5.1) – Online-Wissen
Optionale Websuche mit Plananbindung, Quellenanzeige, gruppierte sichere Änderungen und persistente Medienmetadaten.

## [1.5.0](https://github.com/Tortugagames/Packsmith/releases/tag/v1.5.0) – Review & Wissen
Änderungs-/Verlaufskarten, selektive Anwendung, Chat-Aktionsbuttons, Dokumentations- und Issue-Recherche, Modpack-Wissensquellen.

## [1.4.0](https://github.com/Tortugagames/Packsmith/releases/tag/v1.4.0) – ChatGPT-Plan
OAuth-Plananbindung, Entfernung alternativer kostenpflichtiger KI-API, lokale Anmeldung unabhängig vom Programmordner. Credit-Kontoeinstellungen beachten.

## [1.3.0](https://github.com/Tortugagames/Packsmith/releases/tag/v1.3.0) – Studio Interface
Ivory/Sand/Sage-Design, damals Forest-Alternative, Windows-Startmenü und verbesserte Instanz-/Kontofreigaben. Historische Version mit separater kostenpflichtiger KI-API.

## [1.2.0](https://github.com/Tortugagames/Packsmith/releases/tag/v1.2.0) – Foundation
Update-Sperre, Import-Selbsttest und Rollback; historischer Stand mit separater KI-API, lokaler Schlüssel-/Budgetverwaltung. Ältere Details im Release-Quellcode. Recovery startet Versionen vor 1.4.0 nicht.

## 1.8.3 – UI & Catalog polish (veröffentlicht)
- Konzeptchat ohne wiederholtes Popup, schlankerer Footer, getrennte Modauswahl/Prüfung, Katalogsuche mit optionalem CurseForge und Modlogos, erweiterte technische Plangrenze, Hauptbuttons mit Icons.

1.8.3: Windows 123 bestanden/2 übersprungen; Linux 122 bestanden/3 übersprungen (je 125 Tests); Publish erfolgreich, vier Assets bestätigt. [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47208086013) · [Release](https://github.com/Tortugagames/Packsmith/releases/tag/v1.8.3).

## 1.8.4 – Scroll & Card stability (veröffentlicht)
- Gemeinsamer Karten-Viewport mit nativer Clipping-Geometrie, Mausrad über untergeordneten Widgets und synchronisierter Scrollleiste; native gerundete Kartenfläche ohne Canvas pro Karte. GUI-Regression für Mausrad, Thumb-Kommandos, Resize, Theme-Wechsel, leere und neu befüllte Kartenliste. Stabile Version 1.8.4.

1.8.4: Windows 124 bestanden/2 übersprungen; Linux 123 bestanden/3 übersprungen (je 126 Tests). Neuer Scroll-Regressionstest auf beiden Plattformen erfolgreich; Publish erfolgreich, alle vier ZIP-/SHA-256-/Recovery-Assets hochgeladen. [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47210603856) · [Release](https://github.com/Tortugagames/Packsmith/releases/tag/v1.8.4). Reale visuelle Abnahme am Nutzer-PC bleibt offen.

## 1.8.5 – Render stability (veröffentlicht)
- Kartenansichten auf viewport-begrenzten Renderer ohne bewegte Kindfenster umgestellt; große Panel-Hintergründe nativ. GUI-Regression mit 600 Karten, Sichtbarkeits-/Item-Grenzen, Scrollbar, Rad, Aktionen, Kopieren, Fenstergrößen, Themes und Kompatibilitätsmodus. Keine behauptete FPS-Verbesserung ohne reale Messung.

1.8.5: Windows 124 bestanden/2 übersprungen (37,943 s), Linux 123 bestanden/3 übersprungen (12,251 s), je 126 Tests. Neuer 600-Karten-GUI-Test auf beiden Plattformen erfolgreich: weniger als 12 sichtbare Karten und weniger als 100 Zeichenobjekte im Testfenster, keine eingebetteten Fenster, Scrollbar/Mausrad, Resize, Themes, Aktions- und Kopiertests. Publish erfolgreich, alle vier ZIP-/SHA-256-/Recovery-Assets hochgeladen. [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47213777917) · [Release](https://github.com/Tortugagames/Packsmith/releases/tag/v1.8.5). Keine Aussage zur tatsächlichen Windows-Bildschirmdarstellung oder FPS am Nutzer-PC; visuelle Praxisabnahme offen.

## 1.8.6 – Keyless launcher integration (Kandidat, erster Schritt)
- Lokale CurseForge-Instanzen über Instances-Ordner erkennen, optional ausführbare Client-Datei wählen. Prism erhalten. Lokale PNGs in Modpackkarten (begrenzt auf 64 gefundene Bilder), sonst Platzhalter; farbige Launcher-Kennzeichnung rechts, keine neuen bewegten Kindfenster. Kein Schlüssel oder interner Client-Endpunkt erforderlich.
- Offizielle Websuche für einzelne Mods, Installation/Profilwahl im Client durch Nutzer, danach Aktualisieren oder autorisierter JAR-Import. Kein vollautomatischer Download oder Minecraft-Start über CurseForge. Launcher/Spiel vor lokalen Änderungen schließen; externe Content-Updates können Anpassungen überschreiben. Bestehende optionale direkte API unverändert. Lokale Bibliothek, GitHub-Resolver, automatische Installationswarteschlange und Manifest-Import bleiben offen.
- Regressionstests für lokale Metadaten, Bilder, Pfadschutz, Karten und Themes ergänzt. Keine Live-Client- oder Release-Bestätigung zum Zeitpunkt des Commits.

Release-Verifikation 1.8.6: Windows- und Linux-Testjobs sowie Publish erfolgreich für Commit cf0e15c14ef4e77852c87bf4d6a3c41efa93f5cc; alle vier ZIP-/SHA-256-/Recovery-Assets als uploaded bestätigt. [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47217202444) · [Release](https://github.com/Tortugagames/Packsmith/releases/tag/v1.8.6). Reale CurseForge-Client-Nutzung und Installation auf Nutzer-PC nicht bestätigt; weitere Quellintegration offen.

## 1.9.0 – Unified Mod Sources (Release-Kandidat)
- Nutzerfreigabe: automatische Quellenfolge ohne Rückfrage pro Fallback, kein eigener CurseForge-Key, möglichst keine zusätzlichen dauerhaften Moddateien. Einmalige Bestätigung für den neuen Installationsplan/Schreibvorgang bleibt; keine Änderungen an bestehenden Instanzen ohne Vorschau. Keine Umgehung von Zugriffsbeschränkungen, kein fremder Schlüssel. Lizenzen bleiben gesondert zu klären, kein Reupload.
- Lokale CurseForge-/Prism-Profile mit exakter Zielversion/Loader durchsuchen, Mod-ID/Name bzw. bekannte lokale CF-Projekt-ID exakt abgleichen; lokale Pflichtabhängigkeiten aus demselben Profil, SHA-256 und erneute Hashprüfung bei Erstellung. Keine JAR-Bibliothekskopie, keine persistente Download-Zwischenablage. Modrinth exakte Slug-/Namenssuche, GitHub-Fallback nur aus verknüpfter Originalquelle mit eindeutiger Versions-/Loader-Datei und veröffentlichtem SHA-256; JAR-Metadaten bei Installation prüfen. Keine automatische Ersetzung. Bei offenen Mods Entwurf behalten, Beschaffen und erneute Planprüfung. Automatische Zielauswahl primär über Modrinth, bei gemischten Quellen ggf. Zielversion explizit festlegen. Bekannte Grenzen: lokale Abhängigkeitsversionen und eingebettete Mods kein vollständiger Constraint-Solver; keine Garantie der Laufzeitkompatibilität.
- CurseForge-Erkennung über Instanzordner und typische Merkmale auch bei fehlenden/defekten Metadaten, begrenzte 16 MiB Metadaten, Manifest-Fallback. Lokale Bilder aus unterstützten Pfaden, PNG nativ, weitere Formate optional Pillow; originale Launcher-Logos weiterhin offen. Keine API-Aufrufe für neue Quellenauflösung.
- Experimenteller Manifest-Export aus explizitem offiziellem ZIP mit bestätigter Zielversion/Loader/IDs, kein automatisches Importieren. Offizieller Client muss bislang externe Installation bestätigen; erneute Planprüfung liest neu installierte Dateien, kein Hintergrundwatcher. Direkte automatische Einzelmod-Downloads im fremden Client nicht verfügbar; keine Behauptung vollständiger Automatisierung. Praktischer Client-Test und vollständige CI/Publish noch offen.

1.9.0-Kandidat, Nachprüfung: erster Linux-Testlauf 136 Tests, ein Fehler in GitHub-Dateinamensfilter (Versionsstring vor .jar). Filter auf Dateistamm korrigiert, Test unverändert. Ergänzt: CurseForge profileImage-Unterordner; Windows-Launcher-Icon aus lokal ausgewählter EXE via Win32 (Fallback Text, keine fremden Bilddateien gebündelt); nach ungeklärtem Plan automatische stat-basierte Überwachung verbundener Modordner bei expliziter Zielversion im Erstellen-Tab (Worker, keine permanenten Daten, erneute Prüfung nur bei Änderungen). Externe Installation weiterhin im offiziellen Client; keine vollautomatische Fremd-Client-Steuerung. Automatische Modrinth-Zielwahl mit anschließendem lokalen Vorrang, exakte Aliasauflösung und Abhängigkeitskonfliktprüfung. Neue Regression für Profilbild und Erkennung hinzugefügter Datei. Windows-Icon-Auslesen realer Clientdateien noch nicht praktisch bestätigt.

1.9.0 veröffentlicht: 137 Tests pro Plattform; Windows 135 bestanden/2 übersprungen (42.015 s), Linux 134 bestanden/3 übersprungen (12.445 s). Live-Katalogtest Create 1.20.1 Forge und kontrollierter 404 erfolgreich. [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47223199561) · [Release](https://github.com/Tortugagames/Packsmith/releases/tag/v1.9.0). Publish erfolgreich, alle vier ZIP-/SHA-256-/Recovery-Assets hochgeladen. Reale Client-Installation und Anzeige der lokalen Logos auf Nutzer-PC noch nicht geprüft.

## 1.9.1 – Sources handoff & deduplication (Kandidat)
- Identische lokale und Modrinth-Dateien über gemeinsame Hashes bzw. Hash des lokalen Originals zusammenführen; lokale Bytes verwenden, Katalogmetadaten für Konfliktprüfung behalten. Unterschiedliche Inhalte weiterhin blockieren. Automatische Zielauswahl bei fehlenden Katalogprojekten anhand geeigneter lokaler Profile und belegter Modrinth-Teilmenge; Ziel im offenen Entwurf festhalten. Externe Downloads erst nach zwei gleichen Stat-Snapshots erneut prüfen, bei 401/403/429 kein automatischer Netzwerk-Retry.
- Offizielle Prism-CLI --show für passendes bestehendes Downloadprofil und --import für ausdrücklich erzeugtes Manifest-ZIP. Kein automatischer Eingriff in fremde Profile, keine automatisch dauerhafte Zwischenbibliothek. Die Import-ZIP ist explizit vom Nutzer gewählt und enthält keine JARs. Fremdclient-Installation/Profilwahl weiterhin nicht automatisch steuerbar. GitHub nur verknüpfte Originalquelle; unbekannte Repo-Identität offen. Vollständige CI und reale Client-Abnahme ausstehend.

1.9.1 veröffentlicht und verifiziert: 140 Tests pro Plattform; Windows 138 bestanden/2 übersprungen (38.711 s), Linux 137 bestanden/3 übersprungen (11.994 s). Alle neun Tests in test_sources.py bestanden auf beiden Plattformen; zusätzlicher realer öffentlicher Modrinth-Katalogtest Create 1.20.1 Forge und kontrollierter HTTP 404 auf Linux erfolgreich. [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47224032121) · [Release](https://github.com/Tortugagames/Packsmith/releases/tag/v1.9.1) · [Code](https://github.com/Tortugagames/Packsmith/commit/81884fd472582fad1be8c37920ad7ee0a01e8c15). Publish erfolgreich, alle vier ZIP-/SHA-256-/Recovery-Assets hochgeladen. Die Programme wurden nicht auf dem Nutzer-PC installiert oder mit dem echten CurseForge-/Prism-Client in dieser Umgebung ausgeführt. Launcher-Handoff/Moddownloads in Regressionstests simuliert, lokale Dateierstellung und Tk-GUI-Tests real; externe Installationen mit Client-Interaktion und vollständige Minecraft-Kompatibilität bleiben offen. Kein weiterer automatischer Release für reine Dokumentation.

## 1.9.2 – Prism Download Bridge, sicherer erster Teil (Kandidat)
- Multi-Loader-Deskriptoren unabhängig lesen, zielbezogene IDs/Pflichtabhängigkeiten, beschädigte Zieldeskriptoren und tatsächlich inkompatible Loader weiter blockieren. Inventar-Cache Schema 2 (alte Cache-Daten werden neu gelesen, keine Nutzerdatenmigration). Lokale Quellen, Diagnose und Installation verwenden gemeinsame Prüfung. Rhino-Fehler strukturell reproduziert; echte JAR noch nicht getestet.
- Teilplan bei offenen Mods, sofern keine Netzsperre/Katalogkonflikte. Nach einmaliger Zustimmung eine neue Zielinstanz mit bereits geprüften Dateien und kleiner persistenter Bridge-Auftragsdatei; kein zusätzliches Downloadprofil oder JAR-Cache. Offene Instanz in Karten sichtbar, Packsmith-Start gesperrt. Wiederaufnahme nach Neustart über Karte; normales Prism-Instanzfenster via --show. Nutzer prüft CurseForge-Projekt/Version im normalen Prism-Moddownload-Dialog vor Download. Keine vollautomatische GUI-Steuerung oder Online-Verfügbarkeitsbehauptung.
- Abschlussprüfung liest nur lokale Ziel-JARs und Prism-eigene Packwiz-Metadaten (https://github.com/PrismLauncher/PrismLauncher/blob/develop/launcher/modplatform/packwiz/Packwiz.cpp): CF-Projekt-/Datei-ID, Zielversion, Loader, Hash, exakter Slug/Name bzw. ID. Geplante Originaldateien werden erneut gehasht, doppelte IDs und defekte Dateien blockieren. Mehrdeutige/fehlende Metadaten bleiben offen. Abhängigkeitswarnungen sind kein vollständiger Constraint-Solver. Marker nach erfolgreicher Prüfung und Bestätigung entfernen. Keine automatische Spielausführung. Vor Abschluss Prism-Downloads beenden.
- Offen: automatische Prism-Suche/Accessibility-Steuerung, tatsächliche Online-Vorprüfung ohne Nutzer, Manifest-Batch-Import in dieselbe Zielinstanz (Prism --import legt neue Instanz an), echte Client-Abnahme. Kein fremder Key, kein Scraping oder CDN-Umgehung. Regressionstests neu; CI/Veröffentlichung noch nicht bestätigt.

1.9.2-Kandidat: erster Linux-Lauf 144 Tests, 1 Fehler wegen bewusst geänderter Inventar-Cache-Schemaversion (Test erwartete noch 1). Erwartung auf Schema 2 aktualisiert und echte Schema-1-Migration zusätzlich geprüft, keine Abschwächung der Cache-Tests. Weitere Tests für Bridge-UI in allen Themes, verweigerte Bestätigung und Original-Rhino-Datei aus offiziellem Modrinth-Release mit SHA-512 hinzugefügt (Live-Test im Linux-CI). Netzsperren vor weiteren Katalogabfragen berücksichtigen; externe Dateien ohne Mod-ID nicht als bestätigten Treffer akzeptieren. Neue CI ausstehend.

Release-Verifikation 1.9.2 (2026-12-04): Windows und Linux jeweils 146 Tests, 143 bestanden/3 übersprungen (39.920 s bzw. 12.508 s reine Tests). Bridge-GUI-Test auf beiden Plattformen erfolgreich. Echter Rhino-Download im Linux-CI per SHA-512 bestätigt: Deskriptoren Fabric, NeoForge, Forge ohne Parserfehler; NeoForge-Instanzerstellung im Regressionstest erfolgreich. CI-Blockaden durch korrigierte Testsimulation und begrenzte Linux-Paketinstallation behoben; 10-Minuten-Timeout bleibt. Publish erfolgreich, alle vier ZIP-/SHA-256-/Recovery-Assets hochgeladen. [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47232777103) · [Release](https://github.com/Tortugagames/Packsmith/releases/tag/v1.9.2). Offene Kernanforderung: vollautomatische CurseForge-Verfügbarkeitsprüfung und Prism-Downloadsteuerung vor Installation; bisher manueller Launcher-Dialog und lokale Nachprüfung. Echte Prism-Client-Abnahme auf Nutzer-PC weiterhin offen. Kein Software-Release durch diesen Dokumentationscommit.

## 1.9.3 – Dependency repair & concept UI (Kandidat)
- Nutzerfreigabe: gemeinsame JAR-Pflichtabhängigkeitsprüfung für alle Quellen, rekursive automatische Nachbeschaffung, Reparatur mit Logs, Vorschau/Backup und Teststart. `dependencies.py` liest zielbezogene Deskriptoren, begrenzte deklarierte eingebettete JARs und Alias-IDs; prüft einfache Maven-Intervalle und numerische Fabric-Vergleiche, komplexe Versionsregeln bleiben Hinweise, kein vollständiger Loader-Solver. Fehlende Pflichtabhängigkeiten und bestätigte Versionskonflikte blockieren Fertigstellung; offene Bridge kann fehlende Abhängigkeiten enthalten. Kein automatischer Austausch vorhandener Mods. Neue Instanz wird nur nach vollständigem normalen Plan bereitgestellt; externe Beschaffung weiterhin über den manuellen Prism-Dialog. Reparatur für erkannte Prism-/CurseForge-Instanzen liest lokale Logs und JARs, beschafft fehlende Mods über bestehende Quellen, schreibt ausschließlich nach Bestätigung mit Workspace-Backup. Fehlende Abhängigkeiten werden aus JARs abgeleitet, Logs sind Diagnosehinweise. Keine dauerhafte Downloadbibliothek. Laufzeitkompatibilität und komplexe Versionsregeln nicht garantiert.
- Launcher-Verbindungsbuttons nach Einstellungen → Launcher verschoben. Erstellen: Versions-/Loader-/Projekt-ID-Eingabefelder und Umschalter entfernt; nur Zielzusammenfassung. Erste Konzeptantwort liefert Minecraft und Loader, späterer Chat behält Ziel bei; Loader-Version wird vom geprüften Plan ermittelt; alte Entwürfe bleiben lesbar. Manifest verwendet intern gespeichertes geprüftes Ziel, bekannte IDs und offiziellen Export. Keine neuen KI-Aufrufe oder Kostenpfade.
- Regressionstests für fehlende/transitive GuideME/Glodium-Abhängigkeiten, Versionskonflikte und Reparatur/Rollback hinzugefügt. CI und reale Client-Abnahme noch offen.

1.9.3-Kandidat, weitere Prüfung: explizite Zielversion/Loader auch bei unvollständiger KI-Antwort einzeln erhalten; Manifestexport nur bei aktuell geprüftem Zielplan. Minecraft-Versionsbedingungen aus JARs für unterstützte Versionssyntax kontrollieren, Java-/Loader-Laufzeitbedingungen weiterhin Launcher-Prüfung. Neuer Linux-Live-Test für offizielle AE2-Version 19.2.4 (https://modrinth.com/mod/ae2/version/T1yX86cQ), SHA-512 und tatsächliche GuideME-Pflichtabhängigkeit. CI noch nicht bestätigt.

1.9.3 CI erster Kandidat: Windows und Linux erreichten 149 Tests, jeweils 1 Fehler und 3 übersprungen; neue Abhängigkeits-/Reparaturtests bestanden. Der bestehende Studio-GUI-Test erwartete exakt zwei Einstellungs-Untertabs; nach der ausdrücklich gewünschten Launcher-Verschiebung sind es drei. Erwartung auf den neuen exakten Tab-Satz aktualisiert, keine Testfunktion entfernt. [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47238108031). Neuer kompletter Lauf erforderlich.

1.9.3 CI-Diagnose (Lauf 47239026087, 2026-12-04): Windows 154 Tests, 150 bestanden, 4 übersprungen (36.375 s); neuer Launcher-Tab und Dependency-/Reparaturtests erfolgreich. Linux erreichte die Tests nicht: fehlendes Tkinter auf Runner, Azure-HTTP-Ubuntu-Mirror antwortet nicht zuverlässig; Paketinstallation nach 4 Minuten abgebrochen, Publish übersprungen. Korrektur: ausschließlich offizielle signierte Ubuntu-HTTPS-Archive über temporäre APT-Quellenliste für den Setup-Schritt; keine Azure-Mirrorliste/zusätzlichen Paketquellen, keine Übersetzungsindizes, begrenzte Netzwerkwartezeit, Fehler bei unvollständigem Update, minimal notwendige Pakete und expliziter Tk/Xvfb-Funktionstest. 10-Minuten-Joblimit und alle bestehenden Release-Tests unverändert. [Fehlgeschlagener Lauf](https://github.com/Tortugagames/Packsmith/actions/runs/47239026087). Korrektur noch nicht durch neue CI bestätigt.

1.9.3 CI-Diagnose (Lauf 47240522327): Windows erneut 150 bestanden/4 übersprungen (40.903 s). Linux-Setup scheitert sofort wegen falsch eingerücktem Here-Document in der vorherigen Workflow-Korrektur (`wanted APT`, `unexpected end of file`). Keine Linux-Tests ausgeführt. Ersetzt durch printf mit expliziten Paketquellen; Tk-/Xvfb-Funktionstest läuft nun unabhängig davon, ob Pakete installiert werden mussten. Korrigierter Shell-Block lokal mit bash -n erfolgreich auf Syntax geprüft (keine echte APT-Installation). Testpflicht, signierte HTTPS-Paketquellen und Zeitlimits bleiben unverändert. [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47240522327). Neue vollständige CI und Publish noch ausstehend.

1.9.3 CI: korrigierten Linux-Setup-Block aus YAML in tests/ci/setup-linux.sh ausgelagert, um Einrückungsfehler auszuschließen. Exakter Git-Blob lokal mit bash -n und realem Tk-8.6/Xvfb-Fenstertest auf bereits eingerichteter Linux-Umgebung erfolgreich geprüft; Netzwerk-/APT-Installationszweig nicht lokal ausgeführt. CI prüft Shell-Syntax vor Ausführung. 10-Minuten-Joblimit, 4-Minuten-Setup-Limit, signierte HTTPS-Paketquellen, Windows/Linux-Testumfang und Publish-Gate unverändert. Neue Release-Pipeline erforderlich; kein bestätigter Release zum Commitzeitpunkt.

1.9.3 CI-Diagnose (Lauf 47241098504): Linux-Setup erfolgreich, 154 Tests in 12.925 s, 150 bestanden, 3 übersprungen, 1 Fehler. Windows 150 bestanden/4 übersprungen (39.921 s). Echter AE2-Live-Test schlug fehl: `guideme` fehlte in gelesenen Abhängigkeiten. Upstream AE2 19.2.4 verwendet `type="REQUIRED"` (siehe https://github.com/AppliedEnergistics/Applied-Energistics-2/blob/neoforge/v19.2.4/src/main/neoforge.mods.toml); beide Packsmith-Parser verglichen case-sensitiv mit `required`. Gemeinsame normalisierte Typprüfung ergänzt, Forge mandatory und optionale Typen differenziert, Cache-Schema 3 erzwingt Neuanalyse alter Metadaten. Neuer Regressionstest für Groß-/Klein-/Mischschreibung und client/server/optional; echter AE2-Test bleibt unverändert verpflichtend und prüft zusätzlich den Inventarparser. [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47241098504). Neuer vollständiger Lauf und Publish erforderlich.

1.9.3 CI-Zeitlimit auf Nutzerwunsch: 3 Minuten je Plattformjob, 2 Minuten Linux-Setup; kein Überspringen von Tests. Der letzte vollständige Linux-Testlauf benötigte ca. 26 s Setup und 12.925 s Tests, Windows 39.921 s reine Tests. Damit ist das Limit bei normalen Bedingungen plausibel, aber Netzwerk-/Runner-Verzögerungen bleiben möglich. Warteschlangenzeit ist nicht Bestandteil des Joblimits. Publish prüft zusätzlich, dass der getestete Commit noch main-HEAD ist, um verspätete alte Kandidaten nicht zu veröffentlichen. Neuer Testlauf erforderlich; Release weiterhin 1.9.2.
