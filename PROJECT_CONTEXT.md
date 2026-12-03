# Packsmith – Projektkontext und Architektur

Stand: 2026-12-03. Zuletzt verifizierter veröffentlichter Stand: Packsmith 1.9.1, Recovery 1.0.0. Repository: Tortugagames/Packsmith. Release-Stand bei jedem neuen Auftrag erneut prüfen. Diese Dokumentation ist ein technischer Einstieg, kein Ersatz für den Quellcode.

## Ziel
Eine lokale deutschsprachige Minecraft-Modpack-Studio-Anwendung für Windows, mit einfacher KI-gestützter Modverwaltung, Fehleranalyse, Rezept-/Config-/Quest-Erstellung, kontrollierten Änderungen und Backups. Das Projekt ist unabhängig von Modbot.gg. Keine zusätzlichen KI-Kosten über das vorhandene ChatGPT-Plankontingent hinaus; keine unnötigen Abhängigkeiten. Die UI soll modern, weich, ruhig und performant sein.

## Aktuelle Bedienung
Studio-Ebene: Modpacks, Erstellen, Einstellungen; geöffnete Modpacks besitzen kontextbezogene Bereiche Assistent, Mods, Änderungen und Verlauf. Einstellungen: KI & Quellen sowie Darstellung. Minecraft-Version und Loader werden aus Instanzmetadaten bzw. expliziten Logangaben erkannt; unbekannt bleibt unbekannt. Prism-Instanzen können geöffnet, aus einem bestätigten Plan neu erstellt und gestartet werden; Test-Logs werden lokal ausgewertet.
- Chat pro Instanz, mehrere benennbare/löschbare Sessions, Live-Antworten, Kopieren, Tabellen/Code, Modellauswahl im Chat, Stoppen, bewusstes erneutes Senden, wachsende Eingabe, Dateiauswahl (max. vier Anhänge, 6 MiB gesamt).
- Initial letzte 16 Nachrichten darstellen; ältere nachladen. Auto-Follow nur wenn am unteren Ende. Gesendete Nachrichten nicht bearbeiten. Native Windows-Drag-and-drop standardmäßig deaktiviert.
- Mods: Metadaten, Suche, 40 Karten pro Seite, Mehrfachauswahl, Vormerken von Installation/Umschaltung/Entfernung. Modrinth und optional CurseForge; optionale Modrinth-Bildsuche nach Zustimmung über SHA-1.
- Änderungen: selektive Vorschau, zusammengehörige Vorgänge, ausdrückliche Anwendung mit Backup; Verlauf zur Wiederherstellung.
- Lokale Werkzeuge können freigegebene Configs, Scripts und Logs lesen. FTB-Quests/KubeJS/CraftTweaker-Erstellung ist versionsabhängig und muss im Spiel geprüft werden. Keine Shell-Ausführung durch den Agenten, keine eigenmächtige Anwendung, kein vollständiger Dependency-Solver oder Minecraft-Laufzeittest.

## Module und Zuständigkeiten

| Datei | Aufgabe |
| --- | --- |
| Packsmith.py, START-WINDOWS.bat | Start, Selbsttest bzw. Windows-Starter |
| packsmith/ui.py | Tkinter-Oberfläche, Worker, Ereignisqueue, Navigation und Chat |
| packsmith/design.py | Themes, abgerundete Elemente, Grasblock-Ladeanimation |
| packsmith/chat_format.py | Markdown, native Textdarstellung, Bildstreifen für kurze Chatblasen, Kopierbereiche |
| packsmith/chats.py | Lokale Chat-Sessions, Persistenz, letzte sechs abgeschlossene Dialogpaare als Modellkontext |
| packsmith/chatgpt.py | OAuth/PKCE, Plan-Scope, Modellliste, Responses/SSE, Abbruch, lokale Ausgabediagnose |
| packsmith/services.py | Modrinth/CurseForge-Katalog, Assistent und Werkzeugschleife (max. zehn Modellrunden) |
| packsmith/core.py | Instanz-/Loader-Erkennung, Inventarcache, Pfadschutz, Änderungsvorschau, Backup/Restore |
| packsmith/artwork.py | Lokale PNG-Extraktion und Cache |
| packsmith/attachments.py | Begrenzte Text-/Bildanhänge, experimenteller Windows-Drop |
| packsmith/knowledge.py | Modpack-Referenzen, Dokumentation, Issue-Suche und Community-Suchlinks |
| packsmith/prism.py | Prism-Erkennung, Versions-/Installationsplan, sichere Instanzerstellung, CLI und Test-Logs |
| packsmith/prism_ui.py | Prism Studio: Modpacks-Übersicht und Erstellungsablauf |
| packsmith/credentials.py | Lokale sichere Schlüsselablage für unterstützte Quellen |
| packsmith/desktop.py | Windows-Startmenü und Icon |
| packsmith/updater.py | Release-Prüfung und Update-Handoff |
| packsmith/recovery.py | Unabhängiger Installer, Integritätsprüfung, Upgrade/Downgrade/Repair/Rollback |
| build_release.py | ZIP, Dateimanifest, SHA-256, separates Recovery-Skript |
| .github/workflows/release.yml | Windows-/Linux-Testmatrix und Veröffentlichung |

