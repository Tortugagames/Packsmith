# Packsmith – Designsystem

Stand 2026-12-03, Soft Studio 1.7.4 + Performance 1.7.5. Quelle für exakte Tokens: packsmith/design.py.

## Gestaltungsprinzip
Modernes, ruhiges Minecraft-Studio statt klassischer kantiger Windows-Utility. Ivory/Sand als Standard, Sage für Hover/aktive Navigation. Dezente visuelle Ebenen, gut lesbare Schrift, kompakte Bedienelemente, wenig unnötiger Erklärungstext. Funktion und Startstabilität vor dekorativen Effekten.

| Theme | Hintergrund | Panel | Text | Sekundärtext | Akzent | Auswahl/Hover | Rand | Akzenttext |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ivory | #e9dfce | #fcf9f1 | #202b24 | #465146 | #d3b88f | #c0d0b1 | #cbbda6 | #26392b |
| Midnight | #1c222c | #272f3b | #edf1f7 | #bdc8d8 | #a7bce0 | #435673 | #455268 | #172333 |
| Clay | #eaddd4 | #fff5ed | #392a29 | #69534e | #d7a38c | #e9c2ad | #ceb4a7 | #382923 |
| Glacier | #dce7eb | #f6fbfd | #233842 | #4d6571 | #a3c4d2 | #bdd9e4 | #adc1ca | #20353d |
| Lavender | #e5deed | #faf7fd | #352e43 | #62566f | #c3addc | #d7c8e8 | #c6b8d2 | #30253e |
| Obsidian | #161419 | #211e27 | #eeeaf2 | #c0b7cd | #c1a8ef | #493b60 | #51485e | #22182f |
| Deep Ocean | #10232a | #19343d | #e3f4f3 | #a9c8ce | #80d1c6 | #305961 | #3b616a | #102e34 |

Forest wurde auf Wunsch entfernt und migriert zu Midnight. Schriftart, Größe und Stärke bleiben einstellbar; Windows-Standard Segoe UI. Keine fest verdrahteten hellen Farben in dunklen Themes.

## Rundungen und Interaktion
- Buttons 12 px; Chat und Composer 26 px; Navigation 20 px; Modpack-Leiste 18 px; Arbeitsstatus 18 px; Mod-/Änderungs-/Verlaufskarten zurückhaltende 8 px.
- Native Tk/ttk mit kleinen Nine-Slice-Buttonbildern, Canvas-Panels und einer nativen Chat-Textfläche. Keine verschachtelten Textfelder im Chat. Kurze eigene Nachrichten rechtsbündig als runde Bildstreifen mit selektierbaren Textglyphen; lange/komplexe Nachrichten als schlichte Darstellung.
- Buttons bei Arbeit sichtbar, nicht klickbar, farblich ausgegraut (kein plötzliches Verschwinden). Stoppen verfügbar. Tastaturfokus sichtbar halten.
- Chattexte, eigene Nachrichten, Tabellen selektierbar und kopierbar; Kontextmenü kopiert Originalnachricht bzw. TSV/Code. Scrollen über Tabellen muss funktionieren.
- Auto-Follow ausschließlich am unteren Ende; beim Lesen älterer Inhalte nicht springen. Expliziter „Ans Ende“-Button.
- Enter sendet, Shift+Enter neue Zeile; kein zusätzlicher Tastaturhinweis oder Nutzungsbutton im Chat. Modellwahl, Anhänge und erneutes Senden am Composer. Keine nachträgliche Bearbeitung gesendeter Nachrichten.
- Arbeitsstatus nennt echte Tätigkeit; Prozentwerte nur bei messbaren Schritten, keine erfundenen Zeitprognosen.
- Seit 1.7.5: kleiner eigener isometrischer hüpfender Grasblock mit Schatten und Ladepunkten, 12,5 FPS, nur ein Timer während laufender Aufgaben; stoppt bei Abschluss, reduzierte Bewegung im Kompatibilitätsmodus.

## Technische Regeln
Tk nur im UI-Thread; keine blockierenden Archiv-/Netzwerkzugriffe in UI-Callbacks. Bildcaches begrenzen, Layout nicht unnötig neu aufbauen. Kompatibilitätsmodus und sicherer Start beibehalten. Neue UI in allen sieben Themes, mit langen vorhandenen Chats, unterschiedlichen Fenstergrößen, Tastatur-/Mausbedienung und Windows-Tests überprüfen. Ein Mockup oder Linux-Prototyp ist keine Bestätigung der Windows-Darstellung.

## Prism Studio (1.8.0)
Modpacks als neuer Workspace-Eintrag, bestehende fünf Ansichten unverändert; paginierte Karten (20), kompakte Statuszeile, Starten/Bearbeiten/Test-Logs. Erstellungsformular mit klarer Trennung von optionalem KI-Konzept, überprüftem Plan und bestätigter Installation. Bestätigungsbutton bleibt bei fehlendem/veraltetem Plan sichtbar und deaktiviert. Alle Themes, gerundete Karten, schlichte Darstellung und bestehender Ladeblock bleiben erhalten. Keine neue Abhängigkeit.

