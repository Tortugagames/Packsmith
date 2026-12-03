# Packsmith – bekannte Fehler und Einschränkungen

Stand 2026-12-03, Version 1.8.4 veröffentlicht. Historische Fehler sind nicht automatisch aktuelle Fehler.

| Betroffene Version | Symptom | Status / Vorgehen |
| --- | --- | --- |
| 1.6.0 | KI antwortet auch bei einfachen Fragen mit „(Keine Textantwort.)“ | 1.6.1 ergänzt SSE-Zusammenführung und Diagnose. Nutzer bestätigte funktionierende Antworten. Genaue serverseitige Ursache nicht vollständig nachgewiesen. |
| 1.7.0 | Windows „Keine Rückmeldung“ beim Start mit bestehendem Chatverlauf | 1.7.1 vereinfacht Chatrendering und deaktiviert experimentellen Drop; Nutzer bestätigte stabilen Start. Exakte Ursache des ursprünglichen Hängers nicht isoliert. 1.7.0 nicht empfohlen. |
| Manuelles Overlay-Downgrade 1.7.0 → 1.6.1 | Updater blockiert unverwaltete Datei (z. B. packsmith/attachments.py); gemischte Installation meldet falsche Version | 1.7.2 Recovery erkennt historische offizielle Dateien, prüft Manifest und repariert vollständig. Nutzer bestätigte erfolgreichen Einsatz. |
| 1.7.3 | Rundungen im Nutzer-Screenshot optisch noch zu schwach | 1.7.4 Soft Studio mit deutlich sichtbaren Rundungen; Nutzer bestätigte Funktion. |
| 1.7.4 erster CI-Lauf | Windows-Test für lange Chatverläufe fehlgeschlagen | Seitenlogik bei Bulk-History-Load korrigiert, Regressionstest erweitert, beide Tests und Release abgeschlossen. |
| 1.7.5 | Keine konkrete neue Fehlermeldung dokumentiert | Automatisierte Tests erfolgreich; reale Installation und Performance auf Nutzer-PC noch nicht ausdrücklich bestätigt. |

## Weiterhin bestehende Grenzen
- Windows-Explorer-Drop standardmäßig aus; Anhänge über Dateiauswahl. Bilder modellabhängig.
- Bei sehr langen/komplexen eigenen Nachrichten oder Kompatibilitätsmodus schlichtes Chatlayout; ältere Nachrichten nachladen. Keine eingebetteten Textfenster wieder einführen, ohne Start- und Scrolltests.
- Keine verlässliche Prozentzahl für Modell-Denkzeit. Messbare Schritte verwenden echte Werte, sonst unbestimmte Anzeige. Abbruch eines laufenden Netzwerk-/Dateischritts ggf. nicht sofort.
- Websuche und Modelle abhängig vom Konto und der Schnittstelle. Keine automatisch bezahlten Fallbacks. 429 nicht automatisch wiederholen.
- Metadaten-Cache basiert auf Dateiattributen; bei Verdacht auf veraltete Angaben Neu laden/Ctrl+R. Keine kryptografische Dateiidentität durch Cache garantiert.
- Recovery-SHA-256 schützt gegen beschädigte Downloads, nicht gegen ein kompromittiertes Repository. Importtest ist kein kompletter GUI-Test. Downgrade kann neuere Datenformate anders interpretieren. Versionen vor 1.4.0 nicht über Recovery starten.
- 1.8.0: Prism-Integration veröffentlicht; elf neue Regressionstests je Plattform erfolgreich, echte Launcher-/Minecraft-Starts und Kontoanmeldung noch nicht praktisch verifiziert. Benutzerdefinierte Qt-INI-Pfadkodierungen bzw. Flatpak ohne direkte Programmdatei können manuelle Einrichtung erfordern; widersprüchliche Instanzordner blockieren Start/Erstellung. Noch kein vollständiger Constraint-/Mixin-Resolver oder Minecraft-Laufzeittest. Keine komplette Welt- oder Instanzsicherung durch Datei-Backups.
- 1.8.0: Automatische Empfehlung auf gemeinsame veröffentlichte Modrinth-Releases und Prism-Metadaten begrenzt; bei Abhängigkeitskonflikten Version/Loader oder Modauswahl explizit anpassen. CurseForge benötigt explizite Auswahl. Unterbrochene finale Bereitstellung kann einen unvollständigen neuen Ordner hinterlassen, der nicht blind gelöscht wird.

