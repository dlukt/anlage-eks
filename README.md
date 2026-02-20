# Anlage EKS PDF Filler

Werkzeug zum Ausfüllen des amtlichen Formulars "Anlage EKS" (Einkommen aus selbständiger/freiberuflicher Tätigkeit).

## Verwendung

```bash
# Template erstellen
python3 anlageeks_filler.py --create-template meine_daten.json

# Template bearbeiten
nano meine_daten.json

# PDF generieren
python3 anlageeks_filler.py --input meine_daten.json

# Mit anderer Ausgabedatei
python3 anlageeks_filler.py --input meine_daten.json --output ausgefuellt.pdf
```

## JSON-Schema Dokumentation

### personendaten

Personendaten der antragstellenden Person.

| Feld | Typ | Beschreibung |
|------|-----|--------------|
| `vorname` | string | Vorname |
| `nachname` | string | Nachname |
| `geburtsdatum` | string | Geburtsdatum im Format TT.MM.JJJJ |
| `bg_nummer` | string | Nummer der Bedarfsgemeinschaft (optional) |

### selbststaendige_person

Daten der selbständigen Person, falls abweichend von der antragstellenden Person. Kann weggelassen werden, wenn identisch.

| Feld | Typ | Beschreibung |
|------|-----|--------------|
| `vorname` | string | Vorname |
| `nachname` | string | Nachname |
| `geburtsdatum` | string | Geburtsdatum im Format TT.MM.JJJJ |

### zeitraum

Bewilligungszeitraum des Formulars.

| Feld | Typ | Beschreibung |
|------|-----|--------------|
| `von` | string | Beginn des Zeitraums (TT.MM.JJJJ) |
| `bis` | string | Ende des Zeitraums (TT.MM.JJJJ) |
| `abschliessend` | boolean | `true` = abschließend, `false` = vorläufig |

### tabellen_angaben

Art der Angaben in den Tabellen (Abschnitt G).

| Feld | Typ | Beschreibung |
|------|-----|--------------|
| `abschliessend` | boolean | `true` = abschließend, `false` = vorläufig |

### unternehmen

Angaben zum Unternehmen/Betrieb.

| Feld | Typ | Beschreibung |
|------|-----|--------------|
| `firmenname` | string | Name des Unternehmens |
| `strasse` | string | Straße der Betriebsstätte |
| `hausnummer` | string | Hausnummer |
| `plz` | string | Postleitzahl |
| `ort` | string | Ort |
| `gewerbe` | string | Art des Gewerbes/Tätigkeit |
| `beginn` | string | Beginn der Tätigkeit (MM.JJJJ) |
| `ende` | string | Ende der Tätigkeit (MM.JJJJ), falls beendet |
| `rechtsform` | string | Rechtsform (z.B. "Einzelunternehmung", "GmbH") |

### weitere_angaben

Weitere Angaben zum Unternehmen.

| Feld | Typ | Beschreibung |
|------|-----|--------------|
| `wohnstaette_gewerblich` | boolean | Wird die Wohnung gewerblich genutzt? |
| `anzahl_raeume` | string | Anzahl gewerblich genutzter Räume |
| `flaeche_qm` | string | Gewerblich genutzte Fläche in m² |
| `produkte_kostenfrei` | boolean | Werden Produkte kostenfrei überlassen? |
| `personal_beschaeftigt` | boolean | Wird Personal beschäftigt? |
| `anzahl_beschaeftigte` | string | Anzahl der Beschäftigten |
| `weiteres_personal_geplant` | boolean | Ist weiteres Personal geplant? |
| `anzahl_weiteres_personal` | string | Anzahl des geplanten Personals |
| `einstellung_ab` | string | Geplante Einstellung ab (TT.MM.JJJJ) |
| `umsatzsteuerpflichtig` | boolean | Umsatzsteuerpflichtig? |
| `zuschuesse` | boolean | Werden Zuschüsse erhalten? |
| `zuschuesse_beantragt` | boolean | Sind Zuschüsse beantragt? |
| `darlehen` | boolean | Wurde ein Darlehen aufgenommen? |
| `darlehen_hoehe` | string | Höhe des Darlehens |
| `darlehen_geldeingang` | string | Datum des Geldeingangs (TT.MM.JJJJ) |
| `darlehen_rueckzahlung_beginn` | string | Beginn der Rückzahlung (TT.MM.JJJJ) |
| `darlehen_tilgungsrate` | string | Monatliche Tilgungsrate |
| `darlehen_betriebsausgaben_art` | string | Art der finanzierten Betriebsausgaben |
| `darlehen_betriebsausgaben_hoehe` | string | Höhe der finanzierten Betriebsausgaben |

