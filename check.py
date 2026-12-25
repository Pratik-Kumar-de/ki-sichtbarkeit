import re

# Rechtsformen am Ende vom Firmennamen
RECHTSFORM = r"\s+(GmbH\s*&\s*Co\.?\s*KG|GmbH|mbH|AG|UG|KG|OHG|GbR|e\.\s?K\.|e\.\s?V\.)$"


def namensvarianten(firma):
    """Aus "Musterfirma GmbH" wird ["Musterfirma GmbH", "Musterfirma"]."""
    firma = firma.strip()
    kurz = re.sub(RECHTSFORM, "", firma, flags=re.IGNORECASE).strip()
    return [firma] if kurz == firma else [firma, kurz]


def namensmuster(firma):
    # laengste Variante zuerst, sonst wird nur der kurze Teil markiert
    varianten = "|".join(re.escape(v) for v in namensvarianten(firma))
    # davor und danach kein Buchstabe und kein Bindestrich: "Musterfirma-Verzeichnis" zaehlt nicht
    return re.compile(rf"(?<![\w-])({varianten})(?![\w-])", re.IGNORECASE)


def ende_erster_eintrag(antwort):
    """Wo hoert der erste Eintrag der Antwort auf?"""
    # zuerst nummerierte Liste suchen, dann Ueberschriften, dann Punkte
    for marker in (r"^\d+[.)] ", r"^#{1,6} ", r"^[-*] "):
        starts = [treffer.start() for treffer in re.finditer(marker, antwort, re.MULTILINE)]
        if len(starts) > 1:
            return starts[1]
    # keine Liste: der erste Absatz
    absatz = antwort.find("\n\n")
    return len(antwort) if absatz == -1 else absatz


def position(antwort, firma):
    treffer = namensmuster(firma).search(antwort)
    if treffer is None:
        return "gar nicht"
    if treffer.start() < ende_erster_eintrag(antwort):
        return "zuerst"
    return "spaeter"


def trefferquote(positionen):
    """Gibt (Treffer, Anzahl) zurueck."""
    treffer = sum(1 for p in positionen if p != "gar nicht")
    return treffer, len(positionen)


def frage_stellen(client, modell, frage):
    antwort = client.responses.create(model=modell, input=frage)
    return antwort.output_text


def pruefen(client, modell, firma, fragen, runs, melden=print):
    ergebnisse = []
    for nummer, frage in enumerate(fragen, 1):
        antworten = []
        for lauf in range(1, runs + 1):
            melden(f"Frage {nummer}/{len(fragen)}, Lauf {lauf}/{runs} ...")
            text = frage_stellen(client, modell, frage)
            antworten.append((position(text, firma), text))
        ergebnisse.append((frage, antworten))
    return ergebnisse


def quote_text(positionen):
    treffer, anzahl = trefferquote(positionen)
    return f"{treffer}/{anzahl} ({treffer / anzahl:.0%})"


def alle_positionen(ergebnisse):
    return [p for _, antworten in ergebnisse for p, _ in antworten]


def tabelle(ergebnisse):
    zeilen = [f"{'Nr':<4}{'Treffer':<13}{'zuerst':<8}{'spaeter':<9}{'gar nicht':<11}Frage"]
    for nummer, (frage, antworten) in enumerate(ergebnisse, 1):
        p = [pos for pos, _ in antworten]
        zeilen.append(
            f"{nummer:<4}{quote_text(p):<13}{p.count('zuerst'):<8}"
            f"{p.count('spaeter'):<9}{p.count('gar nicht'):<11}{frage}"
        )
    zeilen.append(f"Gesamt: {quote_text(alle_positionen(ergebnisse))}")
    return "\n".join(zeilen)


def bericht(firma, modell, datum, ergebnisse):
    muster = namensmuster(firma)
    zeilen = [
        f"# KI-Sichtbarkeit: {firma}",
        "",
        f"Datum: {datum}, Modell: {modell}, ohne Websuche",
        "",
        f"**Gesamt: {quote_text(alle_positionen(ergebnisse))}**",
        "",
        "| Frage | Trefferquote | zuerst | spaeter | gar nicht |",
        "|---|---|---|---|---|",
    ]
    for frage, antworten in ergebnisse:
        p = [pos for pos, _ in antworten]
        zelle = frage.replace("|", "/")
        zeilen.append(
            f"| {zelle} | {quote_text(p)} | {p.count('zuerst')} "
            f"| {p.count('spaeter')} | {p.count('gar nicht')} |"
        )
    zeilen += ["", "Nur ein Hinweis, keine echte Messung. Treffer sind in den Antworten fett."]
    for frage, antworten in ergebnisse:
        zeilen += ["", f"## {frage}"]
        for lauf, (pos, text) in enumerate(antworten, 1):
            # Treffer markieren, damit man sie selbst kontrollieren kann
            markiert = muster.sub(r"**\1**", text.replace("**", ""))
            zitat = "\n".join(f"> {zeile}" for zeile in markiert.splitlines())
            zeilen += ["", f"### Lauf {lauf}: {pos}", "", zitat]
    return "\n".join(zeilen) + "\n"
