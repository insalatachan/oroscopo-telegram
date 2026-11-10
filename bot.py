import os
import random
import requests
import html
import time
import re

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


frasi = {}

with open("frasi.txt", encoding="utf-8") as f:
    for riga in f:
        if "|" in riga:
            segno, testo = riga.split("|", 1)
            frasi.setdefault(
                segno.strip().capitalize(), []
            ).append(testo.strip())

for segno in SEGNI:
    if segno not in frasi:
        continue

    testo = random.choice(frasi[segno])

    messaggio = (
        f"<blockquote>{html.escape(testo)}</blockquote>\n"
        f"────₊✧────\n"
        f"{titolo(testo)}"
    )

    r = requests.post(
        f"https://api.telegram.org/bot{TOKEN}/sendMessage",
        data={
            "chat_id": CANALE,
            "text": messaggio,
            "parse_mode": "HTML",
        },
    )

    print(r.text)
    time.sleep(1)
