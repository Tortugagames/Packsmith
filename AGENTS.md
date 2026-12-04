# Packsmith – verbindliche Entwicklungsvorgaben

Stand: 2026-12-04, stabile Version 1.9.3. Gilt für das gesamte Repository. Bei einem neuen Chat zuerst diese Datei und PROJECT_CONTEXT.md lesen, danach ROADMAP.md, KNOWN_ISSUES.md, DESIGN.md und CHANGELOG.md sowie die betroffenen Quelldateien. Tatsächlichen Branch- und Release-Stand prüfen, nicht aus alten Chat-Aussagen ableiten. Neuere ausdrückliche Nutzerentscheidungen haben Vorrang.

## Arbeitsweise
- Deutschsprachige, unkomplizierte Bedienung; funktionierende Lösungen statt unnötiger Komplexität. Nutzer möchte konkrete Umsetzung im Repository, wenn er einen Entwicklungsschritt freigibt. Vorschläge allein sind keine Freigabe.
- Windows ist Hauptplattform; Linux-Kompatibilität bewahren. Python >= 3.11 mit Tkinter; keine neuen Drittanbieterbibliotheken ohne begründete Zustimmung.
- Bestehende Funktionen, Design und Datenformate nicht beiläufig verändern. Kleine, nachvollziehbare Änderungen, Regressionstests und sichere Migrationen. Unbekannte Fakten prüfen, nicht erfinden.
- Main-Head vor Änderungen abrufen; fremde Änderungen respektieren, kein Force-Push, keine Überschreibung veröffentlichter Releases.
- Keine Zugangsdaten, privaten Chats, lokalen Benutzerpfade, Modpacks, Logs oder personenbezogenen Informationen in GitHub speichern.

## KI, Kosten und Dateisicherheit
- Nutzer möchte ausschließlich sein vorhandenes ChatGPT-Plankontingent verwenden, keine zusätzliche KI-Abrechnung. Keine API-Key-Route, kostenpflichtigen Fallbacks, automatischen Credit-Käufe oder stillen Modellwechsel hinzufügen.
- Vor KI-Anfragen Planberechtigung und bestätigte Credit-Sperre verlangen. Credit-Kontoeinstellungen können nicht durch Packsmith garantiert oder geändert werden. Bei Kontingentfehlern stoppen, nicht automatisch erneut anfragen. Offizielle Schnittstellen bei Änderungen aktuell prüfen.
- Lokale Funktionen ohne KI-Anmeldung erhalten. CurseForge-Key ist optional und nur für den Modkatalog.
- Datei-Lesefreigabe pro Konto und Instanz respektieren. Schreiboperationen nur vormerken; Anwendung erst nach ausdrücklicher Nutzerbestätigung und Backup. Pfadgrenzen, Linkschutz, Hashprüfung und zusammengehörige Änderungen beibehalten.
- Stoppen stellt genau den vorgemerkten Zustand vor dem aktuellen Auftrag wieder her; ältere Vorschläge bleiben. Weitere KI-Aufrufe unterbinden. Bereits verwendetes Kontingent wird nicht erstattet.
- Keine Bearbeitung bereits gesendeter Nachrichten. Wiederholen nur bewusst; keine unbeabsichtigte Wiederholung angewendeter Änderungen.

