# Packsmith · Minecraft Studio

Eine lokale, deutschsprachige Desktop-Anwendung zur Verwaltung und KI-gestützten Bearbeitung von Minecraft-Modpacks. Der Quellcode ist vollständig enthalten. Keine Installation von Python-Paketen nötig, keine Cloud-Anmeldung für die lokalen Funktionen.

## Aktueller Projektstand und Entwicklung

**Stabile Version: [1.9.7](https://github.com/Tortugagames/Packsmith/releases/tag/v1.9.7) (Stand 2026-12-04).** Die folgenden Dokumente sind der aktuelle Einstieg; ältere README-Abschnitte enthalten historische UI- und Update-Beschreibungen, die durch spätere Versionen ersetzt wurden.

- [AGENTS.md](AGENTS.md) – Entwicklungsvorgaben und verbindliches Release-Gate
- [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md) – Architektur, Bedienung und Datengrenzen
- [ROADMAP.md](ROADMAP.md) – zukünftige Entwicklung
- [CHANGELOG.md](CHANGELOG.md) – veröffentlichte Versionen
- [KNOWN_ISSUES.md](KNOWN_ISSUES.md) – Fehlerhistorie und Grenzen
- [DESIGN.md](DESIGN.md) – Designsystem und UI-Regeln

## Schnellstart unter Windows

1. ZIP **vollständig entpacken** (nicht aus dem ZIP heraus starten).
2. Falls nötig, Python **3.11 oder neuer** mit Tcl/Tk von https://www.python.org/downloads/windows/ installieren. Bei der Installation den Python Launcher bzw. „Add Python to PATH“ aktivieren. Python 3.12 oder 3.13 sind geeignete Optionen.
3. `START-WINDOWS.bat` doppelklicken. Alternativ PowerShell im entpackten Ordner öffnen und `py -3 Packsmith.py` ausführen.
4. Über **Ordner…** den Minecraft-Instanzordner auswählen, der direkt `mods`, `config` usw. enthält. Die Auswahlliste erkennt einige übliche Launcher-Ordner automatisch. Bei individuellen Installationsorten den Pfad manuell auswählen.
5. Minecraft-Version und Loader kontrollieren bzw. eintragen (z. B. `1.21.1` und `neoforge`). Die Erkennung aus vorhandenen Launcher-Metadaten ist nicht immer möglich. Unter Einstellungen → Modpack **Speichern** klicken.
6. Zum Einstieg Minecraft schließen und zunächst den Assistenten oder Tab **Mods** ausprobieren. Noch besser: zuerst an einer Kopie deiner Instanz testen.

Die Anwendung benötigt keine Administratorrechte. Auf Linux/macOS kann man `python3 Packsmith.py` verwenden, sofern Python 3.11+ und Tk installiert sind. Windows ist das primäre Ziel, aber ein nativer Windows-Test konnte bei der Erstellung nicht durchgeführt werden.

## Neu in 1.4.0: ChatGPT-Anmeldung

Packsmith nutzt ausschließlich die offizielle Sign-in-with-ChatGPT-Plannutzung. Keine KI-API-Schlüssel, keine alternative kostenpflichtige KI-Route. Lokale Funktionen und Modquellen bleiben nutzbar. Anmeldung über den Systembrowser, OAuth mit PKCE und validierter Identität. Unter Windows schützt DPAPI die Anmeldedaten im lokalen Datenordner; unter Unix gelten Besitzer-Dateirechte (0600). Die Anmeldung ist separat von der Programmversion. Die Integration folgt der offiziellen Vorschau-Schnittstelle; echte Kontoanmeldung und Modellkompatibilität müssen am Nutzerkonto geprüft werden.

## Neu in 1.3.0: Interface

- Ivory/Sand als Standard, Sage für Hover und Auswahl; dunkles Forest-Theme unter Einstellungen → Darstellung.
- Sechs Bereiche in der Seitenleiste: Assistent, Mods, Dateien, Änderungen, Verlauf, Einstellungen. Katalog und Diagnose bleiben als KI-Werkzeuge verfügbar.
- Einmalige, widerrufbare Dateifreigabe pro Instanz und ChatGPT-Konto. Relevante Configs, Scripts und Logs können danach selbstständig gelesen und an den Anbieter übertragen werden. Dateischreibvorgänge bleiben bestätigungspflichtig.
- Modrinth ist ohne persönlichen Schlüssel nutzbar; CurseForge optional über eigenen API-Key.
- Unter Windows startet Packsmith über pythonw.exe ohne dauerhaftes Konsolenfenster und erstellt eine Startmenü-Verknüpfung mit eigenem Icon. Manuell erneut erstellen unter Einstellungen → Windows. Der alte BAT-Starter bleibt für Erststart und Update-Kompatibilität erhalten.
- Gespeicherte Daten und Schlüssel bleiben bei Updates erhalten. Das alte Hell/Dunkel-Theme wird auf Ivory migriert; Forest ist alternativ auswählbar.

## Updates (ab 1.1.0)

Einmalig von 1.0.0: Packsmith vollständig schließen, diese ZIP entpacken und den Inhalt des enthaltenen Ordners `Packsmith` in den bisherigen **Programmordner** kopieren. Vorhandene Programmdateien ersetzen, nicht den Minecraft-Ordner. Falls noch nicht installiert, normal entpacken und starten. Version 1.0.0 konnte Chats nicht auf die Festplatte speichern; einen noch offenen Chat bei Bedarf vorher kopieren. Einstellungen und Modpack-Backups liegen außerhalb des Programms.

Ab 1.1.0: oben **Updates** anklicken. Die Update-Quelle `Tortugagames/Packsmith` ist ab 1.1.1 voreingestellt. **Nach Updates suchen** wählen. Nur stabile Releases mit Versionsnummern `v1.2.0` usw. werden unterstützt. Die Anwendung zeigt Versionsnummer und Release-Notizen an; erst nach Bestätigung wird heruntergeladen und installiert. Das Programm startet anschließend neu. Alternativ **ZIP manuell installieren…** verwenden; damit ist kein GitHub-Konto oder Netzwerk nötig. Vorher andere Packsmith-Fenster schließen, Änderungen anwenden oder verwerfen und ungesendete Nachrichten sichern.

GitHub veröffentlichen: https://github.com/Tortugagames/Packsmith/releases öffnen. Unter Releases > Draft a new release einen Tag entsprechend der Version erstellen (z. B. `v1.1.1`), die fertige Datei `Packsmith-1.1.1.zip` und die gleichnamige `.zip.sha256` als Release-Assets hinzufügen. Als stabile Release veröffentlichen. Keine persönlichen Dateien, Mods, Schlüssel oder Chatverläufe hochladen. Für spätere Versionen dieselbe Struktur und eine höhere Versionsnummer verwenden. Die ZIP-Datei ist bereits eine vollständige Distribution; nicht das automatisch erzeugte GitHub-Quellcode-Archiv verwenden.

Der Updater prüft Version, SHA-256 und das Dateimanifest und kompiliert Python-Dateien vor der Installation auf Syntaxfehler. Er ersetzt nur verwaltete Programmdateien, entfernt veraltete verwaltete Dateien und lässt unbekannte Dateien unangetastet. Vorherige Programmdateien werden nur temporär gesichert; bei Erfolg werden ZIP und Sicherung gelöscht. Bei einem normalen Schreibfehler wird zurückgerollt; bei Absturz/Stromausfall kann eine temporäre Sicherung mit `restore.json` zur manuellen Wiederherstellung verbleiben. Der Updater prüft keine kryptografische Herausgebersignatur: Das Repository muss vertrauenswürdig sein. Eine Prüfsumme schützt vor beschädigten Downloads, nicht vor einem kompromittierten Repository. Ab 1.2.0 verhindert eine pro Benutzer gehaltene Dateisperre parallele Schreibzugriffe; ein Import-Selbsttest der neuen Version wird vor dem Aufräumen ausgeführt. Bei fehlgeschlagenem Selbsttest wird zurückgerollt. Windows- und Linux-Tests laufen vor jeder Veröffentlichung in GitHub Actions. Ein vollständiger Updatevorgang auf dem eigenen PC muss weiterhin praktisch geprüft werden.

**Dauerhafte Daten:** `%LOCALAPPDATA%\Packsmith\settings.json`, `chats/` (Chatverläufe pro Instanzpfad), `backups/` (Modpack-Transaktionen), Minecraft-Instanzen in ihren Launcher-Ordnern. Keiner dieser Orte gehört zum Update-Paket. ChatGPT-Anmeldedaten liegen in chatgpt-session.bin außerhalb des Programmordners und werden unter Windows per DPAPI geschützt. CurseForge-Schlüssel können weiterhin in der Windows-Anmeldeinformationsverwaltung gespeichert werden. Alte KI-API-Schlüssel und Umgebungsvariablen werden nicht mehr verwendet; alte Verbrauchsdaten werden nicht gelöscht. Chatdaten werden lokal im Klartext gespeichert. Ab 1.1.1 bleiben auch manuell ausgewählte Instanzen mit Minecraft-Version und Loader in den Einstellungen gespeichert. Andere Packsmith-Instanzen nicht gleichzeitig auf dieselben Daten schreiben lassen.

## Der KI-Assistent

Die KI ist optional. Modverwaltung, Texteditor, Backups, lokale Diagnose und Modrinth-Suche funktionieren ohne ChatGPT-Anmeldung. Modrinth-Suche/Downloads benötigen Internet; die übrigen genannten lokalen Funktionen benötigen es nicht.

### ChatGPT einrichten

1. Einstellungen → KI & Quellen → Continue with ChatGPT anklicken. Im offiziellen Browserfenster anmelden und die Verwendung deines ChatGPT-Plans erlauben.
2. In https://chatgpt.com/settings/usage die Credit-Nutzung für Apps und automatische Credit-Käufe deaktivieren, falls verfügbar. Packsmith kann diese Kontoeinstellungen nicht automatisch prüfen oder ändern.
3. In Packsmith die Credit-Sperre bestätigen. Erst dann werden KI-Anfragen zugelassen.
4. Ein Modell aus der Kontoliste wählen. Modell- und Werkzeugverfügbarkeit hängen vom Konto und der Vorschau-Schnittstelle ab.
5. Im Assistenten eine Nachricht senden. Bei Erreichen eines Nutzungslimits stoppt der laufende Auftrag ohne automatische Wiederholung. Erst nach Prüfung des verfügbaren Kontingents und erneuter Bestätigung kann ein neuer Auftrag gestartet werden.

Ein ChatGPT-Plan wird über die offizielle OAuth-Responses-Schnittstelle genutzt. Packsmith kauft keine Credits und verfügt über keinen alternativen KI-Abrechnungspfad. Wenn ChatGPT die Verwendung gekaufter Credits erlaubt, können diese serverseitig trotzdem genutzt werden. Deshalb ist die Credit-Einstellung im Konto entscheidend.

Im Assistenten wird ein Auftrag durch Werkzeugaufrufe bearbeitet. Er kann installierte Mods und Metadaten ansehen, Dateipfade ermitteln, kompatible Projekte suchen, Mods samt Abhängigkeiten herunterladen, aktivieren/deaktivieren und Textänderungen vormerken. Er kann keine Shell-Befehle ausführen, deine Welt bearbeiten oder Änderungen selbst bestätigen. Chats werden pro Instanz lokal gespeichert und sind über „Chatverlauf…“ wieder auswählbar. Der Kontext bleibt auf die jüngsten sechs abgeschlossenen Dialogpaare des ausgewählten Chats beschränkt. Gespeichert wird Klartext, nicht verschlüsselt; keine Schlüssel, Passwörter oder privaten Informationen eingeben. Es gibt maximal zehn Modellanfragen pro Auftrag; lange Arbeiten deshalb in Abschnitte gliedern.

Beispiele:

- „Prüfe meine Modliste auf fehlende Abhängigkeiten und inkompatible Loader. Ändere nichts.“
- „Suche drei Performance-Mods für meine Minecraft-Version. Stelle eine Liste zusammen und merke nur den sinnvollsten zur Installation vor.“
- „Untersuche latest.log auf Mixin-Konflikte und schlage kleine, rückgängig machbare Testgruppen vor.“
- „Lies meine vorhandenen KubeJS-Skripte. Erstelle ein Rezept, bei dem der folgende Gegenstand mit Create hergestellt wird. Verwende nur bestätigte Item-IDs.“
- „Prüfe die Struktur meines vorhandenen FTB-Quests-Ordners. Entwirf zunächst fünf Einstiegsquests und merke die notwendigen SNBT-Dateien zur Prüfung vor.“
- „Stelle ein Modpack-Konzept für Pixelmon und Create zusammen, suche passende Mods, aber installiere zunächst nichts.“

Für ein komplett neues Modpack zuerst eine leere, zur Zielversion passende Instanz in deinem Launcher erstellen und diese öffnen. Packsmith verwaltet Inhalte der Instanz, installiert aber **nicht selbst Java, Minecraft, den Modloader oder einen Launcher** und erstellt auch keine authentifizierte Launcher-Instanz.

### Nutzung und Limits

ChatGPT verwaltet das Kontingent. Unter Einstellungen → KI & Quellen → Nutzung verwalten gelangst du zu den offiziellen Nutzungseinstellungen. Das alte USD-Monatsbudget entfällt; alte Verbrauchsdaten bleiben lokal erhalten.

## Tabs und Funktionen

| Tab | Funktion |
| --- | --- |
| Assistent | KI-Chat mit Werkzeugzugriff, getrennt von tatsächlichen Änderungen |
| Mods | JAR-Metadaten, Suche, Mod-IDs, Versionen, Loader, Aktivierungsstatus, Deaktivierung, Entfernung, manueller JAR-Import, Modlistenexport (JSON/TXT) |
| Katalog | Modrinth und CurseForge, Mod-/Shader-/Resourcepack-Suche, Versionsauswahl, rekursive Pflichtabhängigkeiten, Download-Prüfsummen, Vormerken statt sofortiger Installation |
| Dateien | Erlaubte Textdateien öffnen, bearbeiten, neu anlegen, Änderungen vormerken, JSON-/TOML-Syntaxprüfung |
| Diagnose | Lokale Hinweise zu doppelten Mod-IDs, Loadern, Abhängigkeiten und typischen Crashmustern, Log-/Crashreport-Auswahl, Bericht kopieren |
| Änderungen | Vorschau der geplanten Änderungen, Zeilendiff, Hash-/Dateigrößeninformationen für Archive, alles verwerfen, bewusst bestätigen |
| Backups | Transaktionsverlauf, Backup-Ordner öffnen, vorherigen Zustand wiederherstellen |
| Start & Test | Eigenen Launcher-Befehl hinterlegen, expliziter Teststart, Prozessstatus und anschließende Logauswertung |
| Einstellungen | ChatGPT-Anmeldung, Konten, Modelle, Modquellen, Darstellung, Launcher und Windows |

### CurseForge

Für Modrinth ist kein API-Key erforderlich. CurseForge erfordert einen eigenen offiziellen API-Key (`x-api-key`); Beantragung und Zugriff siehe https://docs.curseforge.com/rest-api/. Trage den Key in Setup ein und klicke optional „Sicher speichern“ oder setze `CURSEFORGE_API_KEY` als Umgebungsvariable. Wenn ein Mod-Autor Drittanbieterdownloads untersagt, wird der Download abgebrochen, nicht umgangen. Lade den Mod in diesem Fall aus einer erlaubten Quelle und verwende **JAR importieren…**.

Suchergebnisse und Versionen werden nach Minecraft-Version und bei Mods nach Loader gefiltert. Bei Shadern/Resourcepacks ist zusätzlich selbst zu prüfen, ob der passende Shader-Loader bzw. die Pack-Version unterstützt wird. Pflichtabhängigkeiten werden über die veröffentlichten API-Metadaten aufgelöst. Die Auflösung ist kein vollständiger Constraint-Solver: optionale, eingebettete, inkompatible und virtuelle Abhängigkeiten, spezielle Versionsbereiche, Client-/Server-Seiten und komplexe Mixin-Konflikte können zusätzliche manuelle Prüfung erfordern. Bestehende JARs mit derselben Mod-ID werden nicht blind überschrieben. Zum Update alte JAR zur Entfernung vormerken, dann neue Version zur Installation vormerken und den gemeinsamen Plan prüfen.

### Configs, KubeJS, CraftTweaker und FTB Quests

Die KI kann vorhandene Dateien lesen (nach Freigabe) und neue Textdateien erstellen oder bestehende bearbeiten. Unterstützt sind beispielsweise JSON, TOML, CFG, JavaScript, ZenScript, SNBT, YAML, Properties und Text. KubeJS- und Quest-Syntax hängt von der installierten Minecraft-/Mod-Version ab. Packsmith enthält keinen eigenen FTB-Quest-Compiler und keine Minecraft-Laufzeit. Daher muss die erzeugte Quest-/Rezeptdatei im Spiel getestet werden. Die KI kann auch Quellcode als Chatantwort erzeugen, aber Packsmith enthält kein Gradle-Modentwicklungsprojekt und kompiliert keine eigenen Java-Mods.

### Änderungen und Backups

Schließe Minecraft und möglichst den Launcher vor der Anwendung. Änderungen werden zunächst nur im RAM vorgemerkt. Heruntergeladene Archive werden vor dem Vormerken gegen die vom Anbieter veröffentlichten Prüfsummen geprüft (das ist kein Virenscan). Manuell importierte JARs werden nur auf gültiges Archivformat geprüft, nicht auf Herkunft oder alle Abhängigkeiten.

Unter **Änderungen** den Diff bzw. Dateiplan kontrollieren. Erst **Anwenden & sichern** schreibt die Dateien. Vorhandene Dateien werden in ein Backup kopiert. Der ursprüngliche Datei-Hash wird nochmals kontrolliert, damit zwischenzeitliche Änderungen nicht still überschrieben werden. Bei einem normalen Schreibfehler wird versucht, bereits durchgeführte Änderungen automatisch zurückzusetzen. Bei einem Prozessabsturz kann ein `prepared`-Backup im Verlauf erscheinen und manuell wiederhergestellt werden. Wiederherstellung bricht ab, wenn Dateien seitdem in anderer Weise verändert wurden. Backups sind lokal unter `%LOCALAPPDATA%\Packsmith\backups` auf Windows. Backups enthalten ggf. private Configs und bleiben erhalten, bis du sie manuell löschst. Sie decken nur geänderte Dateien ab, **keine Welt-, Launcher- oder vollständigen Instanzbackups**. Vor großen Änderungen unbedingt eine eigene Instanzkopie anlegen.

Der Plan bleibt bei einem KI-/Netzwerkfehler erhalten, falls vorher andere erfolgreiche Werkzeugaufrufe Änderungen vorgemerkt haben. Ein einzelner fehlgeschlagener Downloadplan hinterlässt keine Teilinstallation. Schließen oder Instanzwechsel verwirft nach Rückfrage ungesicherte Pläne.

### Teststart

Im Tab **Start & Test** `Programm auswählen…` verwenden, um die ausführbare Datei des Launchers zu wählen. Bei einer erkannten Prism-Instanz wird das Startargument automatisch vorgeschlagen. Sonst kannst du den Befehl als JSON-Array bearbeiten. Beispiel für Prism Launcher (Pfad und Instanznamen anpassen):

```json
["C:/Program Files/PrismLauncher/prismlauncher.exe", "--launch", "MeinPack"]
```

Für Launcher, die keine passenden Startargumente anbieten, öffne den Launcher normal und starte die Instanz manuell. Nach dem Startversuch **Log auswerten** wählen. Packsmith kann den Prozessstart und Exit-Code beobachten, aber nicht verlässlich erkennen, ob ein Launcher Minecraft in einem separaten Prozess gestartet hat oder ob das Hauptmenü erreicht wurde. Ein Exit-Code 0 ist deshalb kein Nachweis für eine erfolgreiche Modpack-Prüfung.

## Bedienbarkeit

- Dunkles Design als Standard, helles Design in Setup; beide mit Textstatus und sichtbaren Bedienelementen.
- Schriftgröße 10–20 pt. Bei großen Schriftgrößen das Fenster ggf. maximieren.
- Tastatur: `Strg+O` Instanzordner wählen, `Strg+R` Modliste aktualisieren, `Strg+Enter` Nachricht senden, `Strg+Shift+P` Änderungen öffnen, `Alt+1` bis `Alt+9` zwischen Tabs wechseln. `Tab` / `Shift+Tab` für den Fokus; in Auswahldialogen `Enter` bestätigen, `Esc` abbrechen.
- Lange Netzwerkoperationen und Mod-Scans laufen im Hintergrundthread des Desktopprogramms. Eine Statusleiste zeigt Aktivitäten an; während kritischer Operationen sind Schreib-/Aktionsbuttons gesperrt.
- Diagnose- und Modlistenexport erleichtern das Teilen von Fehlermeldungen. Vor dem Teilen den Inhalt auf private Daten überprüfen.

## Datenschutz und Grenzen

Die KI nutzt deinen ChatGPT-Plan über die offizielle OpenAI-Schnittstelle. Mit einem Chat-Auftrag können Modnamen, Dateipfade, Metadaten und Suchanfragen an diesen Anbieter übertragen werden. Das Lesen von Datei- und Log-Inhalten durch die KI ist standardmäßig deaktiviert und muss im Assistenten ausdrücklich freigegeben werden. Ein einfacher Filter schwärzt einige häufige Schlüssel-/Tokenmuster, bietet aber **keinen vollständigen Datenschutz**. Bei erkannten sensiblen Werten verweigert Packsmith die KI-Überschreibung einer vorhandenen Datei. Gib keine Zugangsdaten oder privaten Inhalte frei. Anmeldetoken werden nicht in die Modellnachricht eingefügt und nicht in settings.json gespeichert. Mod-Downloads stammen von den APIs der jeweiligen Anbieter, JARs und generierte Skripte können jedoch ausführbaren Code enthalten; sie werden nicht auf Schadsoftware geprüft. Prüfe jede Änderung, insbesondere generierten JavaScript-/ZenScript-Code, selbst.

Die Anwendung ist eine erste funktionsfähige Implementierung, keine offizielle Integration mit Modbot.gg. Keine garantierte universelle Kompatibilität, keine automatische Behebung sämtlicher Crashursachen, kein vollständiger Dependency-/Versionsresolver, keine Live-Ausführung echter Minecraft-Tests innerhalb der Entwicklungsumgebung. Datenübertragung zu Modrinth/CurseForge findet bei Katalogabfragen statt. Lokale Dateifunktionen bleiben ohne KI verwendbar.

## Entwicklung und Tests

```text
Packsmith.py                Einstiegspunkt
START-WINDOWS.bat           Start per Doppelklick
packsmith/core.py           Instanzen, Metadaten, Änderungssystem, Backups
packsmith/services.py       Katalog-APIs und KI-Werkzeuge
packsmith/ui.py             Tkinter-Desktopoberfläche
packsmith/__init__.py       Versionsnummer
packsmith/updater.py        Update-Prüfung, Installation und Rollback
packsmith/chats.py          Lokaler Chatverlauf
release-manifest.json       Verwaltete Programmdateien und Prüfsummen
tests/test_updates.py       Update- und Chatverlauf-Tests
tests/test_packsmith.py     Automatisierte Tests
```

Im Projektordner:

```powershell
py -3 -m unittest discover -s tests -v
```

In Version 1.0.0 liefen 16 unterschiedliche automatisierte Tests mit Python 3.13 auf Linux erfolgreich: Backup/Restore, Pfadschutz, Symlinks, JSON, konkurrierende Dateiänderungen, Rollback bei Schreibfehler, Mod-Toggle, Metadatenprüfung, Erkennung, Logs, Modrinth-Abhängigkeiten, falsche Download-Hashes, CurseForge-Auflösung, KI-Tool-Loop und Dateifreigabe. Die Netzwerk- und KI-Antworten wurden simuliert. Zusätzlich wurde die Tk-Oberfläche unter einem virtuellen Display gestartet und die Änderungsvorschau geprüft. Die ursprünglichen Tests simulierten KI-Antworten. Die reale ChatGPT-Anmeldung für Version 1.4.0 muss weiterhin praktisch geprüft werden.

Offizielle API-Referenzen:
- https://docs.modrinth.com/api/operations/searchprojects/
- https://docs.modrinth.com/api/operations/getprojectversions/
- https://docs.curseforge.com/rest-api/
- https://platform.openai.com/docs/api-reference/chat

Version 1.1.0 ergänzt acht automatisierte Tests für Versionsvergleich, Repository-Eingabe, simulierte GitHub-Antworten und Download-Hashes, Archivschutz, Installation, Rollback, Schutz unverwalteter Dateien und Chat-Persistenz. Alle 24 Tests bestanden unter Linux.

## 1.5.0 – Review & Wissen

Änderungskarten mit Modnamen, Quellen, lokalen PNG-Icons, Details, Mehrfachauswahl, selektivem Verwerfen und Anwenden. Zusammengehörige Installationen und Mod-Umschaltungen bleiben atomar. Chat-Aktionsbuttons bestätigen die exakte aktuelle Vorschau. Minecraft und Launcher vor dem Anwenden schließen. Verlaufskarten lesen vorhandene Backup-Manifeste; alte Backups ohne Metadaten zeigen Dateinamen. Projektinfos und Galerielinks, offizielle Dokumentationen (KubeJS, CraftTweaker, FTB Quests, Forge, NeoForge, Fabric, Quilt, Datapacks), Performance- und Technikhinweise sowie öffentliche GitHub-Issue-Suche. Externe Recherche ist versionsabhängig und keine Kompatibilitätsgarantie. Reddit: nur Suchlinks, keine automatisierte Massenerfassung ohne Reddit-Freigabe. Icons sind best effort (PNG, begrenzter Cache); andere Formate zeigen Ersatzsymbol. Keine zusätzliche KI-Abrechnung.

## 1.5.1 – Online-Wissen und unabhängige Modauswahl

Die optionale Websuche nutzt die bestehende ChatGPT-Plananmeldung. Sie kann offizielle Dokumentationen und indexierte Community-Beiträge (auch Reddit) recherchieren, sofern Modell und Konto dies unterstützen. Keine zusätzliche KI-API, keine Reddit-Massensammlung. Bei fehlender Unterstützung werden lokale Dokumentationswerkzeuge genutzt; tatsächliche Webquellen werden als solche angezeigt. Die Quellen sind versionsabhängig und Erfahrungsberichte keine bestätigten Regeln. In Einstellungen → KI & Quellen kann die Webrecherche deaktiviert werden.

Einzelne Downloads können verworfen oder separat angewendet werden. Vor dem Anwenden prüft Packsmith bekannte Pflichtabhängigkeiten des Downloadplans. Mod-Umschaltungen bleiben ein zusammengehöriger Vorgang. Chat-Aktionsbuttons beziehen sich auf die neuen Vorschläge des aktuellen Auftrags. Bildmetadaten der letzten Antwort bleiben im Chatverlauf erhalten.

## 1.6.0 – Studio Refinement

Formatierte Chatantworten mit Markdown-Fettdruck, Überschriften, Listen, Code und Tabellen. Enter sendet, Shift+Enter erzeugt eine neue Zeile. Chats können einzeln nach Bestätigung gelöscht werden. Standardfont größer, Schriftart und Stärke einstellbar. Mod-Karten mit Namen aus JAR-Metadaten, eingebetteten PNG-Logos, Mehrfachauswahl und sicheren vormerkbaren Aktionen. Optionale Modrinth-Bildsuche über exakte SHA-1-Prüfsummen für die sichtbaren Mods; Cache jeweils maximal 150 PNGs. Instanzversion und Loader werden aus vorhandenen lokalen Metadaten oder expliziten Logangaben erkannt, sonst als unbekannt angezeigt. Dateien-Tab und Launcher-/Windows-/Modpack-Unterseiten entfernt; lokale Agent-Werkzeuge und vorhandene Startmenü-Verknüpfungen bleiben. Neue Modpack-Referenzen sowie dynamische Modpack-Suche und Projektinfos über Modrinth bzw. optional CurseForge; keine vollständige Kopie fremder Questbücher. Prism-Integration zum Erstellen und Starten von Instanzen ist noch nicht enthalten.

## 1.6.1 – Antwort-Hotfix

SSE-Ausgabeelemente und sichtbare Textfragmente werden bis zur erfolgreichen Abschlussmeldung gesammelt und mit dem finalen Ergebnis zusammengeführt. Keine Teil-Werkzeugaufrufe und keine automatische Wiederholung leerer Antworten. Alte leere Ersatzantworten bleiben sichtbar, werden aber nicht mehr als Gesprächskontext verwendet. Bei leerer Ausgabe entsteht eine lokale response-diagnostic.json mit Ereigniszählern und Ausgabetypen, ohne Inhalte oder Zugangsdaten.

## 1.7.0 – Chat Experience

Rundere Bedienelemente, fünf Themes (Ivory, Midnight, Clay, Glacier, Lavender); Forest-Einstellungen werden zu Midnight migriert. Selektierbare Nachrichten und Tabellenzellen, Scrollen über Tabellen, Kopierfunktionen, Chat-Seitenleiste mit Umbenennen/Löschen, Modellwahl im Chat, wachsendes Eingabefeld und ausdrückliches erneutes Senden. Live-Text mit Scrollen nur am unteren Ende. Stoppen unterbricht einen aktiven HTTP-Lesevorgang soweit möglich, verhindert weitere Aufrufe und stellt den vor dem Auftrag bestehenden Änderungsvorschauzustand wieder her; ein laufender lokaler oder externer Werkzeugschritt muss gegebenenfalls erst zurückkehren. Bereits verbrauchtes Kontingent wird nicht erstattet. Fortschritt basiert auf gemessenen Dateibytes und abgeschlossenen Werkzeugen, Modellphasen bleiben unbestimmt. Anhänge: bis zu vier ausgewählte Textdateien oder PNG/JPEG/WebP, 6 MiB gesamt; Zustimmung vor Übertragung, keine dauerhaft gespeicherten Rohdaten. Windows-Explorer-Drop ist best effort, Dateiauswahl bleibt verfügbar. Bildunterstützung hängt vom Modell/Konto ab. Keine Bearbeitung gesendeter Nachrichten, keine zusätzliche KI-Abrechnung.

## 1.7.1 – Startup recovery

Avoid nested Tk text windows when loading chat history. Recent 16 messages displayed first, older messages available in increments; original chats preserved. Windows uses native ttk buttons temporarily instead of image-backed surfaces; experimental Explorer drop is disabled by default (file picker remains). Hidden Mods and history cards are not built at startup. Saved instance opens after main UI creation, and `--safe-mode` skips auto-opening. This mitigates the reported Windows freeze; exact cause requires confirmation on the affected PC. Table rendering is temporarily lightweight selectable text; copy selected content or the last answer. Manual recovery: close Packsmith and extract the release ZIP into its existing program folder, replacing program files only; never remove LOCALAPPDATA/Packsmith.

## 1.7.2 – Packsmith Recovery

Eigenständige Recovery-Anwendung: `Packsmith-Recovery.pyw` aus GitHub Releases herunterladen und öffnen (Python 3.11+ mit Tkinter). Programmordner auswählen, Versionen laden, Zielversion auswählen und Vorschau bestätigen. Startmenü-Verknüpfung installiert eine unabhängige Kopie in `%LOCALAPPDATA%/Packsmith-Recovery`. Recovery prüft SHA-256 und das Release-Dateimanifest, erkennt historische offizielle Dateien per Git-Blob-Hash, sichert abweichende Zieldateien und entfernt nur zugeordnete alte Programmdateien. Unbekannte Dateien bleiben bestehen; abweichende Zieldateien erfordern Bestätigung. Repair, Upgrade, Downgrade, Offline-ZIP (mit separater .sha256), Integritätsprüfung, sicherer Start ab 1.7.1 und Wiederherstellung unterbrochener Transaktionen. Packsmith vor der Installation schließen; gemeinsame Prozesssperre. Interne Updates ab 1.7.2 nutzen denselben Recovery-Installer. Datenordner und Minecraft-Instanzen bleiben unberührt (gemeinsame Lockdatei ausgenommen); alte Programme können neuere Datenformate anders interpretieren. Versionen vor 1.4.0 enthalten eine separate kostenpflichtige KI-API und werden von Recovery nicht gestartet. 1.7.0 hat einen bekannten Windows-Startfehler. Import-Selbsttest ist kein vollständiger GUI-Starttest. Keine neue KI-Abrechnung.

## 1.7.3 – Chat Studio

Abgerundete Buttons und dezente Kartenrahmen, ruhiger Chat mit rechtsbündigen eigenen Nachrichten, ausgerichtete und umbrochene Texttabellen, Kontextmenü für das Kopieren von Nachrichten, Tabellen (TSV) und Code, direkter Sprung ans Chatende. Eine native Textfläche ohne eingebettete Fenster bleibt erhalten. Nur die letzten 16 Nachrichten werden initial gerendert; ältere lassen sich nachladen. Live-Text folgt nur am unteren Ende. Kompatibilitätsmodus unter Darstellung und sicherer Start über Recovery aktivieren die schlichtere Darstellung. Windows-Drag-and-drop bleibt standardmäßig deaktiviert. KI-Anbindung, Recovery und Datenformate unverändert.

## 1.7.4 – Soft Studio

Sichtbar gerundete, kompaktere Schaltflächen mit expliziten Eckfarben, abgerundete Modpack- und Navigationsbereiche, größerer Radius für Chat und Eingabe, dezente Karten und ein runder Arbeitsstatus. Eigene kurze und mittellange Nachrichten erscheinen als tatsächlich geformte Chatblasen, aufgebaut aus kleinen Bildstreifen in der bestehenden nativen Textfläche; keine verschachtelten Textfelder. Text bleibt auswählbar, das Kontextmenü kopiert die ursprüngliche Nachricht unverändert. Lange oder komplexe Nachrichten und der Kompatibilitätsmodus verwenden die schlichte Darstellung. KI, Datenformate, Recovery und Updateverfahren unverändert. Windows-Drag-and-drop weiterhin nicht standardmäßig aktiv.

## 1.7.5 – Performance

Mod-Metadaten werden anhand von Dateigröße, Zeitstempeln und Dateiidentität zwischengespeichert (maximal 4096 Arbeitsspeichereinträge und acht lokale Instanzcaches). Neue, entfernte, umbenannte oder geänderte Dateien werden berücksichtigt; Neu laden/Ctrl+R erzwingt die erneute Analyse. Cache ist kein kryptografischer Integritätsnachweis. Chat und Modliste werden im Worker geladen, lokale Modlogos bei sichtbarer Modseite im Worker extrahiert, Tk-Bilder begrenzt wiederverwendet. Markieren aktualisiert vorhandene Buttons; Suche wartet 180 ms nach der letzten Eingabe. Versteckte Änderungs-/Verlaufskarten werden erst beim Öffnen erzeugt. Chat hängt Nachrichten inkrementell an, sofern Seitenanfang, Breite, Theme und Schrift unverändert bleiben; sonst regulärer Neuaufbau. Animierter eigener Grasblock ersetzt die allgemeine Statusanzeige, mit einem Timer nur während Aufgaben. KI, Datenformat und Recovery unverändert. Benchmarks verwenden synthetische Modarchive und Nachrichten; Ergebnisse erscheinen in den CI-Protokollen. Keine Aussage über die Geschwindigkeit des KI-Dienstes.

## 1.8.0 – Prism Studio

Neuer Workspace „Modpacks“ mit Prism-Übersicht, automatisch erkannten bzw. manuell konfigurierten Launcher-/Daten-/Instanzpfaden und Unterstützung für portable Installationen. Bestehende Instanzen öffnen, starten und neue/geänderte Test-Logs auswerten. Kein Zugriff auf Microsoft-Konten oder Launcher-Zugangsdaten.

### Neues Modpack erstellen
1. Modpacks → Verbinden: bei Bedarf Prism-Programmdatei, Launcher Root und Instanzordner auswählen. Den Instanzordner in Prism selbst konfigurieren; Start/Installation verweigern widersprüchliche Pfade. Prism Launcher muss installiert sein.
2. Neues Modpack: Namen, optional Minecraft-Version/Loader/Loader-Version und gewünschte Modrinth-Slugs bzw. cf:ID eingeben. Mods suchen oder optional ein KI-Konzept mit dem bereits ausgewählten Modell entwerfen (eine ausdrücklich bestätigte Plananfrage; keine zusätzliche API oder automatische Wiederholung).
3. Plan prüfen: gemeinsame veröffentlichte Mod-Versionen und Prism-Loader-Metadaten abgleichen, Pflichtabhängigkeiten auflösen, Konflikte und Mehrfachdateien prüfen. Automatik bevorzugt neueste gemeinsame stabile Minecraft-Version; Loader/Version lassen sich explizit vorgeben. CurseForge erfordert optionalen Katalogschlüssel sowie explizite Minecraft-/Loader-Auswahl.
4. Exakte Dateiliste und Zielordner überprüfen. Prism vollständig schließen und Bestätigen & erstellen. Downloads werden mit Anbieter-Hashes und JAR-Metadaten geprüft, in einem temporären Verzeichnis vorbereitet und in einen eindeutigen neuen Instanzordner übertragen. Bestehende Instanzen werden nicht überschrieben; bei Fehlern vor Bereitstellung entsteht keine sichtbare Instanz. Das abschließende instance.cfg macht den neuen Ordner sichtbar. Eine unterbrochene abschließende Bereitstellung kann einen unvollständigen neuen Ordner hinterlassen; dieser wird nicht blind gelöscht.
5. Die neue Instanz in Packsmith bearbeiten oder explizit über Prism starten. Minecraft/Java/Loader und Microsoft-Anmeldung verwaltet Prism selbst. Nach dem Start Test-Logs wählen; die lokale Auswertung vergleicht neue/geänderte Logdateien mit dem vor dem Start erfassten Zustand. Keine Garantie für einen erfolgreichen Spielstart oder alle Modkonflikte.

Grenzen: 16 gewünschte Projekte, 50 Installationsdateien, 160 MiB je Download und 1 GiB insgesamt; keine vollständige Constraint-/Mixin-/Client-Server-Auflösung, keine automatische Launcher-Installation, keine Kontodatenübernahme, keine Bearbeitung vorhandener Launcher-Konfigurationen. Unbekannte bzw. inkompatible Projekt-Slugs müssen angepasst werden. Prism-Format und Startargumente anhand offizieller Dokumentation und Metadaten geprüft; echte Launcher-/Minecraft-Starts und reale Kontoanmeldung erfordern praktische Tests.

Quellen: https://prismlauncher.org/wiki/getting-started/data-location/ ; https://prismlauncher.org/wiki/getting-started/command-line-interface/ ; https://github.com/PrismLauncher/meta-launcher ; https://github.com/PrismLauncher/PrismLauncher/blob/develop/launcher/minecraft/MinecraftInstance.cpp ; https://developers.openai.com/api/reference/resources/responses/methods/create .

Verifiziert: [Release 1.8.0](https://github.com/Tortugagames/Packsmith/releases/tag/v1.8.0), [CI 47183982113](https://github.com/Tortugagames/Packsmith/actions/runs/47183982113). Windows 112 bestanden/1 übersprungen; Linux 110 bestanden/3 übersprungen; alle elf neuen Prism-Tests bestanden. Netzwerk- und Launcher-Aufrufe simuliert, Dateisystem- und Tkinter-GUI-Tests ausgeführt. ZIP, Prüfsummen und Recovery-Assets hochgeladen. Reale Prism-/Minecraft-Starts auf Nutzer-PC noch offen.

## 1.8.1 – Chat & Theme Studio

- Modpacks → Neues Modpack: eigener Konzeptchat mit Folgefragen, Modellwahl und Stoppen. Version und Loader unter „Version & Loader“ optional einstellen. Modvorschläge prüfen, Plan ansehen, bestätigen. Nach erfolgreicher Erstellung wird der Konzeptchat samt Installationsplan als erster Chat des neuen Modpacks gespeichert; bestehende Chats bleiben erhalten. Bei Speicherfehler bleibt der Entwurf in der laufenden Anwendung erhalten.
- Alle sieben Themes: Ivory, Midnight, Clay, Glacier, Lavender, Obsidian, Deep Ocean. App-eigene Dialoge und klassische Tk-Widgets folgen der Palette; native Betriebssystem-Dateidialoge, Meldungsfenster und Titelleisten folgen ggf. dem Betriebssystem.
- Chat zeigt geladene öffentliche Modrinth-/CurseForge-Katalogbilder direkt im Nachrichtenverlauf, keine separaten Medienkarten unter dem Chat. PNG ohne Zusatzpaket, JPEG/WebP/GIF mit optional installiertem Pillow; nicht unterstützte, blockierte oder nicht erreichbare Bilder bleiben als Link bzw. ohne Vorschau. Ältere Bilder nur, soweit im lokalen Cache vorhanden. Keine Bildgenerierungs-API oder zusätzlichen Modellaufrufe. Maximal acht Bilddownloads pro Antwort, 4 MiB je Bild und 64 Dateien im Cache. Kompatibilitätsmodus bleibt textbasiert.
- Markdown-Tabellen, einfache horizontale Zahlenbalken (chart-Codeblock mit Beschriftung | Zahl), Ablaufdiagramme (flow-Codeblock, ein Schritt pro Zeile), kopierbare Texte. Charts zeigen die vom Modell angegebenen Zahlen, keine selbst gemessenen Werte.
- Fortschritt unten neben Grasblock; Arbeitsschritte separat aufrufbar. Animiertes Statussymbol am Assistenten während KI-Aufträgen. Antworten möglichst kurz und verständlich, Niveau 10. Klasse. Bestehende ChatGPT-Plananbindung unverändert; Folgefragen nutzen bis zu sechs abgeschlossene Dialogpaare im Konzeptchat. Keine automatische Wiederholung, keine neue KI-API. [Responses-Referenz](https://developers.openai.com/api/reference/resources/responses/methods/create).

Verifikation: [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47190813590) · [Release 1.8.1](https://github.com/Tortugagames/Packsmith/releases/tag/v1.8.1). Windows 117 bestanden/1 übersprungen; Linux 115 bestanden/3 übersprungen (je 118 Tests). Alle fünf neuen Regressionstests bestanden je Plattform; Publish erfolgreich und alle vier Assets als hochgeladen verifiziert. Reale Darstellung auf Nutzer-PC, echte CDN-Abrufe und KI-Antworten noch nicht praktisch geprüft.

## 1.8.2 – Workspace & Usability

- Studio-Navigation: Modpacks, Erstellen, Einstellungen; Assistent, Mods, Änderungen und Verlauf sind im geöffneten Modpack sichtbar. Manuelle Ordner können weiterhin über Modpacks geöffnet werden. Vorhandene Instanzen und Chatdaten bleiben erhalten. Startansicht ist die Modpack-Übersicht.
- Erstellen: gerundeter Konzeptchat, Modauswahl mit Karten und optionalen Logos, Minecraft-Versionsliste aus Prism, erweiterte Loader-/Projekt-ID-Felder, separate Planprüfung. Entwürfe (Formular, Chat und ungesendeter Text) werden lokal nach kurzer Eingabepause gespeichert. Planfreigaben werden nicht gespeichert; nach Neustart erneut prüfen. Entwurf löschen setzt nach Bestätigung alle Felder und den Chat zurück, löscht keine existierende Instanz.
- Planprüfung: pro Mod Name, Anbieter und Status; unbekannte Projekte werden nicht still ersetzt. HTTP-Fehler nennen den betroffenen Dienst, fehlerhafte Abhängigkeiten das Projekt. Keine Installation mit fehlerhaftem Plan. Technische Kennungen optional für CurseForge. Originale 404-Anfrage des Nutzers nicht bekannt; reale öffentliche Katalogprüfung und Regressionstests bestanden.
- Größere Buttons, stärker gerundete Karten, alle sieben Themes. Lokale Grafikdarstellung in der nativen Chatfläche: chart (Balken), pie (Ring), line (Linie) als begrenzte Grafikbilder mit auswählbaren Beschriftungen; flow (Karten/Pfeile) und graph (verzweigte gerichtete, azyklische Knoten mit nummerierter Legende); Tabellen mit abgesetzter Kopfzeile und Trennlinie. Kopiermenü erhält Quelldaten, schlichte Darstellung bleibt. Kein HTML-/Script-Renderer und keine zusätzlichen Modellaufrufe. Modell muss geeignete Daten liefern; keine Messwerte erfinden.
- Neue Questbook-Texte immer Englisch; Unterhaltung bleibt deutsch. Kein automatisches Übersetzen vorhandener Dateien. Keine Änderung der ChatGPT-Anmeldung/Abrechnung, keine neuen Bibliotheken. Entwürfe liegen lokal in settings.json im Klartext; einfache Schwärzung ist kein vollständiger Geheimnisschutz. Maximal 4 MiB Entwurfsdaten; keine automatische Übertragung. 

Verifikation: [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47199264051) · [Release 1.8.2](https://github.com/Tortugagames/Packsmith/releases/tag/v1.8.2). Windows 122 bestanden/2 übersprungen; Linux 121 bestanden/3 übersprungen (je 124 Tests). Fünf neue lokale Regressionstests je Plattform erfolgreich, zusätzlicher öffentlicher Katalogtest unter Linux erfolgreich: Create für Minecraft 1.20.1/Forge mit Pflichtabhängigkeiten und kontrollierter HTTP 404 für unbekanntes Projekt. Publish erfolgreich; alle vier ZIP-/SHA-256-/Recovery-Assets hochgeladen. Die ursprüngliche 404-Anfrage des Nutzers bleibt unbekannt; echte Nutzer-KI-Antworten, visuelle Darstellung und Minecraft-Spielstart auf Nutzer-PC noch offen.

## 1.8.3 – UI & Catalog polish (veröffentlicht)
- Im Erstellen-Tab ausdrücklich senden (Hinweis: Konzeptchat an ChatGPT); Planprüfung/Installation bleiben getrennt. Ausgewählte Mods mit Kataloglogos und Quellen, Kompatibilität prüfen, Prüfergebnis anzeigen. Modrinth und bei optionalem Key CurseForge durchsuchen; fehlende Mods explizit ersetzen. Keine künstliche 16-Mods-Sperre; technische Grenzen bleiben. 

1.8.3: Windows 123 bestanden/2 übersprungen; Linux 122 bestanden/3 übersprungen (je 125 Tests); Publish erfolgreich, vier Assets bestätigt. [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47208086013) · [Release](https://github.com/Tortugagames/Packsmith/releases/tag/v1.8.3).

## 1.8.4 – Scroll & Card stability (veröffentlicht)
- Scrollen per Mausrad und Scrollleiste in allen Kartenansichten (Modpacks, Mods, Änderungen, Verlauf, Auswahl und Suchergebnisse) vereinheitlicht. Stabilere native Kartenfläche; sieben Themes und schlichte Darstellung erhalten. Keine Änderung an Modpackdaten.

1.8.4: Windows 124 bestanden/2 übersprungen; Linux 123 bestanden/3 übersprungen (je 126 Tests). Neuer Scroll-Regressionstest auf beiden Plattformen erfolgreich; Publish erfolgreich, alle vier ZIP-/SHA-256-/Recovery-Assets hochgeladen. [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47210603856) · [Release](https://github.com/Tortugagames/Packsmith/releases/tag/v1.8.4). Reale visuelle Abnahme am Nutzer-PC bleibt offen.

## 1.8.5 – Render stability (veröffentlicht)
- Kartenrenderer ohne verschobene Kindfenster; Mausrad, Scrollleiste, Tastatur (Pfeile, Enter, Bild auf/ab, Pos1/Ende), Rechtsklick/Kopieren. Große Panels nativ ohne überlagerte Hintergrundfläche. Modpackdaten, Chats, Recovery und Kontingent-Schutz unverändert. Reale Windows-Darstellung noch zu bestätigen.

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

Release-Verifikation 1.9.2 (2026-12-04): Windows und Linux jeweils 146 Tests, 143 bestanden/3 übersprungen (39.920 s bzw. 12.508 s reine Tests). Bridge-GUI-Test auf beiden Plattformen erfolgreich. Echter Rhino-Download im Linux-CI per SHA-512 bestätigt: Deskriptoren Fabric, NeoForge, Forge ohne Parserfehler; NeoForge-Instanzerstellung im Regressionstest erfolgreich. CI-Blockaden durch korrigierte Testsimulation und begrenzte Linux-Paketinstallation behoben; 10-Minuten-Timeout bleibt. Publish erfolgreich, alle vier ZIP-/SHA-256-/Recovery-Assets hochgeladen. [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47232777103) · [Release](https://github.com/Tortugagames/Packsmith/releases/tag/v1.9.2). Offene Kernanforderung: vollautomatische CurseForge-Verfügbarkeitsprüfung und Prism-Downloadsteuerung vor Installation; bisher manueller Launcher-Dialog und lokale Nachprüfung. Echte Prism-Client-Abnahme auf Nutzer-PC weiterhin offen. Kein Software-Release durch diesen Dokumentationscommit.

## 1.9.3 – Dependency repair & concept UI (veröffentlicht)
- Nutzerfreigabe: gemeinsame JAR-Pflichtabhängigkeitsprüfung für alle Quellen, rekursive automatische Nachbeschaffung, Reparatur mit Logs, Vorschau/Backup und Teststart. `dependencies.py` liest zielbezogene Deskriptoren, begrenzte deklarierte eingebettete JARs und Alias-IDs; prüft einfache Maven-Intervalle und numerische Fabric-Vergleiche, komplexe Versionsregeln bleiben Hinweise, kein vollständiger Loader-Solver. Fehlende Pflichtabhängigkeiten und bestätigte Versionskonflikte blockieren Fertigstellung; offene Bridge kann fehlende Abhängigkeiten enthalten. Kein automatischer Austausch vorhandener Mods. Neue Instanz wird nur nach vollständigem normalen Plan bereitgestellt; externe Beschaffung weiterhin über den manuellen Prism-Dialog. Reparatur für erkannte Prism-/CurseForge-Instanzen liest lokale Logs und JARs, beschafft fehlende Mods über bestehende Quellen, schreibt ausschließlich nach Bestätigung mit Workspace-Backup. Fehlende Abhängigkeiten werden aus JARs abgeleitet, Logs sind Diagnosehinweise. Keine dauerhafte Downloadbibliothek. Laufzeitkompatibilität und komplexe Versionsregeln nicht garantiert.
- Launcher-Verbindungsbuttons nach Einstellungen → Launcher verschoben. Erstellen: Versions-/Loader-/Projekt-ID-Eingabefelder und Umschalter entfernt; nur Zielzusammenfassung. Erste Konzeptantwort liefert Minecraft und Loader, späterer Chat behält Ziel bei; Loader-Version wird vom geprüften Plan ermittelt; alte Entwürfe bleiben lesbar. Manifest verwendet intern gespeichertes geprüftes Ziel, bekannte IDs und offiziellen Export. Keine neuen KI-Aufrufe oder Kostenpfade.
- Regressionstests für fehlende/transitive GuideME/Glodium-Abhängigkeiten, Versionskonflikte und Reparatur/Rollback hinzugefügt. CI und reale Client-Abnahme noch offen.

## Release-Verifikation 1.9.3 (2026-12-04)
Stabil veröffentlicht am 04.12.2026 um 02:39:45 MEZ. Exakt getesteter und getaggter Commit `b480381b715e1b1573579c8a05c3b368575c915b`. [Release 1.9.3](https://github.com/Tortugagames/Packsmith/releases/tag/v1.9.3) · [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47245221523). Windows: 151 bestanden, 4 übersprungen (155 Tests, 28.015 s). Linux: 152 bestanden, 3 übersprungen (155 Tests, 13.227 s). Echter AE2-Live-Test bestätigt GuideME-Pflichtabhängigkeit und SHA-512, echter Rhino-Mehrloader-Test erfolgreich; GUI-, Reparatur- und Recovery-Regressionen erfolgreich. Publish erfolgreich, vor Upload beide SHA-256-Dateien geprüft; API bestätigt Tag-SHA, stabilen Status und alle vier Assets als uploaded (ZIP 217509 Bytes, ZIP-SHA256 86, Recovery 37888, Recovery-SHA256 89). CI-Blockaden durch neue SHA-isolierte Concurrency, keine automatischen Jobwiederholungen, Linux-Setup und Publish-Verifikation im abschließenden Lauf überwunden. Vorherige 403-Ursache nicht abschließend bewiesen; keine zusätzlichen Tokenrechte benötigt. Nutzer-PC und vollständiger Minecraft-Spielstart nicht getestet; komplexe Versionsregeln und vollautomatische CurseForge/Prism-Steuerung weiterhin offen. Keine Softwareveröffentlichung durch diesen reinen Dokumentationscommit.

## 1.9.4 – Keyless mod selection (Kandidat)
- Erstellen: CF-Karten ohne API-Key bleiben neutral bis zur Planprüfung; Modnamen separat im bestehenden Entwurfsformat gespeichert, alte Entwürfe lesbar und Reset löscht Namenszuordnung. Vier im Nutzerbericht gezeigte alte IDs werden anhand öffentlich verifizierter Projektidentitäten benannt (ProjectE, FTB Quests, FTB Library, FTB Teams; https://www.curseforge.com/minecraft/mc-mods/projecte, https://www.curseforge.com/minecraft/mc-mods/ftb-quests-forge, https://www.curseforge.com/minecraft/mc-mods/ftb-library-forge, https://www.curseforge.com/minecraft/mc-mods/ftb-teams-forge). Keine Verfügbarkeits- oder Versionsannahme daraus. Weitere unbekannte IDs bleiben als unbekanntes Projekt offen; Namen aus Konzept und lokalen Belegen nutzbar. Keine CF-API-Aufrufe im keylosen Workflow; lokale Prism-Indexbelege mit Ziel-/Hashprüfung für angefragte IDs, danach Modrinth-Namenssuche, automatische Übernahme einer CF-ID nur mit konkretem öffentlichen Projektlink und passender Version; Namensgleichheit allein führt zu offenem Ersatzvorschlag. Manuelle Prism-Bridge und bisherige Sicherheitsbestätigung bleiben erhalten. Keine vollautomatische Client-Steuerung behauptet.
- Beide manuellen Manifestbuttons aus Erstellen entfernt; interne Manifest-Export-/Importfunktionen und vorhandene Prüfungen bleiben unverändert. Kein neuer KI-Werkzeugzugriff oder automatischer Import hinzugefügt; Konzept-KI hatte bisher keinen direkten Manifest-Toolaufruf. Kein zusätzlicher KI-Aufruf. Neue Regressionen für keylose Karten, Namenspersistenz, lokale Indexevidenz, abgelehnten unbestätigten Namensgleichheitstreffer und entfernte Buttons. CI/Release noch ausstehend.

## Release-Verifikation 1.9.4 (2026-12-04)
Stabil veröffentlicht am 04.12.2026 um 03:01:12 MEZ. Exakt getesteter und getaggter Commit `ec62e17ad14c5aa81366122b568b8c4fd77a3d7b`. [Release 1.9.4](https://github.com/Tortugagames/Packsmith/releases/tag/v1.9.4) · [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47248117913). Windows: 154 bestanden, 4 übersprungen (158 Tests, 38.993 s). Linux: 155 bestanden, 3 übersprungen (158 Tests, 10.971 s). Keyless-CF-, lokale Prism-Index-, Namens-/Entwurf- und GUI-Regressionen sowie bestehende Manifestexport/-import-Tests bestanden. Live-Tests AE2 und Rhino erfolgreich. Publish erfolgreich im ersten Lauf, ZIP und Recovery vor Upload per SHA-256 geprüft; API bestätigt Tag-SHA, stabilen Status und vier hochgeladene Assets (ZIP 221502 Bytes, ZIP-SHA256 86, Recovery 37888, Recovery-SHA256 89). Gemeldete numerische CF-Kartentitel und irreführende Key-Warnung durch neue Logik behoben und automatisiert getestet; reale Nutzer-PC-Abnahme weiterhin offen. Nicht auflösbare ältere IDs ohne Namensbeleg bleiben offen; gleichnamige Fremdprojekte werden nicht still ersetzt. CF-exklusive Online-Beschaffung weiterhin über den offiziellen Prism-Dialog; kein vollautomatischer Client-Download. Manifest-Backend bleibt erhalten, keine neue KI-Toolfreigabe. Kein Software-Release durch diesen Dokumentationscommit.

## Release-Verifikation 1.9.5 (2026-12-04)
Stabil veröffentlicht, exakt getesteter Tag-Commit `1bd472cf9347d9c897b1a57d70506b4f1d24dce8`. [Release](https://github.com/Tortugagames/Packsmith/releases/tag/v1.9.5) · [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47252304397). Windows: 159 bestanden, 4 übersprungen (163 Tests, 30.366 s); Linux: 159 bestanden, 4 übersprungen (163 Tests, 11.094 s). Identische JARs deduplizieren und unterschiedliche Inhalte mit gleicher ID blockieren samt Rollback erfolgreich getestet; PowerShell-Syntax auf Windows, echte AE2-/Rhino-JAR-Tests auf Linux erfolgreich. Publish erfolgreich, ZIP und Recovery SHA-256 im Publish-Log OK, Tag-SHA und alle vier hochgeladenen Assets per API bestätigt. Automatische Auflösung unterschiedlicher Modversionen bleibt offen. Prism-UIA-Adapter experimentell: keine reale Prism-Desktop-/Download-Abnahme, manuelle Fortsetzung bei unklaren Dialogen oder Abhängigkeiten. Nutzer-PC-Abnahme offen. Dokumentationscommit ohne Softwareänderung.


## 1.9.6 – Planbasierte exakte Dateiauswahl (veröffentlicht)
- Katalogprojekt, konkrete Versions-ID, Ziel und Pflichtabhängigkeiten werden vor lokaler Wiederverwendung ausgewählt; bekannte Modrinth-Pins werden auch bei rekursiver Nachbeschaffung respektiert. Widersprüche blockieren die Freigabe, kein vollständiger Constraint-Solver. Lokale CF-Indexdaten sind lediglich Namenshinweise; ohne bestätigte Online-Datei bleibt die offizielle Prism-Bridge offen. Kein zusätzlicher API-Key.
- Lokale Kopie nur bei SHA-256/SHA-512-Nachweis gegen die ausgewählte Originaldatei (alle unterstützten Plan-Hashes müssen stimmen). Stat-/Namens-/Größenvorfilter, maximal 12 Kandidaten pro Datei, 256 Hashversuche/1 GiB pro Suchindex; keine lokalen Abhängigkeitsbäume. Geänderte oder fehlende lokale Kopie führt zum Download derselben geplanten URL und erneuter Hash-/JAR-Prüfung. Keine automatische Planwiederholung aufgrund fremder lokaler Dateiänderungen. Bestehende Instanzen unverändert.
- Regressionen für exakte Wiederverwendung, abweichende Version/Hashes, umbenannte Dateien, Zielbindung, unverifizierte CF-Dateien und katalogbasierte Nachbeschaffung ergänzt. Windows-/Linux-CI und Veröffentlichung bestätigt; echte Prism-Desktop-Abnahme offen.

Release-Gate 1.9.6 erfolgreich: beide Plattformen je 163/167 Tests bestanden, vier übersprungen; Publish und alle vier Assets bestätigt. Details: [CHANGELOG.md](CHANGELOG.md), [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47254427379). Praxisabnahme offen.


## 1.9.7 – Bridge & Compatibility (veröffentlicht; Nutzerfreigabe 2026-12-04)
- Neuere Versionen innerhalb aller belegten Abhängigkeitsgrenzen sind zulässig; feste Datei-/Versions-Pins nach Planfreigabe bleiben unverändert. Konservativer Maven-Teilvergleich für die gemeldeten Jade-, Rhino- und Sophisticated-Core-Formate, numerische Buildsuffixe und einfache Qualifier; unbekannte Syntax bleibt Warnung. Keine SemVer-Gleichsetzung von +forge oder pauschale Akzeptanz neuerer Dateien. Quellen: https://docs.minecraftforge.net/en/latest/gettingstarted/versioning/ und https://maven.apache.org/ref/3.9.7/apidocs/org/apache/maven/artifact/versioning/ComparableVersion.html.
- Prism-UIA: Schrittbezogene Fehlerdiagnose, zusätzliche eindeutige UIA-Elementtypen und Dialogtitel, längere begrenzte Wartezeiten, Versionsanzeige abwarten. Offizielle Quellen geprüft: https://github.com/PrismLauncher/PrismLauncher/blob/develop/launcher/ui/pages/modplatform/ResourcePage.cpp und https://github.com/PrismLauncher/PrismLauncher/blob/develop/launcher/ui/dialogs/ResourceDownloadDialog.cpp. Qt textEdited/Sortiertrigger bleibt abhängig von UIA-Verfügbarkeit; echte Client-Abnahme offen. Keine Koordinatenklicks, Schlüssel, automatischen Wiederholungen oder Absenkung der Review-Grenzen.
- Bridge trennt Fehler und Warnungen farblich und textlich in allen Themes. Bei offenem Dialog periodischer Stat-Snapshot nur der Zielinstanz und Prism-Index im Worker; zwei gleiche geänderte Snapshots vor voller Prüfung, erneuter Snapshot danach. Aktualisierung auf UI-Thread, keine automatische Freigabe und kein permanenter Watcher. Auch nach Ablauf des Automatikzeitlimits kann manuelle Installation automatisch nachgeprüft werden. Dateistabilität ist kein Nachweis eines beendeten Prism-Prozesses; Hash- und Herkunftsprüfung bleiben verbindlich.
- Regressionen ergänzt; CI/Release bestätigt.

Release-Gate 1.9.7 erfolgreich: beide Plattformen je 165/169 Tests bestanden, vier übersprungen; Publish und alle vier Assets bestätigt. Details: [CHANGELOG.md](CHANGELOG.md), [CI](https://github.com/Tortugagames/Packsmith/actions/runs/47256693916). Reale Prism-Abnahme offen.
