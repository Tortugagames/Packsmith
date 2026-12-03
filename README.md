# Packsmith · Minecraft Studio

Eine lokale, deutschsprachige Desktop-Anwendung zur Verwaltung und KI-gestützten Bearbeitung von Minecraft-Modpacks. Version 1.3.0. Der Quellcode ist vollständig enthalten. Keine Installation von Python-Paketen nötig, keine Cloud-Anmeldung für die lokalen Funktionen.

## Schnellstart unter Windows

1. ZIP **vollständig entpacken** (nicht aus dem ZIP heraus starten).
2. Falls nötig, Python **3.11 oder neuer** mit Tcl/Tk von https://www.python.org/downloads/windows/ installieren. Bei der Installation den Python Launcher bzw. „Add Python to PATH“ aktivieren. Python 3.12 oder 3.13 sind geeignete Optionen.
3. `START-WINDOWS.bat` doppelklicken. Alternativ PowerShell im entpackten Ordner öffnen und `py -3 Packsmith.py` ausführen.
4. Über **Ordner…** den Minecraft-Instanzordner auswählen, der direkt `mods`, `config` usw. enthält. Die Auswahlliste erkennt einige übliche Launcher-Ordner automatisch. Bei individuellen Installationsorten den Pfad manuell auswählen.
5. Minecraft-Version und Loader kontrollieren bzw. eintragen (z. B. `1.21.1` und `neoforge`). Die Erkennung aus vorhandenen Launcher-Metadaten ist nicht immer möglich. Unter Einstellungen → Modpack **Speichern** klicken.
6. Zum Einstieg Minecraft schließen und zunächst den Assistenten oder Tab **Mods** ausprobieren. Noch besser: zuerst an einer Kopie deiner Instanz testen.

Die Anwendung benötigt keine Administratorrechte. Auf Linux/macOS kann man `python3 Packsmith.py` verwenden, sofern Python 3.11+ und Tk installiert sind. Windows ist das primäre Ziel, aber ein nativer Windows-Test konnte bei der Erstellung nicht durchgeführt werden.

## Neu in 1.3.0: Interface

- Ivory/Sand als Standard, Sage für Hover und Auswahl; dunkles Forest-Theme unter Einstellungen → Darstellung.
- Sechs Bereiche in der Seitenleiste: Assistent, Mods, Dateien, Änderungen, Verlauf, Einstellungen. Katalog und Diagnose bleiben als KI-Werkzeuge verfügbar.
- Einmalige, widerrufbare Dateifreigabe pro Instanz und KI-Endpunkt. Relevante Configs, Scripts und Logs können danach selbstständig gelesen und an den Anbieter übertragen werden. Dateischreibvorgänge bleiben bestätigungspflichtig.
- Modrinth ist ohne persönlichen Schlüssel nutzbar; CurseForge optional über eigenen API-Key.
- Unter Windows startet Packsmith über pythonw.exe ohne dauerhaftes Konsolenfenster und erstellt eine Startmenü-Verknüpfung mit eigenem Icon. Manuell erneut erstellen unter Einstellungen → Windows. Der alte BAT-Starter bleibt für Erststart und Update-Kompatibilität erhalten.
- Gespeicherte Daten und Schlüssel bleiben bei Updates erhalten. Das alte Hell/Dunkel-Theme wird auf Ivory migriert; Forest ist alternativ auswählbar.

## Updates (ab 1.1.0)

Einmalig von 1.0.0: Packsmith vollständig schließen, diese ZIP entpacken und den Inhalt des enthaltenen Ordners `Packsmith` in den bisherigen **Programmordner** kopieren. Vorhandene Programmdateien ersetzen, nicht den Minecraft-Ordner. Falls noch nicht installiert, normal entpacken und starten. Version 1.0.0 konnte Chats nicht auf die Festplatte speichern; einen noch offenen Chat bei Bedarf vorher kopieren. Einstellungen und Modpack-Backups liegen außerhalb des Programms.