## Release-Gate – besonders wichtig
1. Betroffene Quelltexte prüfen, Regressionstests ergänzen; insbesondere Windows-UI, lange vorhandene Chats, Theme-Wechsel, Scrollposition, Abbruch, Datenpersistenz und Update/Recovery bei entsprechenden Änderungen.
2. Version nur für einen neuen Software-Release in packsmith/__init__.py erhöhen. Dokumentation allein erfordert keinen neuen Release.
3. Commit auf main nach Prüfung des aktuellen Heads. GitHub Actions führt Windows- und Linux-Tests aus. Bei Fehlern Logs analysieren, Ursache beheben, Tests erneut ausführen. Tests nicht abschwächen, um einen Release zu erzwingen.
4. **Eine erfolgreiche Veröffentlichung erst melden, wenn beide Testjobs erfolgreich abgeschlossen sind, der Publish-Job erfolgreich war und die korrekte Release-Version samt ZIP und SHA-256-Datei tatsächlich als hochgeladen bestätigt ist.** Auch Recovery-Assets prüfen. Keine vorzeitige abschließende Erfolgsmeldung, solange Tests oder Veröffentlichung laufen. Keine endlosen Statusschleifen; sinnvolle Fortschrittsmeldungen und, falls eine tatsächliche Tool-/Zeitgrenze die Prüfung verhindert, den unvollständigen Status ausdrücklich angeben, nicht Erfolg behaupten.
5. Tests unterscheiden: automatisierte GUI-/Importtests sind kein vollständiger Test auf dem Nutzer-PC; simulierte KI-Antworten sind kein realer Kontotest. Bei Performance-Aussagen Messbedingungen und Grenzen nennen.
6. Bei jeder funktionalen Änderung die betroffenen Projektdokumente aktualisieren; CHANGELOG bei Releases, ROADMAP bei Entscheidungen, KNOWN_ISSUES bei Fehlern und DESIGN bei UI-Änderungen. Verifizierten Release-Stand und Nutzerbestätigung nicht verwechseln.

## Recovery
- Eigenständig nutzbar, auch wenn Packsmith nicht startet. Alte Releases behalten; keine dauerhafte Ansammlung kompletter Programmversionen auf dem PC.
- Nur zuordenbare Programmdateien ersetzen/entfernen, Konflikte bestätigen, Prüfsummen und Manifest validieren, Transaktion sichern und bei Fehlern zurückrollen. Daten und Minecraft-Instanzen niemals durch Programmupdates überschreiben.
- Bei Versionswechseln Kompatibilität der Datenformate prüfen; alte Versionen vor 1.4.0 enthalten eine separate kostenpflichtige KI-API und werden von Recovery nicht gestartet. Version 1.7.0 hat einen bekannten Windows-Startfehler.

## Nutzeranforderungen seit 1.8.1
- Jede App-eigene UI einschließlich Dialoge und Karten in jedem Theme prüfen. Alle sieben Themes erhalten; Betriebssystem-eigene Dialoge/Titelleisten ggf. gesondert kennzeichnen.
- KI-Antworten und Bedienung kurz, klar, verständlich auf Niveau 10. Klasse. Bilder aus verifizierten öffentlichen Katalogquellen nach Möglichkeit direkt im Chat, Tabellen und verständliche grafische Abläufe/Zahlenvergleiche; Quellen und Kopieren erhalten. Keine ungeprüften Bild-URLs aus privaten Netzen, keine zusätzlichen KI-Kosten.
- Modpack-Erstellung mit mehrstufigem Konzeptchat; bestätigten Entwurf samt Plan als ersten Chat der neuen Instanz speichern, vorhandene Chats schützen. Fortschrittsbalken unten neben Ladeicon, separates Statussymbol am Assistenten während KI-Arbeit.

## Neue verbindliche Sprachvorgabe (2026-12-03)
- Der Agent soll Questbooks einschließlich Questtitel, Beschreibungen, Kapitel und Hinweise grundsätzlich auf Englisch erstellen. UI und normale Erklärungen bleiben deutsch bzw. in der Sprache des Nutzers. Vorhandene Questbooks nicht eigenmächtig übersetzen; Änderungen weiterhin nur nach Freigabe. Agent- und Konzeptanweisungen seit 1.8.2 entsprechend ergänzt; echte Modellausgaben weiterhin prüfen.