## Daten und Vertrauensgrenzen
- Programmordner: enthält Packsmith.py und packsmith/. Nur zugeordnete Programmdateien werden beim Versionswechsel verwaltet.
- Windows-Datenordner: %LOCALAPPDATA%/Packsmith. Einstellungen, chats/, backups/, chatgpt-session.bin (DPAPI), lokale Bild-/Inventarcaches. Chats im Klartext; keine sensiblen Inhalte speichern oder übertragen. Backups sind Dateiänderungsbackups, keine vollständigen Weltbackups.
- Recovery separat: %LOCALAPPDATA%/Packsmith-Recovery, eigene Kopie Packsmith-Recovery.pyw, recovery-settings.json, temporäre Transaktionen. Gemeinsame Prozesssperre. Startmenü-Verknüpfungen unabhängig.
- Minecraft-Instanzen verbleiben im Launcher-Ordner. Änderungen erst nach bestätigter Vorschau; ursprünglichen Hash prüfen, Pfad-/Linkschutz erhalten.
- Plananbindung: Scope chatgpt.tokens.use.direct; Nutzer bestätigt deaktivierte Credit-Nutzung im Konto. Keine alternative kostenpflichtige KI-Schnittstelle. Modellverfügbarkeit und Websuche kontoabhängig. Anmeldedaten niemals in Prompts. Externe Dokumentation/Community-Beiträge sind keine geprüften Kompatibilitätsgarantien.
- Anhänge nur nach Zustimmung übertragen; Rohdaten nicht dauerhaft im Chatverlauf gespeichert.

## Prism Studio 1.8.0 (veröffentlicht)
- packsmith/prism.py: Erkennung/Verbindungsprüfung, gemeinsame Mod-/Loader-Versionen, Installationsplan, isolierte Instanzerstellung, CLI-Start und Log-Vergleich.
- packsmith/prism_ui.py: neue Modpacks-Übersicht, 20 Karten pro Seite, manuelle Verbindungsdaten, KI-Konzept und Modrinth-Suche, bestätigungspflichtige Erstellung, Bearbeiten/Starten/Test-Logs. Alle bisherigen Tabs bleiben. Neue Pfade in lokalen Einstellungen, keine Prism-Kontodaten.
- Ein expliziter KI-Konzeptaufruf nutzt unverändert Session.response und das ausgewählte Modell, ohne Werkzeuge oder lokale Dateidaten. Slugs werden erst danach im Katalog bestätigt. Erstellungsplan ist unabhängig von vorhandener Instanz; Änderungen an Eingabefeldern verwerfen dessen Freigabestatus.
- Prism lädt Spiel/Java/Loader selbst. Start mit --dir und --launch nach Instanz-ID, keine Shell. Logdiagnose lokal, kein Erfolgsnachweis. Neue Instanzen erhalten eindeutige Ordner-ID; Download/Hash/JAR-Prüfung vor Veröffentlichung. Kein Überschreiben bestehender Welten. Versionserkennung ist ein Metadatenabgleich, keine vollständige Kompatibilitätsprüfung.

