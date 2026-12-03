# Packsmith – Roadmap

Stand 2026-12-03. Keine Termine oder Versionsnummern als verbindliche Zusage verstehen. Neue Funktionen erst nach Freigabe des Nutzers umsetzen.

## Erreicht
- 1.7.2: eigenständiges Recovery, sicherer Versionswechsel.
- 1.7.3/1.7.4: Chat Studio und Soft Studio mit sichtbaren Rundungen und Kompatibilitätsmodus.
- 1.7.5: Performance-Optimierungen, Cache, inkrementelle UI und Minecraft-Grasblock-Ladeanimation. CI und Veröffentlichung bestätigt; praktische 1.7.5-Bestätigung noch offen.

## Nächster größerer Entwicklungsschwerpunkt: Prism Launcher
Bereits gewünschte Integration, früher als 1.8.0 vorgeschlagen. Vor Umsetzung konkrete Anforderungen mit Nutzer abstimmen. Ziel: bestehende Instanzen zuverlässiger erkennen, optional neue Instanzen erstellen/verwalten, passende Minecraft-Version und Loader aus Modanforderungen empfehlen, Start und Test unterstützen. Keine automatische Kontenanmeldung, kein unautorisierter Download von Minecraft/Java/Loader, keine riskanten Änderungen an bestehenden Instanzen. Offizielle Prism-Schnittstellen und tatsächliche Installationsstruktur prüfen. Erst ein kleiner sicherer Prototyp mit Testinstanz und Regressionstests.

## Weitere sinnvolle, noch nicht umgesetzte Ideen
- Eigenständige Update-Prüfung innerhalb von Recovery, mit verifiziertem Download, Rollback und eigener Versionsnummer. Heute kann Packsmith eine neuere Recovery-Kopie mitliefern.
- Windows-Explorer-Drag-and-drop erneut prüfen; nur nach realistischen Windows-Tests aktivieren. Dateiauswahl bleibt.
- Tiefere Quest- und Progressionsanalyse (FTB Quests, KubeJS, CraftTweaker) anhand konkreter installierter Versionen und realer IDs; keine pauschalen Kompatibilitätsversprechen.
- Weitere Performance-Messungen an realen großen Modpacks, gesamter Startzeit, RAM und Reaktionsfähigkeit. Synthetische Messungen nicht als reale Nutzerwerte ausgeben.
- Bei Bedarf gezielte Zugänglichkeits- und Designkorrekturen; keine Neuschreibung der stabilen UI ohne klaren Nutzen.

## Priorisierung
Stabilität, Datenintegrität, keine Zusatzkosten und Bedienbarkeit vor neuen Features. Bei Fehlern zuerst Hotfix und Regressionstest. Release-Gate aus AGENTS.md ist verbindlich. Roadmap bei jeder neuen Nutzerentscheidung aktualisieren.