## Freigegebene Bedienvorgaben für 1.8.2
- Modpacks, Erstellen und Einstellungen als Studio-Ebene; Assistent und Modbearbeitung nur im Projektkontext. Lokale Ordner weiterhin erreichbar; obere Pfadauswahl entfernen.
- Größere Buttons und gerundete Panels einschließlich Konzeptchat; alle sieben Themes und kleinere Fenster testen. Entwurf lokal speichern; nach bestätigtem Löschen vollständig zurücksetzen, niemals vorhandene Instanzen löschen. Planfreigabe nach Eingabeänderung/Neustart neu prüfen.
- Katalogfehler je Dienst/Mod verständlich darstellen, keine stillen Ersatzinstallationen. Grafiken aus begrenzten, validierten Daten lokal zeichnen; Kopieren, Scrollen und schlichten Modus erhalten. Kein zusätzlicher KI-Aufruf für Rendering.

## Freigegebene Bedienvorgaben für 1.8.3 (2026-12-03)
- Keine wiederholte Konzeptchat-Bestätigung beim expliziten Senden; sichtbarer Übertragungshinweis, Plan-/Credit-Schutz und Installations-/Dateifreigaben unverändert. Schritte-Button im Footer entfernen, aktuelle Tätigkeit erhalten. Auswahl und Prüfergebnis klar trennen, Modlogos laden, wichtige Hauptbuttons farblich und mit Icons akzentuieren. 16-Mods-Limit entfernen; technische Datei-/Downloadgrenzen transparent halten.

## Scroll-Anforderung 2026-12-03
- Mausrad über allen Karten und deren Bedienelementen; stabiler Scrollbar-Drag, keine überlappenden/flackernden Karten. Gemeinsame Lösung für Modpacks, Mods, Änderungen, Verlauf, Modauswahl und Suchergebnisse. Rundungen, Themes und Kompatibilitätsmodus erhalten.

## Rendering-Regel nach Nutzerfeedback 1.8.4
- Keine bewegten nativen Kindfenster oder Canvas-Window-Einbettungen für Kartenlisten. Ein viewport-begrenzter Zeichenbereich pro Liste; nur sichtbare Karten zeichnen. Keine überlagerten Canvas-Hintergründe bei großen Panels. Sichtbare Nutzerregression hat Vorrang vor früherem automatisiertem Testerfolg. Native Chattexte, Sicherheitsbestätigungen, Themes und Bedienfunktionen erhalten.

## Launcher-Erweiterung (freigegeben)
- Kein eigener CurseForge-API-Key notwendig. Quellreihenfolge lokale Bibliothek, Modrinth, autorisierte Entwicklerquellen, externe Clients. Modpackbild links und Launcher-Zugehörigkeit rechts; stabilen Kartenrenderer bewahren. Keine undokumentierten Client-Endpunkte/Schlüssel oder unbelegte Automatisierungsversprechen.