## Fehlerdiagnose
- Zuerst Version, OS, reproduzierbare Schritte und sichtbare Fehlermeldung erfassen. Keine persönlichen Pfade oder Zugangsdaten ins Repository übernehmen.
- Leere KI-Antwort: lokale response-diagnostic.json im Packsmith-Datenordner prüfen (Ereigniszähler/Ausgabetypen, keine Rohprompts); bei Bedarf neue, kurze Testnachricht. Keine ungeprüfte Wiederholung bei Kontingentfehler.
- Startproblem: Packsmith schließen, Recovery separat starten, Integrität prüfen, ggf. sicheren Start oder letzte funktionierende Version wählen. Persönliche Daten nicht löschen.
- Updateproblem: Release und Prüfsumme über Recovery prüfen. Keine manuellen Versions-Overlays als Standardlösung.
- CI-Fehler: tatsächliche Joblogs und exakten Commit prüfen, Fehler korrigieren, vollständige Matrix erneut ausführen; siehe AGENTS.md.

- Prism-Teststart: Launcher-Prozess kann an einen bestehenden Prism-Prozess delegieren. Ein Prozessende ist kein Nachweis dafür, dass Minecraft geschlossen ist; vor Änderungen muss der Nutzer Minecraft und Prism vollständig schließen. Test-Log-Baseline gilt für den aktuellen Packsmith-Programmstart. Das separate KI-Konzept ist ein einzelner bestätigter Modellaufruf ohne automatische Folgeaufrufe und nutzt die allgemeine Arbeitsanzeige (kein eigener Stoppen-Button). Keine echte Launcher-Laufzeitprüfung in der CI.

## 1.8.1 – Nutzerfeedback und veröffentlichte Korrekturen
- 1.8.0: Mod-Info-Dialog im dunklen Theme mit hellen Außenflächen, uneinheitliche klassische Tk-Widgets; Ursache im Quellcode: Toplevel-Standardhintergrund und nicht zentral behandelte klassische Widgets. Korrektur in 1.8.1, praktische Nutzerbestätigung ausstehend. OS-eigene Titelleisten/Dateidialoge/Meldungsfenster können weiterhin Systemfarben verwenden.
- 1.8.0: Bildlinks statt Bildvorschau, Medienkarten außerhalb des Chatverlaufs und Nutzer meldet unzureichende Tabellen/Visualisierung. 1.8.1 implementiert native Inline-Bilder und einfache chart/flow-Formate. PNG nativ, weitere Bildformate optional Pillow; nicht erreichbare/entfernte/gesperrte/alte nicht gecachte Bilder können nicht angezeigt werden. Kein beliebiges Remote-HTML oder Bildgenerierungsdienst; keine zusätzliche KI-API. Modell muss geeignete Formatierung liefern. Keine Wiederaufnahme eingebetteter Textfenster.
- 1.8.0: kleines Konzept-Eingabefenster und keine automatische Chatübernahme. 1.8.1 ersetzt durch Konzeptchat und atomare Chatübernahme. Bei fehlgeschlagener Chatspeicherung bleibt das erstellte Modpack bestehen und der Entwurf im laufenden Programm erhalten. Alte Beschreibung des einzelnen Konzeptaufrufs ohne eigenen Stoppen-Button gilt nur bis 1.8.0.