Ab 1.1.0: oben **Updates** anklicken. Die Update-Quelle `Tortugagames/Packsmith` ist ab 1.1.1 voreingestellt. **Nach Updates suchen** wählen. Nur stabile Releases mit Versionsnummern `v1.2.0` usw. werden unterstützt. Die Anwendung zeigt Versionsnummer und Release-Notizen an; erst nach Bestätigung wird heruntergeladen und installiert. Das Programm startet anschließend neu. Alternativ **ZIP manuell installieren…** verwenden; damit ist kein GitHub-Konto oder Netzwerk nötig. Vorher andere Packsmith-Fenster schließen, Änderungen anwenden oder verwerfen und ungesendete Nachrichten sichern.

GitHub veröffentlichen: https://github.com/Tortugagames/Packsmith/releases öffnen. Unter Releases > Draft a new release einen Tag entsprechend der Version erstellen (z. B. `v1.1.1`), die fertige Datei `Packsmith-1.1.1.zip` und die gleichnamige `.zip.sha256` als Release-Assets hinzufügen. Als stabile Release veröffentlichen. Keine persönlichen Dateien, Mods, Schlüssel oder Chatverläufe hochladen. Für spätere Versionen dieselbe Struktur und eine höhere Versionsnummer verwenden. Die ZIP-Datei ist bereits eine vollständige Distribution; nicht das automatisch erzeugte GitHub-Quellcode-Archiv verwenden.

Der Updater prüft Version, SHA-256 und das Dateimanifest und kompiliert Python-Dateien vor der Installation auf Syntaxfehler. Er ersetzt nur verwaltete Programmdateien, entfernt veraltete verwaltete Dateien und lässt unbekannte Dateien unangetastet. Vorherige Programmdateien werden nur temporär gesichert; bei Erfolg werden ZIP und Sicherung gelöscht. Bei einem normalen Schreibfehler wird zurückgerollt; bei Absturz/Stromausfall kann eine temporäre Sicherung mit `restore.json` zur manuellen Wiederherstellung verbleiben. Der Updater prüft keine kryptografische Herausgebersignatur: Das Repository muss vertrauenswürdig sein. Eine Prüfsumme schützt vor beschädigten Downloads, nicht vor einem kompromittierten Repository. Ab 1.2.0 verhindert eine pro Benutzer gehaltene Dateisperre parallele Schreibzugriffe; ein Import-Selbsttest der neuen Version wird vor dem Aufräumen ausgeführt. Bei fehlgeschlagenem Selbsttest wird zurückgerollt. Windows- und Linux-Tests laufen vor jeder Veröffentlichung in GitHub Actions. Ein vollständiger Updatevorgang auf dem eigenen PC muss weiterhin praktisch geprüft werden.

**Dauerhafte Daten:** `%LOCALAPPDATA%\Packsmith\settings.json`, `chats/` (Chatverläufe pro Instanzpfad), `backups/` (Modpack-Transaktionen), Minecraft-Instanzen in ihren Launcher-Ordnern. Keiner dieser Orte gehört zum Update-Paket. API-Keys können ab 1.2.0 explizit in der Windows-Anmeldeinformationsverwaltung gespeichert werden. Sie gehören nicht zum Programmordner und werden nicht exportiert. Verbrauch und Budget werden in usage.json und settings.json lokal gespeichert. Chatdaten werden lokal im Klartext gespeichert. Ab 1.1.1 bleiben auch manuell ausgewählte Instanzen mit Minecraft-Version und Loader in den Einstellungen gespeichert. Andere Packsmith-Instanzen nicht gleichzeitig auf dieselben Daten schreiben lassen.

## Der KI-Assistent

Die KI ist optional. Modverwaltung, Texteditor, Backups, lokale Diagnose und Modrinth-Suche funktionieren ohne KI-Key. Modrinth-Suche/Downloads benötigen Internet; die übrigen genannten lokalen Funktionen benötigen es nicht.

### OpenAI einrichten

