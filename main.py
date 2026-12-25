import argparse
import os
import sys
from datetime import date
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI, OpenAIError

import check

ORDNER = Path(__file__).parent
STANDARD_MODELL = "gpt-6-luna"


def fragen_lesen(datei):
    zeilen = datei.read_text(encoding="utf-8-sig").splitlines()
    return [z.strip() for z in zeilen if z.strip() and not z.startswith("#")]


def positive_zahl(wert):
    zahl = int(wert)
    if zahl < 1:
        raise argparse.ArgumentTypeError("muss mindestens 1 sein")
    return zahl


def main():
    parser = argparse.ArgumentParser(description="Wird eine Firma in KI-Antworten genannt?")
    parser.add_argument("firma", help='z. B. "Musterfirma GmbH"')
    parser.add_argument("--runs", type=positive_zahl, default=3, help="wie oft jede Frage (Standard 3)")
    args = parser.parse_args()

    load_dotenv(ORDNER / ".env")
    schluessel = os.getenv("OPENAI_API_KEY", "").strip()
    if not schluessel:
        sys.exit("OPENAI_API_KEY fehlt. Bitte .env wie in .env.example anlegen.")
    modell = os.getenv("OPENAI_MODEL") or STANDARD_MODELL

    fragen = fragen_lesen(ORDNER / "fragen.txt")
    if not fragen:
        sys.exit("fragen.txt ist leer.")
    print(f"{len(fragen)} Fragen x {args.runs} = {len(fragen) * args.runs} API-Aufrufe, Modell {modell}")

    try:
        client = OpenAI(api_key=schluessel)
        ergebnisse = check.pruefen(client, modell, args.firma, fragen, args.runs)
    except OpenAIError as fehler:
        sys.exit(f"Fehler von der API: {fehler}")

    print()
    print(check.tabelle(ergebnisse))
    text = check.bericht(args.firma, modell, date.today().strftime("%d.%m.%Y"), ergebnisse)
    (ORDNER / "bericht.md").write_text(text, encoding="utf-8")
    print("\nBericht gespeichert: bericht.md")


if __name__ == "__main__":
    main()