### fahrzeug

Angaben zu betrieblichen Fahrten.

| Feld | Typ | Beschreibung |
|------|-----|--------------|
| `kilometer_betrieblich` | string | Betrieblich gefahrene Kilometer |
| `kilometer_privat` | string | Privat gefahrene Kilometer |
| `strecke_wohnung_betrieb_km` | string | Einfache Strecke Wohnung-Betrieb in km |
| `arbeitstage_pro_woche` | string | Arbeitstage pro Woche |

### verpflegung

Angaben zu Verpflegungsmehraufwand.

| Feld | Typ | Beschreibung |
|------|-----|--------------|
| `mehraufwand_arbeitstage_monat` | string | Anzahl Arbeitstage/Monat mit Mehraufwand |

### weitere_punkte

Weitere Ja/Nein-Fragen.

| Feld | Typ | Beschreibung |
|------|-----|--------------|
| `kind_nicht_wohnhaft` | boolean/null | Kind wohnt nicht in der BG |
| `unterhalt_zahlungen` | boolean/null | Unterhaltszahlungen |
| `ausgaben_fahrtkosten` | boolean/null | Ausgaben für Fahrtkosten |
| `mehraufwand_verpflegung` | boolean/null | Mehraufwand für Verpflegung |

### betriebseinnahmen

Tabelle A - Betriebseinnahmen für 6 Monate.

| Feld | Typ | Beschreibung |
|------|-----|--------------|
| `monate` | array[string] | 6 Monatsbezeichnungen als Spaltenüberschriften |
| `A1_betriebseinnahmen` | array[float] | Betriebseinnahmen pro Monat |
| `A2_privatentnahmen_waren` | array[float] | Privatentnahmen von Waren |
| `A3_sonstige_einnahmen` | array[float] | Sonstige betriebliche Einnahmen |
| `A4_zuwendungen_dritte` | array[float] | Zuwendungen von Dritten |
| `A5_1_vereinnahmte_ust` | array[float] | Vereinnahmte Umsatzsteuer |
| `A5_2_ust_privatentnahmen` | array[float] | USt auf Privatentnahmen |
| `A5_3_erstattete_ust` | array[float] | Vom Finanzamt erstattete USt |
| `anmerkungen` | string | Anmerkungen zu Tabelle A |

### betriebsausgaben_teil1

Tabelle B Teil 1 - Grundlegende Betriebsausgaben.

| Feld | Typ | Beschreibung |
|------|-----|--------------|
| `B1_wareneinkauf` | array[float] | Wareneinkauf |
| `B2_1_personalkosten_vollzeit` | array[float] | Personalkosten Vollzeit |
| `B2_2_personalkosten_teilzeit` | array[float] | Personalkosten Teilzeit |
| `B2_3_personalkosten_geringfuegig` | array[float] | Personalkosten geringfügig Beschäftigte |
| `B2_4_personalkosten_familie` | array[float] | Personalkosten mithelfende Familienangehörige |
| `B3_raumkosten` | array[float] | Betriebliche Raumkosten |
| `B4_versicherungen` | array[float] | Betriebliche Versicherungen/Beiträge |
| `B5_werbung` | array[float] | Kosten für Werbung |
| `anmerkungen` | string | Anmerkungen |

### betriebsausgaben_teil2

Tabelle B Teil 2 - KFZ, Reisekosten, Investitionen.

| Feld | Typ | Beschreibung |
|------|-----|--------------|
| `B6_1_kfz_steuern` | array[float] | KFZ-Steuern |
| `B6_2_kfz_versicherung` | array[float] | KFZ-Versicherung |
| `B6_3_kfz_betriebskosten` | array[float] | Laufende KFZ-Betriebskosten |
| `B6_4_kfz_reparatur` | array[float] | KFZ-Reparaturkosten |
| `abzueglich_privat_km` | array[float] | Abzüglich privat gefahrener km (0,10€/km) |
| `B6_5_privat_kfz_betrieblich` | array[float] | Privates KFZ betrieblich (0,10€/km) |
| `B7_1_reise_uebernachtung` | array[float] | Reisekosten Übernachtung |
| `B7_2_reise_nebenkosten` | array[float] | Reisekosten Nebenkosten |
| `B7_3_reise_verkehrsmittel` | array[float] | Kosten öffentliche Verkehrsmittel |
| `B8_investitionen` | array[float] | Investitionen |
| `B9_investitionen_zuwendungen` | array[float] | Investitionen aus Zuwendungen |
| `B10_abschreibungen` | array[float] | Abschreibungen |
| `B10_2_geschaeftswert` | array[float] | Geschäftswertabschreibung |
| `B10_3_sonst_abschreibungen` | array[float] | Sonstige Abschreibungen |
| `anmerkungen` | string | Anmerkungen |

