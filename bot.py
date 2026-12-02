import os
import random
import requests
import html
import time
import re
from pathlib import Path

TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CANALE = "@luatstars"

SEGNI = {
    "Ariete": ("♈", "𝑨𝒓𝒊𝒆𝒕𝒆"),
    "Toro": ("♉", "𝑻𝒐𝒓𝒐"),
    "Gemelli": ("♊", "𝑮𝒆𝒎𝒆𝒍𝒍𝒊"),
    "Cancro": ("♋", "𝑪𝒂𝒏𝒄𝒓𝒐"),
    "Leone": ("♌", "𝑳𝒆𝒐𝒏𝒆"),
    "Vergine": ("♍", "𝑽𝒆𝒓𝒈𝒊𝒏𝒆"),
    "Bilancia": ("♎", "𝑩𝒊𝒍𝒂𝒏𝒄𝒊𝒂"),
    "Scorpione": ("♏", "𝑺𝒄𝒐𝒓𝒑𝒊𝒐𝒏𝒆"),
    "Sagittario": ("♐", "𝑺𝒂𝒈𝒊𝒕𝒕𝒂𝒓𝒊𝒐"),
    "Capricorno": ("♑", "𝑪𝒂𝒑𝒓𝒊𝒄𝒐𝒓𝒏𝒐"),
    "Acquario": ("♒", "𝑨𝒒𝒖𝒂𝒓𝒊𝒐"),
    "Pesci": ("♓", "𝑷𝒆𝒔𝒄𝒊"),
}

FILE_FRASI = Path(__file__).resolve().parent / "frasi.txt"
SEGNAPOSTO = re.compile(r"#segno2\b|#segno\b")


def titolo(testo):
    trovati = []

    for nome, (emoji, scritta) in SEGNI.items():
        m = re.search(rf"\b{nome}\b", testo, re.IGNORECASE)
        if m:
            trovati.append((m.start(), emoji, scritta))

    trovati.sort()

    emojis = "".join(t[1] for t in trovati)
    scritte = " &amp; ".join(t[2] for t in trovati)

    return f"{emojis} ۶ৎ ݁˖ {scritte}"


def carica_frasi():
    with FILE_FRASI.open(encoding="utf-8-sig") as f:
        frasi = [riga.strip() for riga in f if riga.strip()]

    # Elimina eventuali duplicati identici.
    frasi = list(dict.fromkeys(frasi))

    if len(frasi) < len(SEGNI):
        raise ValueError(
            "Servono almeno 12 frasi diverse in frasi.txt."
        )

    # Controlla tutto il file prima di pubblicare.
    for numero, frase in enumerate(frasi, start=1):
        if "|" in frase:
            raise ValueError(
                f"Frase {numero}: trovato il vecchio formato con '|'."
            )

        if not re.search(r"#segno\b", frase):
            raise ValueError(
                f"Frase {numero}: manca il destinatario #segno."
            )

        resto = SEGNAPOSTO.sub("", frase)
        if "#segno" in resto:
            raise ValueError(
                f"Frase {numero}: segnaposto non riconosciuto."
            )

    return frasi


def prepara_testo(modello, segno):
    secondo_segno = random.choice(list(SEGNI))

    sostituzioni = {
        "#segno": segno,
        "#segno2": secondo_segno,
    }

    return SEGNAPOSTO.sub(
        lambda m: sostituzioni[m.group(0)],
        modello,
    )


def invia_messaggio(messaggio, segno):
    try:
        risposta = requests.post(
            f"https://api.telegram.org/bot{TOKEN}/sendMessage",
            data={
                "chat_id": CANALE,
                "text": messaggio,
                "parse_mode": "HTML",
            },
            timeout=30,
        )
    except requests.RequestException:
        raise RuntimeError(
            f"Errore di connessione durante l'invio per {segno}. "
            "Controlla il canale prima di riavviare il bot: "
            "il messaggio potrebbe essere già arrivato."
        ) from None

    try:
        risultato = risposta.json()
    except ValueError:
        raise RuntimeError(
            f"Risposta Telegram non valida per {segno}: "
            f"HTTP {risposta.status_code}."
        ) from None

    if not risposta.ok or not risultato.get("ok"):
        descrizione = str(
            risultato.get("description", "Errore sconosciuto")
        ).replace(TOKEN, "[TOKEN NASCOSTO]")

        raise RuntimeError(
            f"Invio non riuscito per {segno}: {descrizione}"
        )

    print(f"Messaggio pubblicato per {segno}", flush=True)


def segni_del_giorno():
    fortunato, sfortunato = random.sample(list(SEGNI), 2)

    emoji_f, scritta_f = SEGNI[fortunato]
    emoji_s, scritta_s = SEGNI[sfortunato]

    messaggio = (
        f"Segno fortunato del giorno: {emoji_f} {scritta_f}\n"
        f"Segno sfortunato del giorno: {emoji_s} {scritta_s}"
    )

    invia_messaggio(messaggio, "segni del giorno")
    print("Completato: pubblicati i segni del giorno.", flush=True)


def oroscopo():
    frasi = carica_frasi()

    # Dodici modelli diversi, assegnati casualmente ai dodici segni.
    scelte = random.sample(frasi, len(SEGNI))

    # Prepara tutti i messaggi prima di iniziare gli invii.
    messaggi = []

    for segno, modello in zip(SEGNI, scelte):
        testo = prepara_testo(modello, segno)

        messaggio = (
            f"<blockquote>{html.escape(testo)}</blockquote>\n"
            "────₊✧────\n"
            f"{titolo(testo)}"
        )

        messaggi.append((segno, messaggio))

    for segno, messaggio in messaggi:
        invia_messaggio(messaggio, segno)
        time.sleep(1)

    print("Completato: pubblicati tutti i 12 messaggi.", flush=True)


def main():
    # MODO viene impostato dal workflow: "fortuna" alle 7, "oroscopo" negli altri orari.
    modo = os.environ.get("MODO", "oroscopo").strip().lower()

    if modo == "fortuna":
        segni_del_giorno()
    elif modo == "oroscopo":
        oroscopo()
    else:
        raise ValueError(f"MODO sconosciuto: {modo}")


if __name__ == "__main__":
    main()
