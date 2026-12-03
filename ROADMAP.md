# Packsmith – Roadmap

Stand 2026-12-03. Keine Termine oder Versionsnummern als verbindliche Zusage verstehen. Neue Funktionen erst nach Freigabe des Nutzers umsetzen.

## Erreicht
- 1.7.2: eigenständiges Recovery, sicherer Versionswechsel.
- 1.7.3/1.7.4: Chat Studio und Soft Studio mit sichtbaren Rundungen und Kompatibilitätsmodus.
- 1.7.5: Performance-Optimierungen, Cache, inkrementelle UI und Minecraft-Grasblock-Ladeanimation. CI und Veröffentlichung bestätigt; praktische 1.7.5-Bestätigung noch offen.

- 1.8.0: Prism Studio veröffentlicht, Windows-/Linux-Tests und Publish bestätigt.

## Prism Launcher (1.8.0 veröffentlicht; reale Prism-/Minecraft-Tests offen)
Freigabe erteilt: neue Übersicht mit Erkennung, Auswahl, Erstellen, Starten und Test-Logs. Umsetzung enthält Planprüfung (Modrinth, optional CurseForge), KI-Konzept über bestehenden Plan, eindeutige neue Ordner und lokale Logdiagnose. Offizielle CLI und Metadaten geprüft. Reale Prism-/Minecraft-Tests bleiben offen; elf neue Regressionstests mit isolierter Instanz, realer Tkinter-GUI und simuliertem Launcher/Netzwerk bestanden auf Windows und Linux. Kein automatischer Launcher-/Java-/Minecraft-Download durch Packsmith und keine Kontenübernahme.

## 1.8.1 – Chat & Theme Studio (veröffentlicht)
Einheitliche Theme-Oberflächen und Dialoge, zwei weitere Dark-Themes, eingebettete Katalogbilder, Tabellen/Balken/Abläufe, einfacher Konzeptchat als erster Chat der neuen Instanz, Fortschritt im Footer und Assistenten-Arbeitsindikator. Windows-/Linux-Tests und Veröffentlichung verifiziert; praktische Nutzerbestätigung offen.

## Weitere sinnvolle, noch nicht umgesetzte Ideen
- Eigenständige Update-Prüfung innerhalb von Recovery, mit verifiziertem Download, Rollback und eigener Versionsnummer. Heute kann Packsmith eine neuere Recovery-Kopie mitliefern.
- Windows-Explorer-Drag-and-drop erneut prüfen; nur nach realistischen Windows-Tests aktivieren. Dateiauswahl bleibt.
- Tiefere Quest- und Progressionsanalyse (FTB Quests, KubeJS, CraftTweaker) anhand konkreter installierter Versionen und realer IDs; keine pauschalen Kompatibilitätsversprechen.
- Weitere Performance-Messungen an realen großen Modpacks, gesamter Startzeit, RAM und Reaktionsfähigkeit. Synthetische Messungen nicht als reale Nutzerwerte ausgeben.
- Bei Bedarf gezielte Zugänglichkeits- und Designkorrekturen; keine Neuschreibung der stabilen UI ohne klaren Nutzen.

## Vorschlag für die nächsten Entwicklungsphasen (noch nicht freigegeben)
- Vor dem nächsten großen Feature: 1.8.2 auf dem Nutzer-PC mit einer neuen Testinstanz, Entwurfsspeicherung, Grafiken, Planprüfung und allen Themes bestätigen; bei konkreten Regressionen gezielter 1.8.x-Hotfix. Kein Pflicht-Release ohne Änderungsbedarf.
- Prism Studio: siehe freigegebene Phase oben. Weitere Launcher-Funktionen nur nach Bedarf, insbesondere echte Starttests und zusätzliche Metadaten-/Kompatibilitätsfälle.
- Mod Health / Test Studio: lokale Diagnose ohne KI-Anmeldung sichtbar machen (fehlende Pflichtabhängigkeiten, doppelte IDs, Loader-Hinweise, Logs); bestätigte Befunde von Heuristiken trennen. Testläufe und zugehörige neue Logs vergleichen; keine automatische Behauptung, Minecraft habe erfolgreich das Hauptmenü erreicht. Optionale KI-Erklärung und reversible Testgruppen nach Bestätigung.
- Lokales, editierbares Modpack-Projektgedächtnis je Instanz: Ziele, Regeln, Entscheidungen und offene Aufgaben, getrennt vom Chatverlauf. Derzeit werden nur bis zu sechs abgeschlossene Dialogpaare als Modellkontext genutzt. Neue Gedächtnisinhalte transparent anzeigen, Vorschläge bestätigen lassen, begrenzten Kontext gezielt auswählen, widerrufbar halten; keine zusätzlichen KI-Aufrufe ohne Auftrag. Keine Übertragung ohne entsprechende Freigabe.
- Anschließend optional Progression Studio: versionsgebundene Quest-/Rezeptplanung und Abhängigkeitsgraph aus verifizierten Daten, Vorschau und Backup vor Anwendung. Später portable Modpack-Profile und Export; keine ungeprüfte Weiterverteilung fremder JARs.
- Recovery-Selbstupdate separat behandeln, nicht mit großem UI-/Launcher-Update vermischen. Alle Versionsnummern sind vorläufige Ideen, keine Freigabe.