### betriebsausgaben_teil3

Tabelle B Teil 3 - Sonstige Ausgaben, Darlehen, USt.

| Feld | Typ | Beschreibung |
|------|-----|--------------|
| `B11_telefonkosten` | array[float] | Telefonkosten |
| `B12_beratungskosten` | array[float] | Beratungskosten |
| `B13_beitraege` | array[float] | Beiträge |
| `B14_1_sonstige_1` | array[float] | Sonstige Betriebsausgaben 1 |
| `B14_2_sonstige_2` | array[float] | Sonstige Betriebsausgaben 2 |
| `B14_3_sonstige_3` | array[float] | Sonstige Betriebsausgaben 3 |
| `B14_4_sonstige_4` | array[float] | Sonstige Betriebsausgaben 4 |
| `B14_5_weitere_ausgaben` | array[float] | Weitere bisher nicht erfasste Ausgaben |
| `B15_einlagen` | array[float] | Einlagen |
| `B16_tilgung_darlehen` | array[float] | Tilgung betrieblicher Darlehen |
| `B17_gezahlte_vorsteuer` | array[float] | Gezahlte Vorsteuer |
| `B18_gezahlte_ust` | array[float] | An das Finanzamt gezahlte USt |
| `anmerkungen` | string | Anmerkungen |

### tabelle_c

Absetzungen vom Einkommen.

Jeder Eintrag hat die Struktur:
```json
{
  "betrag": "Betrag in Euro (deutsches Format, z.B. 250,27)",
  "rhythmus": "Zahlungsrhythmus (z.B. monatlich, vierteljährlich)"
}
```

| Feld | Beschreibung |
|------|--------------|
| `C1_steuer_vorauszahlungen` | Einkommensteuervorauszahlungen/-nachzahlungen |
| `C2_pflichtbeitraege_kv_pv_rv` | Pflichtbeiträge KV/PV/RV |
| `C3_private_kv_pv` | Private KV/PV oder freiwillige Beiträge |
| `C4_beitraege_rv` | Beiträge zur Rentenversicherung |
| `C5_lebensversicherung` | Beiträge kapitalbildende Lebensversicherung |
| `C6_versorgungseinrichtung` | Beiträge zu Versorgungseinrichtung |
| `C7_kfz_haftpflicht` | KFZ-Haftpflichtversicherung |
| `C8_gesetzl_versicherungen` | Gesetzlich vorgeschriebene Versicherungen |
| `C9_riester_rente` | Riester-Rente |
| `C10_sonstige` | Sonstige Absetzungsmöglichkeiten |
| `anmerkungen` | Anmerkungen zu Tabelle C |

### unterschriften

Unterschriftsfelder.

| Feld | Typ | Beschreibung |
|------|-----|--------------|
| `datum_antragstellend` | string | Datum Unterschrift antragstellende Person (leer für handschriftlich) |
| `datum_betreuer` | string | Datum Unterschrift Betreuer (leer für handschriftlich) |
| `vorname_selbststaendig` | string | Vorname selbständige Person (maschinenschriftlich) |
| `nachname_selbststaendig` | string | Nachname selbständige Person (maschinenschriftlich) |
| `datum_selbststaendig` | string | Datum Unterschrift selbständige Person (leer für handschriftlich) |

## Array-Format für Monatswerte

Alle Array-Felder enthalten 6 Werte, einen für jeden Monat des Bewilligungszeitraums:

```json
"wert": [monat1, monat2, monat3, monat4, monat5, monat6]
```

Beispiel:
```json
"A1_betriebseinnahmen": [0.0, 250.27, 0.0, 0.0, 0.0, 0.0]
```

## Formatregeln

- **Datum**: TT.MM.JJJJ (z.B. 01.07.2025)
- **Betrag**: Deutsches Zahlenformat mit Komma (z.B. 250,27)
- **Monatsbeginn**: MM.JJJJ (z.B. 04.2004)
- **Boolean**: `true` oder `false`
- **Leere Felder**: `""` für Strings, `0.0` für Zahlen

## Abhängigkeiten

- Python 3
- pdftk

## Dateien

- `anlageeks_filler.py` - Das Füll-Skript
- `anlageeks_template.json` - Template mit Beispieldaten
- `anlageeks_ba033540.pdf` - Original-PDF-Formular