Verifikation: [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47190813590) · [Release 1.8.1](https://github.com/Tortugagames/Packsmith/releases/tag/v1.8.1). Windows 117 bestanden/1 übersprungen; Linux 115 bestanden/3 übersprungen (je 118 Tests). Alle fünf neuen Regressionstests bestanden je Plattform; Publish erfolgreich und alle vier Assets als hochgeladen verifiziert. Reale Darstellung auf Nutzer-PC, echte CDN-Abrufe und KI-Antworten noch nicht praktisch geprüft.

## Nutzerfeedback zu 1.8.1 (2026-12-03, offen)
- Plan prüfen meldet HTTP 404 mit generischem Hinweis auf Schlüssel, Modell und Anbieter. Bestätigtes Symptom; genaue Anfrage/Projekt-ID unbekannt. services.request verwirft den Endpunktkontext, prism.recommend ruft ungeprüfte Konzept-Slugs ab, make_plan prüft weitere Abhängigkeiten/Versionen. Nicht gefundenes Modprojekt, Version oder Metadatenendpunkt sind mögliche Ursachen, keine bestätigte Diagnose. Quellenbezogene Fehlerdiagnose und echte öffentliche Katalogtests vor Fix; keine KI-Kosten oder stillen Ersatzinstallationen.
- Nutzer meldet weiterhin unzureichende grafische Chatdarstellung und kantigen Konzeptchat. 1.8.1 rendert chart als Textbalken und flow als Textflächen; dies ist keine vollwertige grafische Darstellung. Rich-Renderer mit sicheren begrenzten nativen Bildern prüfen; keine verschachtelten Textfenster, Kopieren/Scrollen/Kompatibilitätsmodus erhalten.
- Neuer Entwurf setzt aktuell nur Chat/Eingabe/Plan zurück, nicht sämtliche Formularwerte; vollständiges Zurücksetzen nach Bestätigung gewünscht.

## 1.8.2 – veröffentlichte Korrekturen und offene Praxisprüfung
- 1.8.1 gemeldeter 404: generische Fehlerbehandlung durch dienstbezogene HTTP-Fehler ersetzt; fehlende Projekt-/Versionsdaten sowie fehlerhafte Pflichtabhängigkeiten blockieren den Plan mit Modname und Handlungsoption. Original-Anfrage nicht bekannt; genaue Ursache beim Nutzer offen. Öffentlicher Create-Plan und künstlich fehlendes Projekt als Live-Smoke-Test in Linux-CI erfolgreich geprüft.
- 1.8.1 grafische Darstellung: lokale Rastergrafiken statt Unicode-Balken in Studio-Modus, Diagrammdaten separat auswählbar; graph auf DAGs begrenzt, Beschriftungen nummeriert, keine generische Mermaid-/HTML-Ausführung. Modellformat, echte Nutzerantworten und visuelle Darstellung auf Nutzer-PC weiterhin praktisch prüfen.
- Entwurf-Reset und Autosave umgesetzt; Entwurf in settings.json lokal im Klartext (Filter für häufige Geheimnisse, kein vollständiger Schutz). Planfreigabe nicht dauerhaft gespeichert. Fehlgeschlagene Planprüfung darf keine Installation starten.

- Linux-CI 47199264051: einmaliger nicht fataler ResourceWarning zu einem geschlossenen, nicht explizit freigegebenen SSL-Socket während des Grafiktests nach Live-Katalogtest. Test erfolgreich; genaue Zuordnung nicht isoliert. HTTPError-Ressourcenfreigabe bei nächster Netzwerkpflege prüfen. Kein überschriebener Release.
- Lokale Bilder aus erlaubten Quellen bleiben best effort, PNG nativ; andere Formate nur bei vorhandenem optionalem Decoder. Ungeprüfte KI-Modvorschläge zeigen zunächst Kennungen statt verifizierter Namen/Logos, bis der Katalog abgefragt wurde. Grafikblöcke sind begrenzt und benötigen das definierte Ausgabeformat; alte/ungültige Ausgaben bleiben Text.

Verifikation: [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47199264051) · [Release 1.8.2](https://github.com/Tortugagames/Packsmith/releases/tag/v1.8.2). Windows 122 bestanden/2 übersprungen; Linux 121 bestanden/3 übersprungen (je 124 Tests). Fünf neue lokale Regressionstests je Plattform erfolgreich, zusätzlicher öffentlicher Katalogtest unter Linux erfolgreich: Create für Minecraft 1.20.1/Forge mit Pflichtabhängigkeiten und kontrollierter HTTP 404 für unbekanntes Projekt. Publish erfolgreich; alle vier ZIP-/SHA-256-/Recovery-Assets hochgeladen. Die ursprüngliche 404-Anfrage des Nutzers bleibt unbekannt; echte Nutzer-KI-Antworten, visuelle Darstellung und Minecraft-Spielstart auf Nutzer-PC noch offen.

## 1.8.3 – UI & Catalog polish (veröffentlicht)
- Nutzer meldet in 1.8.2 Modrinth-404 für projecte, ftb-quests, ftb-library, ftb-teams. Offizielle CurseForge-Projekte existieren; Konzept bisher ausschließlich vermutete Modrinth-Slugs. 16-Mods-Limit ist nicht Ursache. Quellübergreifende Suche mit expliziter Ersetzung umgesetzt; echter CurseForge-Key, Downloadfreigabe und Nutzer-Plan noch nicht getestet. Modlogos bei PNG nativ, weitere Formate optional mit vorhandenem Pillow; Platzhalter bei fehlendem Bild.

- Testfixture des ersten 1.8.3-Kandidaten korrigiert; wegen möglichem blockierenden Tk-Fehlerdialog und wartendem Nachfolgelauf veralteten CI-Kandidaten explizit superseden. Kein bestätigter Logbefund (laufende Joblogs nicht verfügbar). Release danach erfolgreich verifiziert.

1.8.3: Windows 123 bestanden/2 übersprungen; Linux 122 bestanden/3 übersprungen (je 125 Tests); Publish erfolgreich, vier Assets bestätigt. [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47208086013) · [Release](https://github.com/Tortugagames/Packsmith/releases/tag/v1.8.3).

## 1.8.4 – Scroll & Card stability (veröffentlicht)
- Nutzer meldet fehlendes/ungleichmäßiges Mausrad-Scrolling und verzerrte Karten beim Ziehen der vertikalen Scrollleiste. Bestätigter Codebefund: Wheel-Bindings nur auf ausgewählten Widgets; Canvas-Window mit weiteren Canvas-Hintergründen und unmittelbare Geometrieupdates. Letztere sind plausible, nicht am Nutzer-PC nachgewiesene Ursache der Renderingartefakte. Native Viewport-/Frame-Lösung implementiert; automatisierte GUI-Tests bestanden; visuelle Windows-Abnahme auf Nutzer-PC noch offen.

- Isolierter Tk/Xvfb-Nachtest während der Entwicklung: bei neu gefüllter Liste konnte ein vor Abschluss der verschachtelten Geometrieberechnung gesetzter Scrollwunsch verloren gehen. Korrigiert durch Beibehalten der gewünschten relativen Position über Geometrieupdates hinweg; Mausrad verwendet Pixelposition. Isolierter Nachtest und anschließende vollständige CI erfolgreich.

- Erster vollständiger 1.8.4-CI-Lauf auf beiden Plattformen fehlgeschlagen: neben der bereits lokal gefundenen Layout-Regressionsassertion drei Fehler beim GUI-Abbau (`can't delete Tcl command`). Ursache: App.destroy storniert alle geplanten callbacks über root, Viewport hatte seine Idle-Callbacks aber am Child registriert. Planung und Stornierung nun auf demselben Root-Owner; Viewport räumt beim Destroy explizit auf. Bestehende Tests unverändert, erneute vollständige CI erfolgreich. [Fehllauf](https://github.com/Tortugagames/Packsmith/actions/runs/47210069245).

1.8.4: Windows 124 bestanden/2 übersprungen; Linux 123 bestanden/3 übersprungen (je 126 Tests). Neuer Scroll-Regressionstest auf beiden Plattformen erfolgreich; Publish erfolgreich, alle vier ZIP-/SHA-256-/Recovery-Assets hochgeladen. [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47210603856) · [Release](https://github.com/Tortugagames/Packsmith/releases/tag/v1.8.4). Reale visuelle Abnahme am Nutzer-PC bleibt offen.