- Erstelle einen API-Schlüssel unter https://platform.openai.com/api-keys (API-Abrechnung ggf. vorher aktivieren). Ein ChatGPT-Plus-Abo beinhaltet kein automatisches API-Guthaben.
- Im Tab **Einstellungen → KI & Quellen** API-Basis-URL `https://api.openai.com/v1` belassen, Key einfügen, **API-Modelle laden…** wählen, ein für deinen API-Account verfügbares Modell mit Chat-Completions-Tool-Calling auswählen. Die Liste enthält ggf. auch Modelle, die keine Tools unterstützen; diese können Anfragen ablehnen. Alternativ die Modell-ID manuell eingeben.
- Auf **Sicher speichern** neben dem KI-Key klicken, um ihn im Windows Credential Manager zu speichern. Ohne diesen Schritt bleibt er nur im Sitzungsspeicher. Auf Linux/macOS gibt es keinen Klartext-Fallback. Der Schlüssel ist an die exakte API-Basis-URL gebunden; ein Wechsel der Adresse lädt nur den zugehörigen Schlüssel. „Entfernen“ löscht den Eintrag lokal, widerruft den Schlüssel aber nicht beim Anbieter. Optionale Umgebungsvariable `OPENAI_API_KEY` gilt nur für die Standardadresse von OpenAI und muss separat entfernt werden.
- Andere Anbieter sind möglich, sofern sie `/chat/completions`, JSON-Tool-Calls und ggf. `/models` OpenAI-kompatibel implementieren. Lokale Endpunkte wie `http://localhost:1234/v1` sind ebenfalls zulässig. Keine beliebigen unverschlüsselten externen HTTP-Adressen.
- Keine Garantie, dass jeder Anbieter oder jedes Modell dieselbe Tool-Calling-Syntax unterstützt. Die Anwendung nutzt ein allgemeines Protokoll und ist nicht auf einen bestimmten Modellnamen festgelegt.

Im Assistenten wird ein Auftrag durch Werkzeugaufrufe bearbeitet. Er kann installierte Mods und Metadaten ansehen, Dateipfade ermitteln, kompatible Projekte suchen, Mods samt Abhängigkeiten herunterladen, aktivieren/deaktivieren und Textänderungen vormerken. Er kann keine Shell-Befehle ausführen, deine Welt bearbeiten oder Änderungen selbst bestätigen. Chats werden pro Instanz lokal gespeichert und sind über „Chatverlauf…“ wieder auswählbar. Der Kontext bleibt auf die jüngsten sechs abgeschlossenen Dialogpaare des ausgewählten Chats beschränkt. Gespeichert wird Klartext, nicht verschlüsselt; keine Schlüssel, Passwörter oder privaten Informationen eingeben. Es gibt maximal zehn Modellanfragen pro Auftrag; lange Arbeiten deshalb in Abschnitte gliedern.

Beispiele:

- „Prüfe meine Modliste auf fehlende Abhängigkeiten und inkompatible Loader. Ändere nichts.“
- „Suche drei Performance-Mods für meine Minecraft-Version. Stelle eine Liste zusammen und merke nur den sinnvollsten zur Installation vor.“
- „Untersuche latest.log auf Mixin-Konflikte und schlage kleine, rückgängig machbare Testgruppen vor.“
- „Lies meine vorhandenen KubeJS-Skripte. Erstelle ein Rezept, bei dem der folgende Gegenstand mit Create hergestellt wird. Verwende nur bestätigte Item-IDs.“
- „Prüfe die Struktur meines vorhandenen FTB-Quests-Ordners. Entwirf zunächst fünf Einstiegsquests und merke die notwendigen SNBT-Dateien zur Prüfung vor.“
- „Stelle ein Modpack-Konzept für Pixelmon und Create zusammen, suche passende Mods, aber installiere zunächst nichts.“

Für ein komplett neues Modpack zuerst eine leere, zur Zielversion passende Instanz in deinem Launcher erstellen und diese öffnen. Packsmith verwaltet Inhalte der Instanz, installiert aber **nicht selbst Java, Minecraft, den Modloader oder einen Launcher** und erstellt auch keine authentifizierte Launcher-Instanz.

### Verbrauch und Monatsbudget