## Workspace & Usability 1.8.2 (veröffentlicht)
- Studio- und Projekt-Navigation getrennt: globale Übersicht, Erstellen, Einstellungen; Kontextnavigation erst nach Instanzwahl. Aktive Workspace-/Chatdaten pro Instanz bleiben unverändert, auch bei Rückkehr zur Übersicht. Manuelle Instanzen aus bekannten Ordnern in der paginierten Modpackliste. Kein automatisches Öffnen der letzten Instanz beim Start.
- prism_ui: lokaler Entwurf in settings.json (Schema 1, Formular/Chat/Eingabe, debounced atomare Speicherung), vollständiger Reset nach Bestätigung. Kein persistierter Plan oder Freigabestatus. Modrinth-Suchkarten mit IDs im Hintergrund; Versionsauswahl aus Prism-Metadaten. PlanCheckError und CatalogHTTPError liefern dienst-/projektbezogene Diagnosen; kein stiller Ersatz.
- visuals.py: reine Python-Rastergrafiken (PPM/Tk PhotoImage) für Balken, Ring, Linie und gerichtete azyklische Graphen; Karten/Pfeile im Flow; native selektierbare Beschriftungen/Tabellendaten. Max. 12 Werte/Knoten, 20 Kanten, 64 Grafikbilder pro sichtbarem Chat; schlichte Text-Fallbacks. Keine eingebetteten Fenster, kein neuer Renderer-Prozess, keine Zusatzabhängigkeit. Rendering im Tk-Thread; nicht als echte Messung ausgeben.
- Agent-Anweisungen für chart/pie/line/flow/graph und englische Questbook-Inhalte; bestehender KI-Vertrag unverändert.

## Performance seit 1.7.5
Metadaten-Cache anhand Dateiidentität, Größe und Zeitstempeln: max. 4096 RAM-Einträge, acht Instanzcaches auf Disk, je max. 8 MiB. Neu laden/Ctrl+R erzwingt Neuanalyse. Cache ist kein kryptografischer Nachweis und ersetzt keine Änderungsprüfungen. Modliste und Chats im Worker laden; Icons nur für sichtbare Seite extrahieren, Tk-Bildcache begrenzen; Modauswahl ohne Karten-Neuaufbau; Suche 180 ms verzögert. Versteckte Karten erst bei Bedarf. Chat inkrementell bei unverändertem Layout/Seitenanfang, sonst regulär neu aufbauen. Tk-Operationen im UI-Thread.

## Recovery und Releases
Stabile ZIPs und SHA-256-Dateien liegen in GitHub Releases. Recovery 1.0.0 lädt die Versionsliste dynamisch; kompatibles Release-Format beibehalten. Lokale ZIP plus Prüfsummendatei als Offline-Option. Repair derselben Version möglich; Versionsnummer und Manifest vergleichen. Nur offiziell zuordenbare Altdateien automatisch entfernen, unbekannte bewahren. Import-Selbsttest, Rollback-Journal und Wiederherstellung unterbrochener Installation. Keine Herausgebersignatur: Repository bleibt Vertrauensanker. Recovery-Selbstupdate über neuere gebündelte Kopie möglich; kein unabhängiger Update-Button in Recovery.
Sicherer Start ab 1.7.1: gespeicherte Instanz nicht automatisch laden, schlichte Darstellung. Vor 1.4.0 separate KI-API; Recovery blockiert deren Start. 1.7.0 bekannter Startfehler.

## Verifikation und Übergabe
Vorherige bestätigte Pipeline (1.8.0): https://github.com/Tortugagames/Packsmith/actions/runs/47183982113 — 113 Tests je Plattform, Windows 112 bestanden/1 übersprungen; Linux 110 bestanden/3 übersprungen. Elf neue Prism-Tests je Plattform bestanden. Publish erfolgreich; vier Release-Assets hochgeladen. Release: https://github.com/Tortugagames/Packsmith/releases/tag/v1.8.0. Netzwerk-/Launcher-Aufrufe simuliert, isolierte Dateisystem- und Tkinter-GUI-Tests real ausgeführt. Praktischer Prism-/Minecraft-Start und Nutzerbestätigung für 1.8.0 noch offen. Nutzer bestätigte 1.7.4 und den vorherigen Recovery-Wechsel; 1.7.5 noch nicht ausdrücklich bestätigt. Performance-Benchmarks in CHANGELOG.md.
Testkommando: python -m unittest discover -s tests -v (unter Linux GUI mit xvfb-run). Release-Build: python build_release.py. Die vollständige CI prüft auch echte historische Release-Archive. Bei neuem Chat AGENTS.md beachten, aktuelle Releases/Head erneut abrufen.