Release-Verifikation 1.8.6: Windows- und Linux-Testjobs sowie Publish erfolgreich für Commit cf0e15c14ef4e77852c87bf4d6a3c41efa93f5cc; alle vier ZIP-/SHA-256-/Recovery-Assets als uploaded bestätigt. [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47217202444) · [Release](https://github.com/Tortugagames/Packsmith/releases/tag/v1.8.6). Reale CurseForge-Client-Nutzung und Installation auf Nutzer-PC nicht bestätigt; weitere Quellintegration offen.

## Quellenautomatik (Nutzerfreigabe 2026-12-03)
- Automatische Quellenwechsel und lokale Prüfung ohne einzelne Rückfragen. Nutzer möchte vollständige selbstständige Zusammenstellung und keine dauerhaften JAR-Zwischenkopien. Einmalige Freigabe des finalen Installationsplans und Schutz vorhandener Instanzen bleiben; keine fremden Schlüssel oder Zugriffsumgehung. Unaufgelöste Mods offen lassen und nicht still ersetzen.

1.9.0 veröffentlicht: 137 Tests pro Plattform; Windows 135 bestanden/2 übersprungen (42.015 s), Linux 134 bestanden/3 übersprungen (12.445 s). Live-Katalogtest Create 1.20.1 Forge und kontrollierter 404 erfolgreich. [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47223199561) · [Release](https://github.com/Tortugagames/Packsmith/releases/tag/v1.9.0). Publish erfolgreich, alle vier ZIP-/SHA-256-/Recovery-Assets hochgeladen. Reale Client-Installation und Anzeige der lokalen Logos auf Nutzer-PC noch nicht geprüft.

1.9.1 veröffentlicht und verifiziert: 140 Tests pro Plattform; Windows 138 bestanden/2 übersprungen (38.711 s), Linux 137 bestanden/3 übersprungen (11.994 s). Alle neun Tests in test_sources.py bestanden auf beiden Plattformen; zusätzlicher realer öffentlicher Modrinth-Katalogtest Create 1.20.1 Forge und kontrollierter HTTP 404 auf Linux erfolgreich. [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47224032121) · [Release](https://github.com/Tortugagames/Packsmith/releases/tag/v1.9.1) · [Code](https://github.com/Tortugagames/Packsmith/commit/81884fd472582fad1be8c37920ad7ee0a01e8c15). Publish erfolgreich, alle vier ZIP-/SHA-256-/Recovery-Assets hochgeladen. Die Programme wurden nicht auf dem Nutzer-PC installiert oder mit dem echten CurseForge-/Prism-Client in dieser Umgebung ausgeführt. Launcher-Handoff/Moddownloads in Regressionstests simuliert, lokale Dateierstellung und Tk-GUI-Tests real; externe Installationen mit Client-Interaktion und vollständige Minecraft-Kompatibilität bleiben offen. Kein weiterer automatischer Release für reine Dokumentation.

## Prism Download Bridge (freigegeben)
- Vor Download Projektidentität, Zielversion/Loader und Verfügbarkeit im offiziellen Client prüfen. Nur die neue bestätigte Zielinstanz verwenden, keine zusätzlichen dauerhaften Downloadprofile. Fehlende/mehrdeutige Projekte offen lassen. Keine automatische Erfolgsmeldung bei unvollständiger Instanz; Multi-Loader-JARs zielbezogen prüfen. Keine undokumentierten Client-Keys oder Zugriffsumgehung.

CI-Vorgabe (2026-12-04): Auf ausdrücklichen Nutzerwunsch maximal 3 Minuten pro Windows-/Linux-Testjob (vorher 20, 15, 10), Linux-Setup maximal 2 Minuten. Gilt für neue Workflow-Läufe; Queue- und Runner-Zuteilungszeiten sowie alte Läufe sind davon nicht begrenzt. Release-Gate und Testumfang unverändert. Netzwerk-/Runner-Verzögerungen können zu einem Timeout führen, auch wenn der Code korrekt ist. Veraltete Kandidaten nicht veröffentlichen; vor Publish aktuellen main-Head prüfen.

Release-Verifikation 1.9.2 (2026-12-04): Windows und Linux jeweils 146 Tests, 143 bestanden/3 übersprungen (39.920 s bzw. 12.508 s reine Tests). Bridge-GUI-Test auf beiden Plattformen erfolgreich. Echter Rhino-Download im Linux-CI per SHA-512 bestätigt: Deskriptoren Fabric, NeoForge, Forge ohne Parserfehler; NeoForge-Instanzerstellung im Regressionstest erfolgreich. CI-Blockaden durch korrigierte Testsimulation und begrenzte Linux-Paketinstallation behoben; 10-Minuten-Timeout bleibt. Publish erfolgreich, alle vier ZIP-/SHA-256-/Recovery-Assets hochgeladen. [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47232777103) · [Release](https://github.com/Tortugagames/Packsmith/releases/tag/v1.9.2). Offene Kernanforderung: vollautomatische CurseForge-Verfügbarkeitsprüfung und Prism-Downloadsteuerung vor Installation; bisher manueller Launcher-Dialog und lokale Nachprüfung. Echte Prism-Client-Abnahme auf Nutzer-PC weiterhin offen. Kein Software-Release durch diesen Dokumentationscommit.

## Freigabe 1.9.3
- Pflichtabhängigkeiten aus tatsächlichen JARs quellenübergreifend prüfen und automatisch nachbeschaffen; bestehende Packs nur nach bestätigter Reparaturvorschau und Backup ändern. Launcher-Verbindungen ausschließlich in Einstellungen; Erstellen ohne bearbeitbare Versions-/Loaderfelder und sichtbare Projekt-ID-Eingabe. Ziel aus erster Konzeptantwort/validiertem Plan für Entwurf und Manifest beibehalten.

## Verbindliche CI-Regeln (2026-12-04, Nutzerfreigabe)
- Testläufe je Commit-SHA isolieren; laufende Jobs nicht durch ältere oder neuere Push-Ereignisse automatisch abbrechen. Doppelte Auslösung desselben SHA vermeiden. Keine automatischen Wiederholungen fehlgeschlagener Jobs, keine Retry-Schleifen, keine neuen Commits nur zum Erzwingen eines Starts. Fehlerprotokoll und exakten SHA zuerst prüfen; Korrektur nur nach belegter Ursache und geeigneter lokaler Prüfung. Bei ungewöhnlichen Verzögerungen https://www.githubstatus.com/ prüfen und Queue, Abbruch, Testfehler, Veröffentlichung und Dienststörung unterscheiden. Nutzer wünscht Ergebnisbericht erst bei vollständiger Freigabe oder bestätigtem Fehlschlag; bei tatsächlicher Werkzeug-/Zeitgrenze offene Lage ehrlich benennen. Windows und Linux bleiben verpflichtend; Zeitlimits unverändert (Publish ebenfalls 3 Minuten). Vor Release aktuellen main-HEAD prüfen, nur exakt getesteten Commit taggen; niemals bestehende Releases überschreiben. ZIP-/Recovery-Prüfsummen vor Upload und Tag, stabiler Status sowie alle vier Assets nach Veröffentlichung verifizieren. Keine Ausweitung von Tokenrechten oder neue Zugangsdaten ohne Freigabe.

## Release-Verifikation 1.9.3 (2026-12-04)
Stabil veröffentlicht am 04.12.2026 um 02:39:45 MEZ. Exakt getesteter und getaggter Commit `b480381b715e1b1573579c8a05c3b368575c915b`. [Release 1.9.3](https://github.com/Tortugagames/Packsmith/releases/tag/v1.9.3) · [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47245221523). Windows: 151 bestanden, 4 übersprungen (155 Tests, 28.015 s). Linux: 152 bestanden, 3 übersprungen (155 Tests, 13.227 s). Echter AE2-Live-Test bestätigt GuideME-Pflichtabhängigkeit und SHA-512, echter Rhino-Mehrloader-Test erfolgreich; GUI-, Reparatur- und Recovery-Regressionen erfolgreich. Publish erfolgreich, vor Upload beide SHA-256-Dateien geprüft; API bestätigt Tag-SHA, stabilen Status und alle vier Assets als uploaded (ZIP 217509 Bytes, ZIP-SHA256 86, Recovery 37888, Recovery-SHA256 89). CI-Blockaden durch neue SHA-isolierte Concurrency, keine automatischen Jobwiederholungen, Linux-Setup und Publish-Verifikation im abschließenden Lauf überwunden. Vorherige 403-Ursache nicht abschließend bewiesen; keine zusätzlichen Tokenrechte benötigt. Nutzer-PC und vollständiger Minecraft-Spielstart nicht getestet; komplexe Versionsregeln und vollautomatische CurseForge/Prism-Steuerung weiterhin offen. Keine Softwareveröffentlichung durch diesen reinen Dokumentationscommit.

Klarstellung des Nutzers (2026-12-04): Erstellen-Workflow ohne eigenen CurseForge-API-Key, einschließlich Modkarten, Suche und Kompatibilitätsprüfung. Keine Aufforderung zur Key-Eingabe im schlüssellosen Workflow. Projekt-IDs bleiben interne technische Identitäten, nicht Kartentitel. Fehlende Metadaten nicht als nachgewiesene Inkompatibilität darstellen; externe offizielle Client-Beschaffung ohne vorgetäuschte Automatisierung. Bestehende Entwürfe schützen.