Unter Einstellungen → KI & Quellen > Verbrauch & Monatsbudget lassen sich ein lokales monatliches USD-Budget und Modellpreise (USD pro Million Input-/Output-Tokens, laut Anbieter) eintragen. Das Budget ist standardmäßig deaktiviert (0). Alle erfolgreich zurückgegebenen Tokenwerte werden lokal erfasst. Preise werden pro API-Adresse und Modell gespeichert. Unbekannte Preise oder fehlende Nutzungsdaten werden ausdrücklich angezeigt; mit aktivem Budget stoppt die App dann konservativ weitere Aufrufe. Ab 80 % warnt sie vor einem weiteren Chat; pro Modellaufruf prüft sie zusätzlich eine grobe Kostenvorschau anhand der Nachrichtenlänge und eines Antwortpuffers. Eine bereits laufende Anfrage kann die Schätzung oder das Budget überschreiten. Das Limit umfasst nur Packsmith, nicht andere Programme, und ist kein garantierter Abrechnungsstopp; Anbieterkosten und Sonderpreise (z. B. Cache/Reasoning) können abweichen. Budget und Preise möglichst vor dem ersten Chat einstellen. Ein HTTP-/Netzwerkfehler kann ebenfalls Kosten verursachen, die lokal nicht bekannt sind. Die Abrechnung beim Anbieter ist maßgeblich.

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
| Setup | API-Anbieter, Modell, Keys, Hell-/Dunkelmodus, Schriftgröße |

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

Die KI läuft bei einem externen API-Anbieter, sofern du keinen lokalen Server konfigurierst. Mit einem Chat-Auftrag können Modnamen, Dateipfade, Metadaten und Suchanfragen an diesen Anbieter übertragen werden. Das Lesen von Datei- und Log-Inhalten durch die KI ist standardmäßig deaktiviert und muss im Assistenten ausdrücklich freigegeben werden. Ein einfacher Filter schwärzt einige häufige Schlüssel-/Tokenmuster, bietet aber **keinen vollständigen Datenschutz**. Bei erkannten sensiblen Werten verweigert Packsmith die KI-Überschreibung einer vorhandenen Datei. Gib keine Zugangsdaten oder privaten Inhalte frei. Der Key wird nicht in die Modellnachricht eingefügt und nicht in der Einstellungsdatei gespeichert. Anbieter-Endpunkte und Schlüssel selbst sorgsam wählen. Mod-Downloads stammen von den APIs der jeweiligen Anbieter, JARs und generierte Skripte können jedoch ausführbaren Code enthalten; sie werden nicht auf Schadsoftware geprüft. Prüfe jede Änderung, insbesondere generierten JavaScript-/ZenScript-Code, selbst.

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

In Version 1.0.0 liefen 16 unterschiedliche automatisierte Tests mit Python 3.13 auf Linux erfolgreich: Backup/Restore, Pfadschutz, Symlinks, JSON, konkurrierende Dateiänderungen, Rollback bei Schreibfehler, Mod-Toggle, Metadatenprüfung, Erkennung, Logs, Modrinth-Abhängigkeiten, falsche Download-Hashes, CurseForge-Auflösung, KI-Tool-Loop und Dateifreigabe. Die Netzwerk- und KI-Antworten wurden simuliert. Zusätzlich wurde die Tk-Oberfläche unter einem virtuellen Display gestartet und die Änderungsvorschau geprüft. Live-API-Aufrufe, ein echter Windows-Start, echte Minecraft-Instanzen und Launcher-Authentifizierung wurden nicht verifiziert.

Offizielle API-Referenzen:
- https://docs.modrinth.com/api/operations/searchprojects/
- https://docs.modrinth.com/api/operations/getprojectversions/
- https://docs.curseforge.com/rest-api/
- https://platform.openai.com/docs/api-reference/chat

Version 1.1.0 ergänzt acht automatisierte Tests für Versionsvergleich, Repository-Eingabe, simulierte GitHub-Antworten und Download-Hashes, Archivschutz, Installation, Rollback, Schutz unverwalteter Dateien und Chat-Persistenz. Alle 24 Tests bestanden unter Linux.
