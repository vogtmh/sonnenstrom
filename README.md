# Sonnenstrom

Custom Integration für Home Assistant. Autor: Maximilian Vogt (`@vogtmh`).

## Installation

### Über HACS

Wenn das GitHub-Repository öffentlich erreichbar ist, in **HACS → ⋮ → Benutzerdefinierte Repositories** die URL `https://github.com/vogtmh/sonnenstrom` als **Integration** hinzufügen. Danach **Sonnenstrom → Herunterladen** wählen, Home Assistant neu starten und die Integration unter **Einstellungen → Geräte & Dienste → Integration hinzufügen** einrichten.

### Manuell

1. Den Ordner `custom_components/sonnenstrom` in das Konfigurationsverzeichnis von Home Assistant kopieren, sodass dort `custom_components/sonnenstrom/manifest.json` liegt.
2. Home Assistant neu starten. Unter **Einstellungen → Geräte & Dienste → Integration hinzufügen** nach **Sonnenstrom** suchen.
3. Nach dem Hinzufügen die **Sonnenstrom-Einstellungen** öffnen: über den Link im Erfolgsdialog, über **Konfigurieren** bei der Integration oder über das Zahnrad auf der Sonnenstrom-Karte (direkt: `/sonnenstrom-settings`, nur für Administratoren). **Sonnenstrom Modus** steht zunächst auf **Aus**.

Eine bestehende Installation einer Version vor 0.6 wird nicht übernommen: Integration entfernen und neu einrichten.

Unter **Einstellungen → Geräte & Dienste → Sonnenstrom → Entitäten** findest du je nach Konfiguration Sensoren für den verfügbaren PV-Überschuss, die PV-Erzeugung und den Sollwert jedes steuerbaren Geräts. Der Sollwert ist auch im Modus **Aus** sichtbar (positiv = Laden, negativ = Entladen). Die Dashboard-Daten stehen in den Attributen von `sensor.sonnenstrom_status`. Die Mess- und Steuerentitäten der Geräte bleiben bei ihren ursprünglichen Integrationen.

### Einstellungsseite

Alles wird auf einer Seite eingerichtet und erst mit **Speichern** übernommen. Dazu darf der Modus nicht auf **Ein** stehen. Für jedes Gerät wählst du zuerst das **Home-Assistant-Gerät**; danach bieten die Felder nur noch passende Entitäten dieses Geräts mit ihrem aktuellen Wert an (Leistung in W/kW, Ladestand in %, Energie in kWh/Wh, Sollwert als `number`/`input_number`). Gibt es genau eine passende Entität, wird sie vorausgewählt. Für Entitäten ohne Gerät gibt es **Ohne Gerät (Entitäten frei wählen)**, und jede Auswahlliste enthält zusätzlich alle anderen passenden Entitäten. Bei Vorzeichen-Einstellungen zeigt die Seite live an, wie Sonnenstrom den aktuellen Messwert versteht (z. B. „Jetzt: entlädt 350 W“).

- **Netzmessung (Pflicht):** Hauptzähler und optional ein Ersatzzähler, je ein Sensor mit Vorzeichen oder getrennte Sensoren für Bezug und Einspeisung.
- **Hausspeicher (Pflicht, nur lesen):** z. B. die Varta. Ladestand, Akkuleistung, Kapazität und Mindest-Ladestand. Sonnenstrom steuert ihn nicht, zieht aber seine Entladung vom PV-Überschuss ab. Optional: Restzeit und der Zeitstempel des letzten erfolgreichen Abrufs (siehe unten).
- **Gesteuerte Geräte:** Speicher und Verbraucher in einer gemeinsamen Liste; die Reihenfolge ist die Ladepriorität und wird mit ↑/↓ geändert.
  - **Speicher:** Ladestand, Akkuleistung, der Sollwert, den Sonnenstrom schreibt (beim Marstek z. B. die Leistung von Schedule 1; 0 W = Stopp), die Bedeutung eines positiven Sollwerts, Kapazität (0–100 %) und Mindest-Ladestand sowie maximale Lade- und Entladeleistung (Standard je 800 W, höchstens 2.500 W). Das **Regelintervall** (Standard 60 s, 10–300 s) legt fest, wie oft Sonnenstrom die Leistung des Speichers höchstens ändert; Stoppen und Richtungswechsel auf 0 W passieren sofort. Solange eine Reduzierung auf das Intervall wartet, startet Sonnenstrom keine anderen Geräte. Optional ein zusätzlicher Schalter (zuerst Sollwert schreiben, dann einschalten; zum Stoppen ausschalten), Energie heute und Restzeit.
  - **Verbraucher:** Schalter, gemessene Leistung und die Leistung im Betrieb (z. B. 2.300 W für den Ladeziegel). Er startet, wenn der Überschuss nach Abzug der Reserve diese Leistung 5 Minuten lang erreicht.
