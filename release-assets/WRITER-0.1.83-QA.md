# AlpineWriter 0.1.83 – Freigabeprüfung (22.12.2026)

Status: geprüfter Vorschau-Kandidat; keine Freigabe für AlpineOffice 1.0.

## Änderungen
- Bild-Formatpinsel übernimmt Rahmenfarbe und -stärke, ohne die Zielbildgröße zu ändern.
- Grammatikprüfung behandelt weiche Zeilenumbrüche als Grenzen; weitere feste Wendungen.
- Tastaturfokus sichtbar; kleinere Dialoge auf schmalen Bildschirmen.
- Enthält die Bildrahmen-Importkorrektur aus 0.1.82.

## Ergebnisse
- 29/29 Haupttests: https://github.com/mariostelzhamer7-code/AlpineOffice-Web/actions/runs/51033758541
- 4/4 praktische Tests: https://github.com/mariostelzhamer7-code/AlpineOffice-Web/actions/runs/51033764515
- 3/3 erweiterte Tests: https://github.com/mariostelzhamer7-code/AlpineOffice-Web/actions/runs/51033843486
- Audit auf 0.1.82: 242 Bedienelemente, 233 beobachtete Reaktionen, 8 ohne messbare Änderung, 1 ausgeblendetes Bedienelement. https://github.com/mariostelzhamer7-code/AlpineOffice-Web/actions/runs/50900301879
- Lokale statische Prüfung: österreichisches Wörterbuch, 161.922 Thesaurus-Stichwörter, Offline-Cache mit 38 Ressourcen.
- 1000 Absätze nach Neuladen vollständig erhalten.
- Native A4-Druck-PDF: links 56,68 pt; rechter Textabschluss 538,82 pt bei 2 cm Rand; kein Browserkopf/Fuß.
- 15 Easy4Me-DOCX-Arbeitsdateien: geprüfte Wörter vollständig beim Reimport wiedergefunden; Anzahl der importierten Tabellen/Bilder unverändert.
- Praktische Teilaufgaben: Bewerbung (Hauptdokument), Brasilien (Tabellenzeilen und Seitenformat), Fram (Schrift und Layout). Zusätzliche Funktionsprüfungen: Formatpinsel, native Änderungsmarkierungen, Offline-Touch-Simulation.

## Noch offen
- Alle Easy4Me-Aufgaben und ihre Zusatzdateien vollständig bearbeiten und gegen die jeweilige Aufgabenstellung bewerten.
- Native Drucker unter Windows/macOS prüfen und reale iPhone-/iPad-Installation (Safari) testen.
- Komplexe Word-/LibreOffice-Vergleiche mit externer nativer Anwendung und längere Last-/Fehlerwiederherstellungstests.
- Restliche zustandsabhängige Menübefehle und Unterdialoge einzeln semantisch verifizieren.

Die automatisierten Tests arbeiten mit isolierten Browserprofilen und Testdokumenten. Die öffentliche Anwendung wird durch diese Prüfung nicht installiert oder aktualisiert.
