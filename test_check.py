from types import SimpleNamespace

from check import bericht, namensvarianten, position, pruefen, tabelle, trefferquote


def test_varianten_mit_rechtsform():
    assert namensvarianten("Musterfirma GmbH") == ["Musterfirma GmbH", "Musterfirma"]
    assert namensvarianten("Musterfirma") == ["Musterfirma"]


def test_gross_und_klein_und_beide_varianten():
    assert position("Die MUSTERFIRMA GMBH aus Bremen.", "Musterfirma") == "zuerst"
    assert position("Frag bei musterfirma nach.", "Musterfirma GmbH") == "zuerst"


def test_wortteile_zaehlen_nicht():
    assert position("Ein Musterfirmen-Verzeichnis.", "Musterfirma") == "gar nicht"
    assert position("Ein Musterfirma-Verzeichnis.", "Musterfirma") == "gar nicht"
    assert position("Die Musterfirmaliste.", "Musterfirma") == "gar nicht"


def test_position_in_nummerierter_liste():
    antwort = "Hier sind Agenturen:\n\n1. Alpha\n   - Workshops\n2. Musterfirma\n"
    assert position(antwort, "Musterfirma") == "spaeter"
    assert position(antwort, "Alpha") == "zuerst"


def test_position_in_punkteliste():
    antwort = "- **Musterfirma GmbH**\n- Alpha"
    assert position(antwort, "Musterfirma") == "zuerst"
    assert position(antwort, "Alpha") == "spaeter"


def test_position_ohne_liste():
    antwort = "Ich kenne Alpha.\n\nAusserdem gibt es Musterfirma."
    assert position(antwort, "Musterfirma") == "spaeter"


def test_trefferquote():
    assert trefferquote(["zuerst", "gar nicht", "spaeter"]) == (2, 3)


class FakeClient:
    """Tut so, als waere er OpenAI. Gibt die Antworten der Reihe nach zurueck."""

    def __init__(self, antworten):
        self.antworten = list(antworten)
        self.aufrufe = []
        self.responses = self

    def create(self, model, input):
        self.aufrufe.append((model, input))
        return SimpleNamespace(output_text=self.antworten.pop(0))


def beispiel():
    client = FakeClient(["Musterfirma ist gut.", "Kenne ich nicht.", "1. Alpha\n2. **Musterfirma** GmbH"])
    return client, pruefen(client, "test-modell", "Musterfirma GmbH", ["Wer?"], 3, melden=lambda _: None)


def test_pruefen_fragt_so_oft_wie_runs():
    client, ergebnisse = beispiel()
    assert client.aufrufe == [("test-modell", "Wer?")] * 3
    assert [p for p, _ in ergebnisse[0][1]] == ["zuerst", "gar nicht", "spaeter"]


def test_tabelle_und_bericht():
    _, ergebnisse = beispiel()
    assert "Gesamt: 2/3 (67%)" in tabelle(ergebnisse)
    text = bericht("Musterfirma GmbH", "test-modell", "26.12.2026", ergebnisse)
    assert "| Wer? | 2/3 (67%) | 1 | 1 | 1 |" in text
    assert "> 2. **Musterfirma GmbH**" in text
    assert "Kenne ich nicht." in text