- **PV-Anlagen (optional, nur Anzeige):** Erzeugung, installierte kWp und optional der Tagesertrag. Das Balkenmaximum auf der Karte ist die Summe der kWp mal 1.000.
- **Nachtstrom:** Sonnenuntergang bis Sonnenaufgang oder feste Uhrzeiten. Sobald der Hausspeicher höchstens den eingestellten Ladestand hat, deckt ein Speicher mit Freigabe den verbleibenden Hausbedarf bis zu seiner maximalen Entladeleistung und bis zu seinem Mindest-Ladestand. Es entlädt immer nur ein Speicher; die Reihenfolge rotiert jede Nacht.

**Feste Werte** (auf der Seite angezeigt, nicht änderbar): PV-Leistungsreserve 100 W; minimale Lade- und Entladeleistung 100 W (darunter bleibt der Speicher aus); höchstens 2.500 W Lade- und Entladeleistung pro Speicher, unabhängig von der Konfiguration; Speicherleistung in 50-W-Schritten; Startverzögerung 1 Minute für Speicher und 5 Minuten für Verbraucher.

Leistungssensoren müssen aktuelle Wirkwerte in W oder kW liefern. Energie heute kann optional über einen bereits auf den Tag begrenzten kWh-/Wh-Sensor zugeordnet werden. Fehlende Messwerte werden nicht als null interpretiert.

**Aktualität wird pro Gerät geprüft.** Viele Geräte melden unveränderte Werte nicht erneut, etwa den Ladestand eines Speichers im Standby. Sonnenstrom betrachtet deshalb alle Sensoren des Home-Assistant-Geräts, zu dem eine ausgewählte Entität gehört: Solange irgendein Sensor des Geräts (z. B. Zellspannung, Netzfrequenz, Spannung) innerhalb von 5 Minuten gemeldet hat und nicht `unavailable` ist, gelten auch unveränderte Werte wie der SoC als aktuell. Steuerentitäten (`number`, `switch`) zählen nicht, weil Sonnenstrom sie selbst schreibt. Entitäten ohne Gerät werden einzeln geprüft. Ein fester Verbraucher, dessen Schaltentität `off` meldet, zählt als 0 W, auch wenn sein Leistungssensor schweigt. Die Netzmessung muss strenger aktuell sein: Hauptzähler 20 s, Ersatzzähler 35 s, ebenfalls über alle Sensoren des Zählergeräts.

Ein Gerät ohne aktuelle Messwerte oder mit nicht verfügbarer Steuerentität wird **übersprungen** und auf der Einstellungsseite mit Grund angezeigt; die übrigen Geräte werden weiter geregelt. Nur eine fehlende Netzmessung oder Hausspeicher-Leistung verhindert das Einschalten.

Die Karte zeigt ältere Varta- und PV-Werte als **Zuletzt bekannt**, auch wenn der letzte Messwert 0 W oder 0 % war. Das ändert die Freigabe der Steuerung nicht. Wenn die Varta-Sensoren aus einer heruntergeladenen JSON-Datei stammen, kannst du beim **Hausspeicher** den Zeitstempel des letzten erfolgreichen Geräteabrufs als Sensor auswählen. Der Zustand dieses Sensors muss ein ISO-8601-Zeitstempel mit Zeitzone sein. Lass den Downloader den Zeitstempel zusammen mit den Messwerten in derselben JSON-Datei schreiben und nur nach einem erfolgreichen Geräteabruf erneuern. Sonnenstrom prüft dann, ob dieser Zeitstempel höchstens 5 Minuten alt ist, statt die Sensoren des Varta-Geräts zu verwenden. Die Netzmessung samt Ersatzquelle behält ihre eigene Altersprüfung.

Auch bei festen Verbrauchern zeigt die Karte einen noch vorhandenen älteren Leistungswert, einschließlich 0 W, als **Zuletzt bekannt**. Die Regelung nutzt diesen Wert nicht.

