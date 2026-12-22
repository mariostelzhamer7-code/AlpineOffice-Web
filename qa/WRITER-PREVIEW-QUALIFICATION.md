# AlpineWriter – Vorschau-Freigabecheck 0.1.84

Stand: 22.12.2026. **Weiterhin Vorschau, keine Freigabe als 1.0.**

## Reproduzierbare Ergebnisse

| Prüfung | Bewertung | Nachweis |
|---|---|---|
| Chromium: allgemeine Release-QA | 29/29 bestanden | [Workflow 51035590544](https://github.com/mariostelzhamer7-code/AlpineOffice-Web/actions/runs/51035590544) |
| Zustandsabhängige Interoperabilität | 5/5 bestanden | [Workflow 51035577306](https://github.com/mariostelzhamer7-code/AlpineOffice-Web/actions/runs/51035577306) |
| Zusatzdateien (0.1.83) | 7/7 Testfälle, teilweise Aufgaben | [Workflow 51035202288](https://github.com/mariostelzhamer7-code/AlpineOffice-Web/actions/runs/51035202288) |
| Firefox und WebKit, Linux | 8/8, DOM, DOCX/ODT, responsive Dialoge, abgeschalteter HTTP-Server; keine iOS-Hardware | [Workflow 51037584110](https://github.com/mariostelzhamer7-code/AlpineOffice-Web/actions/runs/51037584110) |
| Original-Easy4Me-Datenquellen und Zwischenablage | 6/6; fünf Seriendruckfälle mit DOCX/XLSX, zwei Empfänger je Fall, DOCX/PDF; separates Adress-Testfeld, keine vollständige Aufgabenbewertung | [Workflow 51038227379](https://github.com/mariostelzhamer7-code/AlpineOffice-Web/actions/runs/51038227379) |
| Matterhorn – Textlayout, Originalbilder und Menüband-Zustände | 3/3 bestanden, native DOCX-Bildanker, RGB-Rahmen und drei Originalbilder; weitere Einzelaufgaben offen | [Workflow 51038481034](https://github.com/mariostelzhamer7-code/AlpineOffice-Web/actions/runs/51038481034) |
| LibreOffice (26.8.0.0.alpha0) | Natives DOCX und ODT mit Text, Bild, Tabellenspalten, verbundenen Zellen und zwei A4-Seiten gerendert; Tabellenbreiten nicht identisch | Vorheriger Vergleich 0.1.84 |

Der zweite WebKit-Offline-Test schaltete den HTTP-Zugriff ab, statt die fehlerhafte Offline-Emulation des Browsers zu verwenden. Die App öffnete Dokumente, speicherte Änderungen und lud sie erneut bei unerreichbarem Server.

## Freigabeblocker / weiterhin offen

- [ ] Jede einzelne Easy4Me-Aufgabe inkl. Zusatzaufgaben und Ergebnisvergleich mit Vorgabe durchführen. Import/Export und Funktions-Stichproben sind **keine** vollständige Prüfungsbewertung.
- [ ] Originaldateien und Ergebnisse in installiertem Microsoft Word 2024 vergleichen.
- [ ] Echte iPhones/iPads: PWA-Installation, Touch/Tastatur, Offline-Kaltstart, Dateiaustausch, Speicherverhalten.
- [ ] Physischer Drucker: Seitenränder, Skalierung, Farbausgabe, Mehrseitigkeit, Druckdialog und Druckkopf/-fuß.
- [ ] Komplexe Word-/LibreOffice-Layoutfälle pixelgenau vergleichen (Schriften, Tabellenbreiten, Umbruch und Objekte).
- [ ] Vollständige Office-Suite fertigstellen (Calc, weitere Module), bevor Version 1.0 freigegeben wird.

Tests am realen iPhone/iPad/Windows-Drucker sind aktuell mangels verfügbarer Geräte nicht durchgeführt. Keine Behauptung vollständiger Word-Kompatibilität. 