## Chat & Theme Studio (1.8.1)
Palette auch für Toplevel, Tk Text/Entry/Menu/Canvas und vorhandene Karten anwenden; native OS-Titelleisten, Dateiauswahl und Meldungsfenster können Systemfarben nutzen. Obsidian (dunkles Violett/Grau) und Deep Ocean (dunkles Petrol) als zwei zusätzliche Dark-Themes am Ende der Auswahl. Konzeptchat mit großem Verlauf, Eingabe, Modellwahl, Stoppen, optionalen erweiterten Versions-/Loader-Feldern und separater Planansicht. Fortschritt und Schritte unten neben Grasblock, Arbeitsindikator direkt am Assistenten; keine Arbeitskarte im Chat. Inline-Bilder, Balkendiagramme und Ablaufkarten in nativem Text; keine verschachtelten Fenster. Einfache Sprache und kurze UI-Texte für Bedienung auf Niveau 10. Klasse. Alle neuen UI-Bestandteile in sieben Themes und Kompatibilitätsmodus prüfen.

## Workspace & Usability (1.8.2)
Studio: Modpacks, Erstellen, Einstellungen. Kontextnavigation mit Name/Version des geöffneten Packs und Assistent/Mods/Änderungen/Verlauf nur im Arbeitsbereich. Keine globale Pfadauswahl. Button-Nine-Slice-Radius 14, Padding 17/9, Kartenradius 12; Konzeptchat und Eingabe Radius 26. Größere Klickflächen in allen Themes. Grafiken in nativer Textfläche mit lokalen Rasterbildern, Labels/Daten als Text, Tabellenkopf thematisch abgesetzt und mit Trennlinie. Alle sieben Themes und schlichten Modus prüfen. Entwurf löschen ist explizite Warnung mit vollständigem Reset, nicht Löschen eines Packs.

Verifiziert auf Windows/Linux mit automatisierten Tkinter-Tests für alle sieben Themes: [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47199264051) · [Release 1.8.2](https://github.com/Tortugagames/Packsmith/releases/tag/v1.8.2). Reale visuelle Abnahme am Nutzer-PC offen.

## 1.8.3 – UI & Catalog polish (veröffentlicht)
- Hauptnavigation mit kleinen nativen Symbolen, themenabhängiger Farbbetonung für Modpacks/Erstellen/Updates. Separate Auswahl und Prüfergebnis, paginierte Modkarten mit Quelle, Name, Status und Logo/Fallback; Footer zeigt Tätigkeit und Fortschritt ohne Schritte-Button. Alle sieben Themes und Kompatibilitätsmodus weiterhin prüfen.

1.8.3: Windows 123 bestanden/2 übersprungen; Linux 122 bestanden/3 übersprungen (je 125 Tests); Publish erfolgreich, vier Assets bestätigt. [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47208086013) · [Release](https://github.com/Tortugagames/Packsmith/releases/tag/v1.8.3).

## 1.8.4 – Scroll & Card stability (veröffentlicht)
- Karten bleiben gerundet (Radius 12, geteilte Nine-Slice-Tk-Bildfläche in ttk.Frame), im schlichten Modus flach. Kein Canvas-Window-Embedding im Scrollcontainer, keine Canvas-Hintergründe pro scrollbarer Karte. Maus über Text, Logos, Buttons und freie Flächen soll scrollen; native eigenständige Text-/Listenfelder behalten eigene Scrolllogik.

1.8.4: Windows 124 bestanden/2 übersprungen; Linux 123 bestanden/3 übersprungen (je 126 Tests). Neuer Scroll-Regressionstest auf beiden Plattformen erfolgreich; Publish erfolgreich, alle vier ZIP-/SHA-256-/Recovery-Assets hochgeladen. [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47210603856) · [Release](https://github.com/Tortugagames/Packsmith/releases/tag/v1.8.4). Reale visuelle Abnahme am Nutzer-PC bleibt offen.

## 1.8.5 – Render stability (veröffentlicht)
- Karten: eine Canvas pro Liste, keine eingebetteten Fenster; gerundete Vektorflächen mit Theme-Farben, Titel/Metadaten/Logo/Aktionen. Lange Texte bei schmaler Breite gekürzt; vollständig per Kontextmenü/Ctrl+C kopierbar, Details-Aktionen erhalten. Pfeiltasten wählen Karte/Aktion, Enter/Leertaste ausführen. Große Panel-Außenflächen bewusst flach (Stabilitätsentscheidung), keine Hintergrund-Widgets; kleine Buttons wie zuvor. Schlichter Modus ohne Kartenrundungen.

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
