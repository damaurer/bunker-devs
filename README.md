# ⌨️ Bunker-Devs

**Die IT-Abteilung hat sich im Bunker verschanzt. Gekämpft wird mit Tastaturen, Mäusen, Disketten und sehr viel Kaffee.**

Bunker-Devs ist ein Echtzeitstrategiespiel, das komplett in **einer einzigen HTML-Datei** steckt. Es läuft offline im Browser, braucht keine Installation und ist ideal für die Wartezeit, während der Build läuft. Optik und Spielgefühl sind an klassische Echtzeitstrategie der späten 90er angelehnt: isometrische Karte, Metall-Seitenleiste, Radar und Baukacheln. Alle Grafiken, Namen und Figuren sind selbst gemacht und frei erfunden.

### ▶️ [Jetzt im Browser spielen](https://damaurer.github.io/bunker-devs/)

Oder offline: [`index.html`](index.html) herunterladen und per Doppelklick öffnen.

![Hauptmenü mit Fraktionswahl, Spielmodus und Kartenauswahl](screenshots/menu.png)

---

## 🎮 Worum geht's?

Kaffee ist die Währung. Praktikanten holen die Bohnen von den Feldern und bringen sie zur Kaffeeküche. USV-Anlagen liefern den Strom, ohne den alles nur halb so schnell läuft. Mit dem Kaffee baust du deine Basis aus, bildest Devs und Admins aus, schickst Bürostuhl-Panzer los und verteidigst dich mit Firewalls, Spamfiltern und Schreibtisch-Bunkern. Gewonnen hat, wer am Ende noch Gebäude hat.

![Eigene Basis mit HQ, USV-Anlagen, Kaffeeküche und Großraumbüro](screenshots/basis.png)

## ✨ Features

- **Bis zu 8 Spieler** gegen die KI: 1 gegen 1, 2v2, 3v3, 4v4, Jeder gegen jeden oder eigene Team-Konstellationen (Teams A bis H) mit geteilter Sicht unter Verbündeten
- **4 Fraktionen** mit eigenen Anführern, Gebäuden und Einheiten
- **6 Karten** (Kellergeschoss, Kurze Pause, Serverraum, Zwei Flügel, Kantine, Tiefgarage), die mit der Spielerzahl mitwachsen
- **Aktive KI** in drei Stärken und vier Verhaltensweisen (Ruhig, Normal, Aggressiv, Ansturm), mit Überfällen, Angriffswellen und Reparaturen
- **Isometrische Grafik**: jedes Gebäude ist ein eigenes, animiertes Modell, vom HQ-Büroturm über die dampfende Riesen-Kaffeetasse bis zum Rechenzentrum mit Kühltürmen
- **Nebel des Krieges, Minikarte, Kontrollgruppen**, Aufrüsten, Reparieren und Abreißen von Gebäuden
- **Handbuch im Spiel** mit allen Werten
- **Speichern**: der Spielstand liegt automatisch im Browser
- **Chef-Taste** (B): blendet blitzschnell ein unauffälliges Ticketsystem ein 😉
- **Handy und Tablet**: Touch-Steuerung, Zwei-Finger-Zoom und Aktionsleiste

## ⚔️ Gefechte

Junior-Devs werfen Mäuse, Kabel-Admins holen Fahrzeuge und Drohnen vom Himmel, Hacker übernehmen gegnerische Gebäude, Scrum-Master heilen, und die Drucker-Artillerie beschießt alles aus großer Entfernung.

![Gefecht zwischen zwei Trupps auf einem Kaffeefeld](screenshots/gefecht.png)

| Einheit | ☕ | Besonderheit |
|---|---|---|
| Junior-Dev | 100 | Infanterie, wirft Mäuse |
| Senior-Dev | 250 | Allrounder, trifft auch Luftziele |
| Kabel-Admin | 300 | gegen Fahrzeuge und Luft |
| Scrum-Master | 350 | heilt Infanterie |
| Hacker | 600 | übernimmt Gebäude |
| Praktikant | 800 | sammelt Kaffee |
| Saugroboter | 350 | schneller Späher |
| Bürostuhl-Panzer | 600 | Standardpanzer |
| Drucker-Artillerie | 900 | große Reichweite, Flächenschaden |
| Server-Mech | 1600 | schwerer Panzer |
| Quadrocopter | 800 | fliegt über alles hinweg |

## 🏢 Fraktionen

| Fraktion | Anführer | Stil |
|---|---|---|
| 💻 Standard-IT | Sabine Kernel | ausgewogen, keine Besonderheiten |
| 🚀 Startup-Bude | Finn Disrupt-Meyer | baut und produziert schneller, Einheiten sind flink, aber empfindlicher. Growth-Hacker auf E-Scootern und Pitch-Deck-Werfer |
| 🏛️ Konzern-IT | Dr. Gerlinde Stempel | langsam, aber zäh. Berater-Trupps und ein Change-Management-Panzer, der Gegner ausbremst |
| 📼 Retro-Admins | Horst Bandlauf | immun gegen Hacker. Lochkarten-Schützen, Mainframe-Koloss, und gefallene Einheiten kehren aus dem Bandarchiv zurück |

![Handbuch im Spiel](screenshots/handbuch.png)

## 📱 Auch auf dem Handy

Das Handy quer halten: Antippen wählt aus und gibt Befehle, ein Finger verschiebt die Karte, zwei Finger zoomen.

![Bunker-Devs auf dem Handy im Querformat](screenshots/handy.png)

## ⌨️ Steuerung (PC)

| Eingabe | Wirkung |
|---|---|
| Linksklick / Rahmen ziehen | auswählen (Shift fügt hinzu, Doppelklick wählt alle gleichen Typs) |
| Rechtsklick | bewegen, angreifen, Kaffee holen, Bunker besetzen, hacken, Sammelpunkt |
| A | Angriffsbewegung |
| S | Stopp |
| U | Bunker räumen |
| E | Gebäude aufrüsten |
| R | reparieren |
| X / Entf | abreißen |
| 1–9, Shift+1–9 | Gruppen wählen / speichern |
| H / Leertaste | zum HQ / zur Auswahl |
| Pfeiltasten, Bildschirmrand, Minikarte, Mausrad | Kamera und Zoom |
| + | Spieltempo |
| P / Esc | Pause |
| B | Chef-Taste |

## 🧪 Regressionstest

[`regressionstest.py`](regressionstest.py) spielt das Spiel mit Playwright im Zeitraffer durch und prüft alle Spielmodi auf allen Karten, Einzelfunktionen (Hacker, Drohne, Bunker, Reparieren, Abreißen …), Speichern und Laden, die Fraktionen, das Angriffsverhalten der KI und die Touch-Steuerung.

```bash
pip install playwright && playwright install chromium
python3 regressionstest.py index.html            # vollständig
python3 regressionstest.py index.html --schnell  # kürzer
```

Exit-Code 0 bedeutet: alles grün.

## 🛠️ Technik

- Eine HTML-Datei, reines JavaScript und Canvas, keine Abhängigkeiten, keine Netzwerkzugriffe
- Läuft in jedem aktuellen Browser (Chrome, Edge, Firefox, Safari)
- GitHub Pages liefert `index.html` direkt aus

---

*Bunker-Devs ist ein Fanprojekt mit eigenen Grafiken und frei erfundenen Figuren. Ähnlichkeiten mit real existierenden IT-Abteilungen sind rein zufällig.*