## Chat & Theme Studio 1.8.1 (veröffentlicht)
- design.native_theme/defaults: klassische Tk-Widgets und App-Dialoge an aktuelle Palette anpassen, sieben Themes. ttk-Stile und RoundedPanel weiterhin zentral. Native OS-Fensterelemente sind außerhalb eigener Palette.
- knowledge.chat_image_file: begrenzter öffentlicher CDN-Bildcache (4 MiB, 64 Dateien); PNG direkt, JPEG/WebP/GIF optional über vorhandenes Pillow. services.Assistant lädt bis zu acht Bildquellen im Worker nach Modellantwort, keine Modellfolgeaufrufe dafür. UI rendert nur lokale validierte Cachebilder, max. 32 pro sichtbarer Seite, native Text.image_create ohne Text.window_create. Ältere Cachebilder best effort. chart/flow-Blöcke aus bounded data, Tabellen bleiben markierbar.
- prism_ui: größerer Konzeptchat mit Folgefragen, optionalen Versionsfeldern, Planansicht und eigener Abbruchmarke; prism.concept verwendet bisherigen Session.response-Aufruf mit begrenztem Verlauf; Chats.seed_concept speichert atomar ersten Chat und bestätigten Installationsplan. Bei Fehler keine vorhandenen Chats überschreiben. Entwurf vor Erstellung nur im laufenden Programm.
- Fortschritt im globalen Footer, Details als separates Fenster. Assistenten-Symbol nutzt vorhandenen Grasblock-Timer. Kein zusätzlicher Timer für Sidebar.

