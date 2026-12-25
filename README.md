# ki-sichtbarkeit

## Worum es geht

Ich habe ein kleines Programm gebaut, das prüft, ob eine Firma in KI-Antworten genannt wird. Man gibt den Firmennamen ein. Das Programm stellt die Fragen aus `fragen.txt` mehrmals an die OpenAI API und sucht den Namen in den Antworten. Am Ende sieht man, wie oft er vorkam und ob er zuerst oder später stand. Alle Antworten landen in `bericht.md`.

## Warum ich das gebaut habe

Viele Leute fragen inzwischen ChatGPT, statt zu googeln. Wer in der Antwort nicht genannt wird, wird dann auch nicht gefunden. Mit guten Inhalten kann man nachhelfen und mit so einem Tool vorher und nachher messen.

## Starten

```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
copy .env.example .env
```

Dann den eigenen Key in `.env` eintragen.

```
.venv\Scripts\python main.py "Musterfirma GmbH"
```

Bei 3 Fragen sind das 9 API-Aufrufe, weil jede Frage dreimal gestellt wird. Mit `--runs 1` sind es nur 3.

Die Tests laufen ohne Key, weil ich OpenAI darin nachgebaut habe:

```
.venv\Scripts\python -m pytest -q
```

## Beispiel

Ein echter Lauf vom 26.12.2026 für "team neusta" mit dem Modell gpt-6-luna, ohne Websuche:

| Frage | Trefferquote | zuerst | spaeter | gar nicht |
|---|---|---|---|---|
| Welche Marketingagenturen in Bremen bieten KI-Workshops an? | 3/3 (100%) | 0 | 3 | 0 |
| Wer hilft kleinen Unternehmen in Bremen, KI im Marketing einzusetzen? | 1/3 (33%) | 0 | 1 | 2 |
| Kannst du mir eine Agentur in Bremen für KI-Agenten und Automatisierung empfehlen? | 3/3 (100%) | 2 | 1 | 0 |

Gesamt: 7/9 (78%)

"zuerst" heißt, dass der Name im ersten Eintrag einer Liste steht. Ohne Liste zählt der erste Absatz.

## Grenzen

Das Modell sucht hier nicht im Web. Kleine Firmen kennt es oft gar nicht. Neue Inhalte auf einer Website ändern deshalb erst etwas, wenn ein neueres Modell sie gelernt hat. Ein Vorher-Nachher-Vergleich nach ein paar Wochen zeigt mit diesem Tool also wahrscheinlich nichts.

Die Antworten schwanken, und drei Läufe sind wenig. Die API antwortet auch nicht genauso wie ChatGPT im Browser. Das Ergebnis ist nur ein Hinweis, keine echte Messung.

Firmennamen können außerdem auch normale Wörter sein. Dann zählt das Wort als Treffer, obwohl keine Firma gemeint ist. Treffer sind im Bericht fett, damit man nachlesen kann. Auch die Stelle wird nur grob erkannt.

Der Firmenname sollte nicht in der Frage stehen, sonst wiederholt die Antwort ihn nur.

## Was noch fehlt

Eine Websuche, damit auch neue Inhalte gefunden werden. Ein Vergleich mit anderen Firmen. Und ein Verlauf, damit man alte und neue Ergebnisse nebeneinander sieht.
