#!/usr/bin/env python3
"""
Allgemeines Werkzeug zum Ausfüllen des Anlage EKS PDF-Formulars.

Verwendung:
    python anlageeks_filler.py --input daten.json --output ausgefuellt.pdf
    python anlageeks_filler.py --create-template template.json
"""

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

DEFAULT_PDF = "anlageeks_ba033540.pdf"


def create_template() -> dict:
    """Erstellt ein Template mit allen verfügbaren Feldern."""
    return {
        "_hinweis": "Alle Beträge im deutschen Format (z.B. 250,27). Leere Felder = 0,00 oder leer lassen.",
        "personendaten": {
            "vorname": "Darko",
            "nachname": "Luketic",
            "geburtsdatum": "13.12.1974",
            "bg_nummer": "",
        },
        "selbststaendige_person": {
            "_hinweis": "Falls identisch mit antragstellender Person, kann dieser Abschnitt weggelassen werden",
            "vorname": "",
            "nachname": "",
            "geburtsdatum": "",
        },
        "zeitraum": {
            "von": "01.07.2025",
            "bis": "31.12.2025",
            "abschliessend": True,
            "_hinweis_abschliessend": "true = abschließend, false = vorläufig",
        },
        "tabellen_angaben": {
            "abschliessend": True,
            "_hinweis": "Angaben in den Tabellen: abschließend oder vorläufig",
        },
        "unternehmen": {
            "firmenname": "icod.de Darko Luketic",
            "strasse": "Nördliche Ringstr.",
            "hausnummer": "59",
            "plz": "73033",
            "ort": "Göppingen",
            "gewerbe": "Internetdienstleistungen",
            "beginn": "04.2004",
            "ende": "",
            "rechtsform": "Einzelunternehmung",
        },
        "weitere_angaben": {
            "wohnstaette_gewerblich": False,
            "anzahl_raeume": "",
            "flaeche_qm": "",
            "produkte_kostenfrei": False,
            "personal_beschaeftigt": False,
            "anzahl_beschaeftigte": "",
            "weiteres_personal_geplant": False,
            "anzahl_weiteres_personal": "",
            "einstellung_ab": "",
            "umsatzsteuerpflichtig": True,
            "zuschuesse": False,
            "zuschuesse_beantragt": False,
            "darlehen": False,
            "darlehen_hoehe": "",
            "darlehen_geldeingang": "",
            "darlehen_rueckzahlung_beginn": "",
            "darlehen_tilgungsrate": "",
            "darlehen_betriebsausgaben_art": "",
            "darlehen_betriebsausgaben_hoehe": "",
        },
        "fahrzeug": {
            "kilometer_betrieblich": "",
            "kilometer_privat": "",
            "strecke_wohnung_betrieb_km": "",
            "arbeitstage_pro_woche": "",
        },
        "verpflegung": {
            "mehraufwand_arbeitstage_monat": "",
            "_hinweis": "Anzahl Arbeitstage im Monat mit Mehraufwendungen für Verpflegung",
        },
        "weitere_punkte": {
            "kind_nicht_wohnhaft": None,
            "_hinweis_kind": "true/false - Kind wohnt nicht in der BG",
            "unterhalt_zahlungen": None,
            "_hinweis_unterhalt": "true/false - Unterhaltszahlungen",
            "ausgaben_fahrtkosten": None,
            "_hinweis_fahrt": "true/false - Ausgaben für Fahrtkosten",
            "mehraufwand_verpflegung": None,
            "_hinweis_verpflegung": "true/false - Mehraufwand für Verpflegung",
        },
        "betriebseinnahmen": {
            "monate": [
                "Juli 2025",
                "August 2025",
                "September 2025",
                "Oktober 2025",
                "November 2025",
                "Dezember 2025",
            ],
            "_hinweis_monate": "6 Monate - werden als Spaltenüberschriften verwendet",
            "A1_betriebseinnahmen": [0.0, 250.27, 0.0, 0.0, 0.0, 0.0],
            "A2_privatentnahmen_waren": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "A3_sonstige_einnahmen": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "A4_zuwendungen_dritte": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "A5_1_vereinnahmte_ust": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "A5_2_ust_privatentnahmen": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "A5_3_erstattete_ust": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "anmerkungen": "",
        },
        "betriebsausgaben_teil1": {
            "_hinweis": "Tabelle B Teil1 - Grundlegende Betriebsausgaben",
            "B1_wareneinkauf": [139.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "B2_1_personalkosten_vollzeit": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "B2_2_personalkosten_teilzeit": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "B2_3_personalkosten_geringfuegig": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "B2_4_personalkosten_familie": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "B3_raumkosten": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "B4_versicherungen": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "B5_werbung": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "anmerkungen": "",
        },
        "betriebsausgaben_teil2": {
            "_hinweis": "Tabelle B Teil2 - KFZ, Reisekosten, Investitionen",
            "B6_1_kfz_steuern": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "B6_2_kfz_versicherung": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "B6_3_kfz_betriebskosten": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "B6_4_kfz_reparatur": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "abzueglich_privat_km": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "B6_5_privat_kfz_betrieblich": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "B7_1_reise_uebernachtung": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "B7_2_reise_nebenkosten": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "B7_3_reise_verkehrsmittel": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "B8_investitionen": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "B9_investitionen_zuwendungen": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "B10_abschreibungen": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "B10_2_geschaeftswert": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "B10_3_sonst_abschreibungen": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "anmerkungen": "",
        },
        "betriebsausgaben_teil3": {
            "_hinweis": "Tabelle B Teil3 - Sonstige Ausgaben, Darlehen, USt",
            "B11_telefonkosten": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "B12_beratungskosten": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "B13_beitraege": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "B14_1_sonstige_1": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "B14_2_sonstige_2": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "B14_3_sonstige_3": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "B14_4_sonstige_4": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "B14_5_weitere_ausgaben": [106.4, 716.03, 187.63, 665.28, 137.95, 160.98],
            "B15_einlagen": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "B16_tilgung_darlehen": [0.0, 253.54, 0.0, 0.0, 0.0, 0.0],
            "B17_gezahlte_vorsteuer": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "B18_gezahlte_ust": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "anmerkungen": "B17-B18: TODO: USt/Vorsteuer aus Rechnungen/Voranmeldungen prüfen",
        },
        "tabelle_c": {
            "_hinweis": "Absetzungen vom Einkommen",
            "C1_steuer_vorauszahlungen": {"betrag": "", "rhythmus": ""},
            "C2_pflichtbeitraege_kv_pv_rv": {"betrag": "", "rhythmus": ""},
            "C3_private_kv_pv": {"betrag": "", "rhythmus": ""},
            "C4_beitraege_rv": {"betrag": "", "rhythmus": ""},
            "C5_lebensversicherung": {"betrag": "", "rhythmus": ""},
            "C6_versorgungseinrichtung": {"betrag": "", "rhythmus": ""},
            "C7_kfz_haftpflicht": {"betrag": "", "rhythmus": ""},
            "C8_gesetzl_versicherungen": {"betrag": "", "rhythmus": ""},
            "C9_riester_rente": {"betrag": "", "rhythmus": ""},
            "C10_sonstige": {"betrag": "", "rhythmus": ""},
            "anmerkungen": "TODO: Beiträge KV/PV/RV, Steuer-Vorauszahlungen etc. ergänzen",
        },
        "unterschriften": {
            "_hinweis": "Unterschriften - Datum leer lassen für handschriftliche Unterschrift",
            "datum_antragstellend": "",
            "datum_betreuer": "",
            "vorname_selbststaendig": "Darko",
            "nachname_selbststaendig": "Luketic",
            "datum_selbststaendig": "",
        },
    }


def format_currency(value) -> str:
    """Formatiert eine Zahl im deutschen Währungsformat."""
    if value is None or value == "":
        return ""
    if isinstance(value, str):
        return value
    return f"{float(value):,.2f}".replace(".", ",")


def get_list(data: dict, key: str, default: list = None) -> list:
    """Holt eine Liste aus den Daten oder gibt Default zurück."""
    if default is None:
        default = [0.0] * 6
    result = data.get(key, default)
    if not isinstance(result, list):
        return default
    return result


def build_field_dict(data: dict) -> dict:
    """Baut das Dictionary für die PDF-Felder aus den Eingabedaten."""
    fields = {}

    # Personendaten
    p = data.get("personendaten", {})
    fields["txtfPersonVorname"] = p.get("vorname", "")
    fields["txtfPersonNachname"] = p.get("nachname", "")
    fields["datePersonGebDatum"] = p.get("geburtsdatum", "")
    fields["txtfBGNr"] = p.get("bg_nummer", "")

    # Selbständige Person (falls abweichend)
    s = data.get("selbststaendige_person", {})
    if s:
        fields["txtfDritteVorname"] = s.get("vorname", p.get("vorname", ""))
        fields["txtfDritteNachname"] = s.get("nachname", p.get("nachname", ""))
        fields["dateDritteGebDatum"] = s.get("geburtsdatum", p.get("geburtsdatum", ""))
    else:
        fields["txtfDritteVorname"] = p.get("vorname", "")
        fields["txtfDritteNachname"] = p.get("nachname", "")
        fields["dateDritteGebDatum"] = p.get("geburtsdatum", "")

    # Zeitraum
    z = data.get("zeitraum", {})
    abschl = z.get("abschliessend", True)
    fields["chbxAngabenZeitVorl"] = "selektiert" if not abschl else ""
    fields["chbxAngabenZeitAbschl"] = "selektiert" if abschl else ""
    fields["dateBewilligungszeitraumVon"] = z.get("von", "")
    fields["dateBewilligungszeitraumBis"] = z.get("bis", "")

    # Tabellenangaben
    ta = data.get("tabellen_angaben", {})
    tab_abschl = ta.get("abschliessend", abschl)
    fields["chbxTaetigkeitAngabenVorl"] = "selektiert" if not tab_abschl else ""
    fields["chbxTaetigkeitAngabenAbschl"] = "selektiert" if tab_abschl else ""

    # Unternehmen
    u = data.get("unternehmen", {})
    fields["txtfTaetigkeitFirmenname"] = u.get("firmenname", "")
    fields["txtfTaetigkeitStr"] = u.get("strasse", "")
    fields["txtfTaetigkeitHausnr"] = u.get("hausnummer", "")
    fields["txtfTaetigkeitPlz"] = u.get("plz", "")
    fields["txtfTaetigkeitOrt"] = u.get("ort", "")
    fields["txtfTaetigkeitGewerbe"] = u.get("gewerbe", "")
    fields["dateTaetigkeitBeginn"] = u.get("beginn", "")
    fields["dateTaetigkeitEnde"] = u.get("ende", "")
    fields["txtfTaetigkeitRechtsform"] = u.get("rechtsform", "")

    # Weitere Angaben
    w = data.get("weitere_angaben", {})
    fields["rbtnTaetigkeitWohnstaette"] = (
        "ja" if w.get("wohnstaette_gewerblich") else "nein"
    )
    fields["numfAnzahlRaume"] = (
        str(w.get("anzahl_raeume", "")) if w.get("anzahl_raeume") else ""
    )
    fields["numfFlaeche"] = str(w.get("flaeche_qm", "")) if w.get("flaeche_qm") else ""
    fields["rbtnTaetigkeitProdukte"] = "ja" if w.get("produkte_kostenfrei") else "nein"
    fields["rbtnTaetigkeitPersonal"] = (
        "ja" if w.get("personal_beschaeftigt") else "nein"
    )
    fields["numfAnzahlBeschaeftigte"] = (
        str(w.get("anzahl_beschaeftigte", "")) if w.get("anzahl_beschaeftigte") else ""
    )
    fields["rbtnTaetigkeitWeiteresPersonal"] = (
        "ja" if w.get("weiteres_personal_geplant") else "nein"
    )
    fields["numfAnzahlWeiteresPersonal"] = (
        str(w.get("anzahl_weiteres_personal", ""))
        if w.get("anzahl_weiteres_personal")
        else ""
    )
    fields["dateEinstellung"] = w.get("einstellung_ab", "")
    fields["rbtnTaetigkeitUStpflicht"] = (
        "ja"
        if w.get("umsatzsteuerpflichtig", True)
        else "nein, im Abschnitt G entfallen die Angaben zur Umsatzsteuer und zur Vorsteuer"
    )
    fields["rbtnTaetigkeitZuschuesse"] = (
        "ja, fuegen Sie Nachweise zum Leistungstraeger sowie zur Art, Dauer und Hoehe des Zuschusses bei"
        if w.get("zuschuesse")
        else "nein"
    )
    fields["rbtnTaetigkeitZuschuessBeantragt"] = (
        "ja, fuegen Sie soweit moeglich Nachweise ueber die Antragstellung bei"
        if w.get("zuschuesse_beantragt")
        else "nein"
    )
    fields["rbtnTaetigkeitDarlehen"] = (
        "ja, fuegen Sie Nachweise bei, zum Beispiel Darlehensbescheid, Kontoauszug, Investitionsausgaben"
        if w.get("darlehen")
        else "nein"
    )
    fields["numfDarlehenHoehe"] = w.get("darlehen_hoehe", "")
    fields["dateGeldeingang"] = w.get("darlehen_geldeingang", "")
    fields["dateRueckzahlungBeginn"] = w.get("darlehen_rueckzahlung_beginn", "")
    fields["numfTilgungsrateMonatlich"] = w.get("darlehen_tilgungsrate", "")
    fields["txtfDarlehenBetriebsausgaben"] = w.get("darlehen_betriebsausgaben_art", "")
    fields["numfDarlehenBetriebsausgabenHoehe"] = w.get(
        "darlehen_betriebsausgaben_hoehe", ""
    )

    # Fahrzeug
    f = data.get("fahrzeug", {})
    fields["numfKilometerBetrieblich"] = (
        str(f.get("kilometer_betrieblich", ""))
        if f.get("kilometer_betrieblich")
        else ""
    )
    fields["numfKilometerPrivat"] = (
        str(f.get("kilometer_privat", "")) if f.get("kilometer_privat") else ""
    )
    fields["numfStreckeWohnungBetrieb"] = (
        str(f.get("strecke_wohnung_betrieb_km", ""))
        if f.get("strecke_wohnung_betrieb_km")
        else ""
    )
    fields["numfStreckeArbeitstage"] = (
        str(f.get("arbeitstage_pro_woche", ""))
        if f.get("arbeitstage_pro_woche")
        else ""
    )

    # Verpflegung
    v = data.get("verpflegung", {})
    fields["numfArbeitstageMehraufwandVerpflegung"] = (
        str(v.get("mehraufwand_arbeitstage_monat", ""))
        if v.get("mehraufwand_arbeitstage_monat")
        else ""
    )

    # Weitere Punkte (Radio Buttons)
    wp = data.get("weitere_punkte", {})
    if wp.get("kind_nicht_wohnhaft") is not None:
        fields["rbtnDritteKindNichtWohnhaft"] = (
            "ja" if wp.get("kind_nicht_wohnhaft") else "nein"
        )
    if wp.get("unterhalt_zahlungen") is not None:
        fields["rbtnDritteUnterhalt"] = (
            "ja" if wp.get("unterhalt_zahlungen") else "nein"
        )
    if wp.get("ausgaben_fahrtkosten") is not None:
        fields["rbtnDritteAusgabenFahrt"] = (
            "ja" if wp.get("ausgaben_fahrtkosten") else "nein"
        )
    if wp.get("mehraufwand_verpflegung") is not None:
        fields["rbtnDritteMehraufwandVerpflegung"] = (
            "ja" if wp.get("mehraufwand_verpflegung") else "nein"
        )

    # === TABELLE A - Betriebseinnahmen ===
    ein = data.get("betriebseinnahmen", {})

    # Monate als Spaltenüberschriften
    monate = ein.get("monate", [""] * 6)
    for i, m in enumerate(monate[:6]):
        fields[f"txtfTab_Z1_S{i + 2}"] = m

    # Einnahmen-Zeilen
    einnahmen_rows = [
        ("Z2", "A1_betriebseinnahmen"),
        ("Z3", "A2_privatentnahmen_waren"),
        ("Z4", "A3_sonstige_einnahmen"),
        ("Z5", "A4_zuwendungen_dritte"),
        ("Z6", "A5_1_vereinnahmte_ust"),
        ("Z7", "A5_2_ust_privatentnahmen"),
        ("Z8", "A5_3_erstattete_ust"),
    ]

    sum_einnahmen = [0.0] * 6
    for row, key in einnahmen_rows:
        values = get_list(ein, key)
        for i, v in enumerate(values[:6]):
            fields[f"numfTabA_{row}_S{i + 2}"] = format_currency(v)
            sum_einnahmen[i] += float(v) if v else 0.0

    # Summe Betriebseinnahmen
    for i, s in enumerate(sum_einnahmen):
        fields[f"numfTabA_Z9_S{i + 2}"] = format_currency(s)

    fields["txtAreaTabaAnmerkungen"] = ein.get("anmerkungen", "")

    # === TABELLE B - Teil 1 ===
    b1 = data.get("betriebsausgaben_teil1", {})

    b1_rows = [
        ("Z2", "B1_wareneinkauf"),
        ("Z3", "B2_1_personalkosten_vollzeit"),
        ("Z4", "B2_2_personalkosten_teilzeit"),
        ("Z5", "B2_3_personalkosten_geringfuegig"),
        ("Z6", "B2_4_personalkosten_familie"),
        ("Z7", "B3_raumkosten"),
        ("Z8", "B4_versicherungen"),
        ("Z9", "B5_werbung"),
    ]

    sum_b1 = [0.0] * 6
    for row, key in b1_rows:
        values = get_list(b1, key)
        for i, v in enumerate(values[:6]):
            fields[f"numfTabB1_{row}_S{i + 2}"] = format_currency(v)
            sum_b1[i] += float(v) if v else 0.0

    # Zwischensumme B1
    for i, s in enumerate(sum_b1):
        fields[f"numfTabB1_Z10_S{i + 2}"] = format_currency(s)

    fields["txtAreaTabB1Anmerkungen"] = b1.get("anmerkungen", "")

    # === TABELLE B - Teil 2 ===
    b2 = data.get("betriebsausgaben_teil2", {})

    # Übertrag aus B1
    for i, s in enumerate(sum_b1):
        fields[f"numfTabB2_Z2_S{i + 2}"] = format_currency(s)

    b2_rows = [
        ("Z3", "B6_1_kfz_steuern"),
        ("Z4", "B6_2_kfz_versicherung"),
        ("Z5", "B6_3_kfz_betriebskosten"),
        ("Z6", "B6_4_kfz_reparatur"),
        ("Z7", "abzueglich_privat_km"),
        ("Z8", "B6_5_privat_kfz_betrieblich"),
        ("Z9", "B7_1_reise_uebernachtung"),
        ("Z10", "B7_2_reise_nebenkosten"),
        ("Z11", "B7_3_reise_verkehrsmittel"),
        ("Z12", "B8_investitionen"),
        ("Z13", "B9_investitionen_zuwendungen"),
        ("Z14", "B10_abschreibungen"),
        ("Z15", "B10_2_geschaeftswert"),
        ("Z16", "B10_3_sonst_abschreibungen"),
    ]

    sum_b2_extra = [0.0] * 6
    for row, key in b2_rows:
        values = get_list(b2, key)
        for i, v in enumerate(values[:6]):
            fields[f"numfTabB2_{row}_S{i + 2}"] = format_currency(v)
            sum_b2_extra[i] += float(v) if v else 0.0

    fields["txtAreaTabB2Anmerkungen"] = b2.get("anmerkungen", "")

    # === TABELLE B - Teil 3 ===
    b3 = data.get("betriebsausgaben_teil3", {})

    # Übertrag aus B1
    for i, s in enumerate(sum_b1):
        fields[f"numfTabB3_Z2_S{i + 2}"] = format_currency(s)

    b3_rows = [
        ("Z3", "B11_telefonkosten"),
        ("Z4", "B12_beratungskosten"),
        ("Z5", "B13_beitraege"),
        ("Z6", "B14_1_sonstige_1"),
        ("Z7", "B14_2_sonstige_2"),
        ("Z8", "B14_3_sonstige_3"),
        ("Z9", "B14_4_sonstige_4"),
        ("Z10", "B14_5_weitere_ausgaben"),
        ("Z11", "B15_einlagen"),
        ("Z12", "B16_tilgung_darlehen"),
        ("Z13", "B17_gezahlte_vorsteuer"),
        ("Z14", "B18_gezahlte_ust"),
    ]

    sum_b3 = [0.0] * 6
    for row, key in b3_rows:
        values = get_list(b3, key)
        for i, v in enumerate(values[:6]):
            fields[f"numfTabB3_{row}_S{i + 2}"] = format_currency(v)
            sum_b3[i] += float(v) if v else 0.0

    # Summe Betriebsausgaben (B1 + B3)
    sum_ausgaben = [sum_b1[i] + sum_b3[i] for i in range(6)]
    for i, s in enumerate(sum_ausgaben):
        fields[f"numfTabB3_Z15_S{i + 2}"] = format_currency(s)

    # Gewinn
    gewinn = [sum_einnahmen[i] - sum_ausgaben[i] for i in range(6)]
    for i, g in enumerate(gewinn):
        fields[f"numfTabB3_Z16_S{i + 2}"] = format_currency(g)

    fields["txtAreaTabB3Anmerkungen"] = b3.get("anmerkungen", "")

    # === TABELLE C ===
    c = data.get("tabelle_c", {})
    c_rows = [
        ("Z2", "C1_steuer_vorauszahlungen"),
        ("Z3", "C2_pflichtbeitraege_kv_pv_rv"),
        ("Z4", "C3_private_kv_pv"),
        ("Z5", "C4_beitraege_rv"),
        ("Z6", "C5_lebensversicherung"),
        ("Z7", "C6_versorgungseinrichtung"),
        ("Z8", "C7_kfz_haftpflicht"),
        ("Z9", "C8_gesetzl_versicherungen"),
        ("Z10", "C9_riester_rente"),
        ("Z11", "C10_sonstige"),
    ]

    for row, key in c_rows:
        entry = c.get(key, {})
        fields[f"numfTabC_{row}_S2"] = entry.get("betrag", "")
        fields[f"txtfTabC_{row}_S3"] = entry.get("rhythmus", "")

    fields["txtAreaTabCAnmerkungen"] = c.get("anmerkungen", "")

    # === Unterschriften ===
    unt = data.get("unterschriften", {})
    fields["dateUnterschriftPerson"] = unt.get("datum_antragstellend", "")
    fields["dateUnterschriftBetreuer"] = unt.get("datum_betreuer", "")
    fields["txtfUnterschriftSelbstVorname"] = unt.get("vorname_selbststaendig", "")
    fields["txtfUnterschriftSelbstNachname"] = unt.get("nachname_selbststaendig", "")
    fields["dateUnterschriftSelbststaendigePerson"] = unt.get(
        "datum_selbststaendig", ""
    )

    return fields, sum_einnahmen, sum_ausgaben


def create_fdf(fields: dict) -> bytes:
    """Erstellt eine FDF-Datei aus den Feldwerten (Latin-1 kodiert)."""
    fdf = b"""%FDF-1.2
%\xe2\xe3\xcf\xd3
1 0 obj
<<
/FDF 
<<
/Fields [
"""
    for name, value in fields.items():
        if value and value != "Off":
            escaped = (
                str(value).replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
            )
            try:
                encoded = escaped.encode("latin-1")
            except UnicodeEncodeError:
                encoded = (
                    escaped.encode("utf-8")
                    .decode("latin-1", errors="replace")
                    .encode("latin-1")
                )
            fdf += f"<<\n/T ({name})\n/V ({encoded.decode('latin-1')})\n>>\n".encode(
                "latin-1"
            )
        else:
            fdf += f"<<\n/T ({name})\n/V ()\n>>\n".encode("latin-1")

    fdf += b"""]
>>
>>
endobj
trailer
<<
/Root 1 0 R
>>
%%EOF
"""
    return fdf


def fill_pdf(
    input_pdf: str, output_pdf: str, data: dict
) -> tuple[str | None, list[float] | None, list[float] | None]:
    """Füllt das PDF-Formular mit den übergebenen Daten mittels pdftk."""
    fields, sum_einn, sum_aus = build_field_dict(data)

    with tempfile.NamedTemporaryFile(mode="wb", suffix=".fdf", delete=False) as f:
        f.write(create_fdf(fields))
        fdf_path = f.name

    try:
        result = subprocess.run(
            ["pdftk", input_pdf, "fill_form", fdf_path, "output", output_pdf],
            capture_output=True,
            text=True,
        )

        if result.returncode != 0:
            print(f"Fehler beim Ausfüllen: {result.stderr}")
            return None, None, None

        print(f"PDF erfolgreich ausgefüllt: {output_pdf}")
        return output_pdf, sum_einn, sum_aus

    finally:
        Path(fdf_path).unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(
        description="Füllt das Anlage EKS PDF-Formular aus.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Beispiele:
  %(prog)s --create-template meinedaten.json
  %(prog)s --input meinedaten.json --output ausgefuellt.pdf
  %(prog)s --input meinedaten.json  # automatischer Ausgabename
        """,
    )

    parser.add_argument("--input", "-i", help="JSON-Datei mit den Formulardaten")
    parser.add_argument("--output", "-o", help="Ausgabedatei für das ausgefüllte PDF")
    parser.add_argument(
        "--create-template", "-t", help="Erstellt eine Template-JSON-Datei"
    )
    parser.add_argument(
        "--pdf", default=DEFAULT_PDF, help=f"Eingabe-PDF (Standard: {DEFAULT_PDF})"
    )

    args = parser.parse_args()

    if args.create_template:
        template = create_template()
        with open(args.create_template, "w", encoding="utf-8") as f:
            json.dump(template, f, indent=2, ensure_ascii=False)
        print(f"Template erstellt: {args.create_template}")
        return

    if not args.input:
        parser.error("--input ist erforderlich (oder --create-template)")

    with open(args.input, "r", encoding="utf-8") as f:
        data = json.load(f)

    if args.output:
        output = args.output
    else:
        z = data.get("zeitraum", {})
        von = z.get("von", "unbekannt").replace(".", "-")
        bis = z.get("bis", "unbekannt").replace(".", "-")
        output = f"anlageeks_{von}_{bis}_ausgefuellt.pdf"

    result = fill_pdf(args.pdf, output, data)

    if result[0]:
        _, sum_einn, sum_aus = result
        if sum_einn is None or sum_aus is None:
            return
        print("\nZusammenfassung:")
        z = data.get("zeitraum", {})
        print(f"  Zeitraum: {z.get('von', '')} bis {z.get('bis', '')}")
        print(f"  Betriebseinnahmen gesamt: {format_currency(sum(sum_einn))} €")
        print(f"  Betriebsausgaben gesamt: {format_currency(sum(sum_aus))} €")
        print(f"  Gewinn/Verlust: {format_currency(sum(sum_einn) - sum(sum_aus))} €")


if __name__ == "__main__":
    main()