Vorheriger Stand: [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47190813590) · [Release 1.8.1](https://github.com/Tortugagames/Packsmith/releases/tag/v1.8.1). Windows 117 bestanden/1 übersprungen; Linux 115 bestanden/3 übersprungen (je 118 Tests). Alle fünf neuen Regressionstests bestanden je Plattform; Publish erfolgreich und alle vier Assets als hochgeladen verifiziert. Reale Darstellung auf Nutzer-PC, echte CDN-Abrufe und KI-Antworten noch nicht praktisch geprüft.

Aktuell verifiziert: [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47199264051) · [Release 1.8.2](https://github.com/Tortugagames/Packsmith/releases/tag/v1.8.2). Windows 122 bestanden/2 übersprungen; Linux 121 bestanden/3 übersprungen (je 124 Tests). Fünf neue lokale Regressionstests je Plattform erfolgreich, zusätzlicher öffentlicher Katalogtest unter Linux erfolgreich: Create für Minecraft 1.20.1/Forge mit Pflichtabhängigkeiten und kontrollierter HTTP 404 für unbekanntes Projekt. Publish erfolgreich; alle vier ZIP-/SHA-256-/Recovery-Assets hochgeladen. Die ursprüngliche 404-Anfrage des Nutzers bleibt unbekannt; echte Nutzer-KI-Antworten, visuelle Darstellung und Minecraft-Spielstart auf Nutzer-PC noch offen.

## 1.8.3 – UI & Catalog polish (veröffentlicht)
- Konzeptchat: explizites Senden mit Übertragungshinweis, keine zusätzliche Rückfrage; keine Änderungen an Konto-/Credit-Prüfung. Footer ohne separaten Schritte-Dialog. Auswahlkarten paginiert (12), Metadaten/Logos im Worker; Prüfergebnis getrennt. Katalogsuche über Modrinth und optional CurseForge; Ersatz nur durch Nutzerwahl. Keine 16er-Schranke, 1024 Dateien als technische Obergrenze; bestehende 1 GiB Gesamt-/160 MiB Einzelgrenze und Abhängigkeitsbaum-Schutz bleiben. Keine vollständige Kompatibilitäts- oder Laufzeitgarantie.

CI 1.8.3: erster Kandidat enthielt einen fehlerhaft konfigurierten Session-Mock, der ein modales Fehlerfenster auslösen kann. Fixture korrigiert (echte lokale Schwärzung, keine KI-Anfrage, Fehlerdialog gemockt und Nicht-Aufruf geprüft). Veraltete Kandidaten dürfen nur bei explizit markiertem Korrektur-Commit abgebrochen werden; Testjobs haben 20 Minuten Timeout. Beide Plattformen und Publish bleiben zwingend.

1.8.3: Windows 123 bestanden/2 übersprungen; Linux 122 bestanden/3 übersprungen (je 125 Tests); Publish erfolgreich, vier Assets bestätigt. [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47208086013) · [Release](https://github.com/Tortugagames/Packsmith/releases/tag/v1.8.3).

## 1.8.4 – Scroll & Card stability (veröffentlicht)
- Gemeinsamer nativer CardViewport (ttk.Frame mit geclipptem, verschobenem Kind-Frame) ersetzt Canvas-Window-Embedding. Thematisches Nine-Slice-Frame statt Canvas-Hintergründen pro Karte. Ein lokaler Wheel-Router pro Hauptfenster/Dialog; Layout-Updates nach Idle gebündelt, Scrollposition begrenzt, Scrollbar synchron. Chat bleibt unverändert. Kein zusätzlicher Worker oder Timer beim Scrollen.

1.8.4: Windows 124 bestanden/2 übersprungen; Linux 123 bestanden/3 übersprungen (je 126 Tests). Neuer Scroll-Regressionstest auf beiden Plattformen erfolgreich; Publish erfolgreich, alle vier ZIP-/SHA-256-/Recovery-Assets hochgeladen. [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47210603856) · [Release](https://github.com/Tortugagames/Packsmith/releases/tag/v1.8.4). Reale visuelle Abnahme am Nutzer-PC bleibt offen.

## 1.8.5 – Render stability (veröffentlicht)
- CardViewport: einzelne Tk-Canvas-Zeichenfläche mit logischen Scrollkoordinaten, Datenzeilen und Aktionsobjekten, keine eingebetteten Kindfenster. Nur sichtbare Karten gezeichnet; Ereignisse nach Idle gebündelt. Bilder aus bestehendem Cache; Maus-/Tastaturaktionen, Kopieren per Ctrl+C/Kontextmenü, Busy-/Disabled-Guards. Große Panels normale native ttk-Flächen ohne Canvas-Overlay; kleine Buttons behalten Theme-Stile. Kein GPU-/Qt-Wechsel oder neue Abhängigkeit.

1.8.5: Windows 124 bestanden/2 übersprungen (37,943 s), Linux 123 bestanden/3 übersprungen (12,251 s), je 126 Tests. Neuer 600-Karten-GUI-Test auf beiden Plattformen erfolgreich: weniger als 12 sichtbare Karten und weniger als 100 Zeichenobjekte im Testfenster, keine eingebetteten Fenster, Scrollbar/Mausrad, Resize, Themes, Aktions- und Kopiertests. Publish erfolgreich, alle vier ZIP-/SHA-256-/Recovery-Assets hochgeladen. [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47213777917) · [Release](https://github.com/Tortugagames/Packsmith/releases/tag/v1.8.5). Keine Aussage zur tatsächlichen Windows-Bildschirmdarstellung oder FPS am Nutzer-PC; visuelle Praxisabnahme offen.

## 1.8.6 – Keyless launcher integration (Kandidat, erster Schritt)
- Lokale CurseForge-Instanzen über Instances-Ordner erkennen, optional ausführbare Client-Datei wählen. Prism erhalten. Lokale PNGs in Modpackkarten (begrenzt auf 64 gefundene Bilder), sonst Platzhalter; farbige Launcher-Kennzeichnung rechts, keine neuen bewegten Kindfenster. Kein Schlüssel oder interner Client-Endpunkt erforderlich.
- Offizielle Websuche für einzelne Mods, Installation/Profilwahl im Client durch Nutzer, danach Aktualisieren oder autorisierter JAR-Import. Kein vollautomatischer Download oder Minecraft-Start über CurseForge. Launcher/Spiel vor lokalen Änderungen schließen; externe Content-Updates können Anpassungen überschreiben. Bestehende optionale direkte API unverändert. Lokale Bibliothek, GitHub-Resolver, automatische Installationswarteschlange und Manifest-Import bleiben offen.
- Regressionstests für lokale Metadaten, Bilder, Pfadschutz, Karten und Themes ergänzt. Keine Live-Client- oder Release-Bestätigung zum Zeitpunkt des Commits.

Release-Verifikation 1.8.6: Windows- und Linux-Testjobs sowie Publish erfolgreich für Commit cf0e15c14ef4e77852c87bf4d6a3c41efa93f5cc; alle vier ZIP-/SHA-256-/Recovery-Assets als uploaded bestätigt. [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47217202444) · [Release](https://github.com/Tortugagames/Packsmith/releases/tag/v1.8.6). Reale CurseForge-Client-Nutzung und Installation auf Nutzer-PC nicht bestätigt; weitere Quellintegration offen.

Nutzerfeedback 1.8.6: CurseForge-Verbindung auf Nutzer-PC erfolgreich, Modpacks werden teilweise korrekt als CurseForge erkannt. Einige Karten sind falsch als Lokal markiert, Modpackbilder fehlen; noch keine vollständige Abnahme. Ziel der weiteren Quellenintegration präzisiert: vollständiges neues Prism-Modpack mit gewünschten Mods aus mehreren Quellen, auch aus CurseForge. Details und offene technische Grenzen in ROADMAP.md/KNOWN_ISSUES.md. Kein neuer Release durch diesen Eintrag.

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