## Priorisierung
Stabilität, Datenintegrität, keine Zusatzkosten und Bedienbarkeit vor neuen Features. Bei Fehlern zuerst Hotfix und Regressionstest. Release-Gate aus AGENTS.md ist verbindlich. Roadmap bei jeder neuen Nutzerentscheidung aktualisieren.

## 1.8.2 – Workspace & Usability (veröffentlicht)
Nutzerwünsche: globale Pfadauswahl entfernen, Modpacks als zentraler Einstieg, Erstellen eigener Haupttab, modpackbezogener Assistent und Arbeitsbereich, größere abgerundete Buttons überall, gerundeter Konzeptchat, vollständiger Entwurf-Reset mit Bestätigung, HTTP-404-Diagnose und Korrektur, hochwertige Chatdiagramme, Questbooks immer Englisch. Umfang vom Nutzer freigegeben, implementiert, beide Plattformen und Veröffentlichung geprüft. Reale Nutzerprüfung vor nächstem großen Feature empfohlen. Vorschläge: manuelle Ordner weiterhin über Modpacks öffnen, Katalogauswahl mit validierten Projekt-IDs und verständlicher Fehleranzeige je Mod, strukturierte native Bilddiagramme statt Unicode-Balken, Vorschau/Regressionstests mit realistischen Antworten, visuelle Kontrolle in sieben Themes. Keine neuen Modellaufrufe für Rendern, keine Änderung an Kontingent oder Sicherheitsmechanismen.

## 1.8.3 – UI & Catalog polish (veröffentlicht)
- Nutzerfreigabe: Konzept-Popup und redundanten Schritte-Button entfernen; Auswahl und Prüfergebnis trennen; größere Modpacks ermöglichen; Modbilder und stärker gestaltete Hauptbuttons. Nächste Vorschläge (nicht freigegeben): optionaler Mod-Health-Check, bessere Fehlerbehebung je Mod und erst nach Praxisprüfung weitere große Features.