### Gerätesteuerung freigeben

**Sonnenstrom Modus** (`select`-Entität, auch auf der Einstellungsseite umschaltbar) kennt drei Stufen:

- **Aus:** nur beobachten. Sollwerte werden berechnet und angezeigt, aber nichts wird geschaltet.
- **Simulation:** die vollständige Regelung läuft virtuell. Statt Befehle zu senden, protokolliert Sonnenstrom, was es tun würde (Einstellungsseite und Attribut `simulation` von `sensor.sonnenstrom_status`), und schätzt den Ladestand simulierter Speicher fort, damit sie virtuell voll werden. Die Simulation bleibt nach einem Neustart aktiv.
- **Ein:** Sonnenstrom steuert die Geräte.

Erst in **Aus** oder **Simulation** prüfen, ob Netz- und Akkuvorzeichen sowie Sollwerte stimmen. Danach jedes Gerät in Home Assistant einzeln testen: Der Speicher muss die zugeordnete Richtung annehmen und bei 0 W tatsächlich stoppen, bzw. der Schalter muss den Ladevorgang zuverlässig beenden. Verwendete Steuerentitäten nicht parallel von einer anderen Automation steuern. Nur für den gewünschten Ladebetrieb geeignete Schaltentitäten verwenden.

**Ein** wird nach Neustart oder Konfigurationsänderung nie wiederhergestellt. Beim Einschalten setzt Sonnenstrom alle erreichbaren Steuerziele zunächst auf ihren Neutralzustand; ein gerade nicht erreichbares Gerät wird neutralisiert, sobald es zurück ist, und erst danach wieder geregelt. Beim Ausschalten versucht es, die von ihm gestarteten Geräte zu stoppen. Bei fehlenden erforderlichen Messwerten werden keine neuen Sollwerte freigegeben; aktive Sollwerte werden zurückgenommen. Ein fehlgeschlagener Gerätebefehl an ein erreichbares Gerät wird protokolliert und schaltet den Modus auf **Aus**.

Die frühere Schaltentität **Sonnenstrom Steuerung** gibt es nicht mehr. Automationen, die sie verwenden, auf `select.select_option` mit `select.sonnenstrom_modus` umstellen.

**Grenze der Profilsteuerung:** Bei einem abrupten HA-Ausfall oder einem unerreichbaren Gerät kann Sonnenstrom den Stopp nicht garantieren. Ein dauerhaft aktives Profil kann seinen letzten Sollwert behalten. Wenn das Gerät keinen eigenen Timeout bietet, für unbeaufsichtigten Betrieb eine unabhängige Abschaltung vorsehen. Die geräteseitigen Schutzgrenzen bleiben maßgeblich.

## Dashboard-Karte

Die Integration registriert die mitgelieferte Karte automatisch. Nach einem Neustart von Home Assistant und Neuladen des Browsers kannst du **Sonnenstrom** im Karteneditor auswählen. Falls du `/sonnenstrom/card.js` zuvor manuell unter **Ressourcen** eingetragen hast, kannst du diesen Eintrag entfernen; bestehende Karten bleiben erhalten. Alternativ kannst du eine manuelle Karte hinzufügen:

```yaml
type: custom:sonnenstrom-card
entity: sensor.sonnenstrom_status
show_pv: true
show_total: true
show_batteries: true
show_consumers: true
```

Ein Klick auf eine PV-Anlage (bei genau einer Anlage), einen Speicher oder einen Verbraucher öffnet für Administratoren die Geräteseite in Home Assistant, sonst den Detaildialog der Entität. Die Abschnitte lassen sich pro Karte unabhängig abschalten. `title` ist optional. Deutsch und Englisch folgen der HA-Oberflächensprache. Bei gesteuerten Speichern entsprechen der konfigurierte Mindest-Ladestand und 100 % den Endpunkten der angezeigten Skala. Restzeiten sind Schätzungen bei gleichbleibender Leistung; fehlt ein konfigurierter Restzeitmesswert, wird aus Leistung und verbleibender Energie geschätzt.

Die HTML-Dateien im Repository bleiben eigenständige Mockups und sind für die Installation nicht nötig.

## Tests

Mit installiertem Home Assistant Core (`2026.12.3`): `python -m unittest discover -s tests -v`. Die Tests verwenden echte HA-Zustände und lokale Testdienste, keine Geräte.