1.8.3: Windows 123 bestanden/2 übersprungen; Linux 122 bestanden/3 übersprungen (je 125 Tests); Publish erfolgreich, vier Assets bestätigt. [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47208086013) · [Release](https://github.com/Tortugagames/Packsmith/releases/tag/v1.8.3).

## 1.8.4 – Scroll & Card stability (veröffentlicht)
- Nutzerfreigabe: Karten-/Scrollfehler in allen gemeinsamen Kartenansichten zentral beheben; 1.8.3 war bereits veröffentlicht, deshalb separates kumulatives 1.8.4. Reale Abnahme am Nutzer-PC nach Release.

1.8.4: Windows 124 bestanden/2 übersprungen; Linux 123 bestanden/3 übersprungen (je 126 Tests). Neuer Scroll-Regressionstest auf beiden Plattformen erfolgreich; Publish erfolgreich, alle vier ZIP-/SHA-256-/Recovery-Assets hochgeladen. [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47210603856) · [Release](https://github.com/Tortugagames/Packsmith/releases/tag/v1.8.4). Reale visuelle Abnahme am Nutzer-PC bleibt offen.

## 1.8.5 – Render stability (veröffentlicht)
- Schwere visuelle Regression in 1.8.4. Stabilitätskorrektur vor Features; tatsächliche Windows-Videoabnahme erforderlich. Größere Framework-Migration nur separat nach Nutzerentscheidung.

1.8.5: Windows 124 bestanden/2 übersprungen (37,943 s), Linux 123 bestanden/3 übersprungen (12,251 s), je 126 Tests. Neuer 600-Karten-GUI-Test auf beiden Plattformen erfolgreich: weniger als 12 sichtbare Karten und weniger als 100 Zeichenobjekte im Testfenster, keine eingebetteten Fenster, Scrollbar/Mausrad, Resize, Themes, Aktions- und Kopiertests. Publish erfolgreich, alle vier ZIP-/SHA-256-/Recovery-Assets hochgeladen. [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47213777917) · [Release](https://github.com/Tortugagames/Packsmith/releases/tag/v1.8.5). Keine Aussage zur tatsächlichen Windows-Bildschirmdarstellung oder FPS am Nutzer-PC; visuelle Praxisabnahme offen.

## API-Key-freier Launcher-Workflow (2026-12-03, Vorschlag)
Nutzer möchte keinen eigenen CurseForge-API-Key beantragen; Client-Integration und alternative Bezugswege untersuchen. Noch keine Implementierungsfreigabe. Vorschlag: Modrinth als automatischer Katalog, CurseForge-Client als vom Nutzer bedienter offizieller Installationsweg, lokale Instanzordner als Datenquelle. Bestehende Prism-Anbindung erhalten.
- CurseForge-Instanzen über explizit gewählten Instances-Ordner erkennen, lokale Metadaten/JARs lesen, Änderungen mit Vorschau/Backup und ohne parallele Client-Schreibvorgänge; keine Client-Tokens, privaten Datenbanken oder internen Endpunkte. Offizielle Anleitung: https://support.curseforge.com/support/solutions/articles/9000238895
- Externe Installationswarteschlange mit verifizierten offiziellen Projekt-/Dateiseiten, Nutzer bestätigt im Client/Browser; gezielte Überwachung freigegebener Instanz bzw. Importordner, Hash/Datei-/Versionsprüfung, fehlende Dateien offen anzeigen. Kein Scraping, keine CDN-Umgehung, keine fremden Schlüssel. https://support.curseforge.com/support/solutions/articles/9000196984
- Experiment: CurseForge-kompatibles Manifest-ZIP aus belegten Projekt-/Datei-ID-Paaren (Nutzerexport, offizielle Links/Datei-ID nach Prüfung); Import im offiziellen Client, neue Instanz lokal erkennen. Generierte ZIPs, Versionswahl, Abhängigkeiten und Client-Verhalten praktisch testen; kein bestätigter vollautomatischer Import/Start per CLI. https://support.curseforge.com/support/solutions/articles/9000198501-exporting-modpacks
- Prism-eigener Downloaddialog und dokumentierter ZIP-Import als weitere Option (eigene Launcher-Integration, keinen Schlüssel extrahieren); lokale JAR-Imports und autorisierte Original-Releases (GitHub/Autorenwebsite) als Fallback. Keine Mod-Reuploads, Quell-/Lizenzprüfung; keine automatische Übernahme nicht zuordenbarer Dateien. https://prismlauncher.org/wiki/getting-started/download-mods/ und https://prismlauncher.org/wiki/getting-started/command-line-interface/
- Priorität bei Freigabe: lokale CurseForge-Erkennung und sichere Installationswarteschlange zuerst; Manifest-Prototyp und optionale lokale Übertragung nach Rechte-/Kompatibilitätsprüfung anschließend. Direkte CurseForge-API standardmäßig nicht nutzen; über Beibehaltung oder Entfernung des optionalen API-Pfads gesondert entscheiden. Kein Software-Release durch diesen Dokumentationseintrag.

## 1.8.6 – Keyless launcher integration (Kandidat, erster Schritt)
- Lokale CurseForge-Instanzen über Instances-Ordner erkennen, optional ausführbare Client-Datei wählen. Prism erhalten. Lokale PNGs in Modpackkarten (begrenzt auf 64 gefundene Bilder), sonst Platzhalter; farbige Launcher-Kennzeichnung rechts, keine neuen bewegten Kindfenster. Kein Schlüssel oder interner Client-Endpunkt erforderlich.
- Offizielle Websuche für einzelne Mods, Installation/Profilwahl im Client durch Nutzer, danach Aktualisieren oder autorisierter JAR-Import. Kein vollautomatischer Download oder Minecraft-Start über CurseForge. Launcher/Spiel vor lokalen Änderungen schließen; externe Content-Updates können Anpassungen überschreiben. Bestehende optionale direkte API unverändert. Lokale Bibliothek, GitHub-Resolver, automatische Installationswarteschlange und Manifest-Import bleiben offen.
- Regressionstests für lokale Metadaten, Bilder, Pfadschutz, Karten und Themes ergänzt. Keine Live-Client- oder Release-Bestätigung zum Zeitpunkt des Commits.

Release-Verifikation 1.8.6: Windows- und Linux-Testjobs sowie Publish erfolgreich für Commit cf0e15c14ef4e77852c87bf4d6a3c41efa93f5cc; alle vier ZIP-/SHA-256-/Recovery-Assets als uploaded bestätigt. [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47217202444) · [Release](https://github.com/Tortugagames/Packsmith/releases/tag/v1.8.6). Reale CurseForge-Client-Nutzung und Installation auf Nutzer-PC nicht bestätigt; weitere Quellintegration offen.

## Quellenübergreifende Erstellung mit Prism als Ziel (präzisiert nach Nutzerfeedback 1.8.6)
Ziel: gewünschte Mods behalten, auch wenn Modrinth 404 liefert; am Ende vollständiges neues Prism-Modpack, nicht bloß Websuche/Ersetzung. Quellreihenfolge bleibt lokale Bibliothek, Modrinth, autorisierte Entwickler-Releases, externe Clients. Kein persönlicher CurseForge-API-Key. Umsetzungsdetails vorgeschlagen, keine neue Softwareänderung in diesem Dokumentationscommit.
- Planmodell pro Mod: gefunden/lokal/automatisch/externe Installation ausstehend/inkompatibel/ungeklärt; fehlende Modrinth-ID ist kein Kompatibilitätsnachweis und kein Grund zum automatischen Ersetzen. Gemeinsame Zielversion und Loader festlegen, Abhängigkeiten, Herkunft, Hashes und Mehrfachdateien prüfen. Fertigstellung erst nach Auflösung oder ausdrücklichem Entfernen; offene Entwürfe erhalten.
- Prism dokumentiert --show <instance-id> (Instanzfenster) und --import <zip> (neue Instanz), aber keine öffentliche CLI für einzelne Moddownloads. https://prismlauncher.org/wiki/getting-started/command-line-interface/ ; integrierter CurseForge-Downloader mit Nutzerauswahl: https://prismlauncher.org/wiki/getting-started/download-mods/ . Bevorzugt direkte Installation in einer neu angelegten, ausdrücklich bestätigten Prism-Zielinstanz, anschließend Bestand abgleichen. Keine falsche Fertigmeldung oder automatischer Spielstart bei unvollständigem Plan.
- Fallback: Nutzer installiert gewünschte Mods im offiziellen CurseForge-Client in einem separat gewählten, versions-/loadergleichen Downloadprofil (oder Browser in freigegebenen Downloadordner). Packsmith beobachtet nur ausdrücklich freigegebene Ordner, ordnet stabile JARs anhand Metadaten/IDs und soweit verfügbar vertrauenswürdiger Hashes zu; keine falsche Identitäts-/Kompatibilitätsgarantie bei unklaren Daten. Kopieren statt Verschieben mit separater Vorschau/Freigabe in Prism, sofern Rechte dies zulassen; keine vorhandenen Profile ändern, keine internen Client-Caches, kein Reupload. https://support.curseforge.com/support/solutions/articles/9000196984-installing-minecraft-mods-and-modpacks
- Batch-Prototyp: formatkonformes CurseForge-Manifest nur mit verifizierten Projekt-/Datei-ID-Paaren (z.B. offizieller Nutzerexport), Import über Prism oder CurseForge; letzterer legt ein neues Profil an. https://support.curseforge.com/support/solutions/articles/9000198501-exporting-modpacks . Akzeptanz selbst erzeugter ZIPs und Umgang mit blockierten Dateien praktisch prüfen; nicht als schon funktionsfähige Vollautomatik versprechen. Keine fremden API-Keys, erratenen CDN-URLs oder Freigabeumgehung.
- Vorher Fehler bei CurseForge-Labels und Artwork beheben (KNOWN_ISSUES.md); reale Nutzerbestätigung 1.8.6 teilweise erfolgreich.
