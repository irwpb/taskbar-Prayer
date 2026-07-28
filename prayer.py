#!/usr/bin/env python3

import requests
from datetime import datetime, timedelta

CITY = "Yogyakarta"
COUNTRY = "Indonesia"
METHOD = 11

url = (
    f"https://api.aladhan.com/v1/timingsByCity"
    f"?city={CITY}&country={COUNTRY}&method={METHOD}"
)

response = requests.get(url, timeout=10)
response.raise_for_status()

timings = response.json()["data"]["timings"]

prayers = [
    ("Subuh", timings["Fajr"]),
    ("Dzuhur", timings["Dhuhr"]),
    ("Ashar", timings["Asr"]),
    ("Maghrib", timings["Maghrib"]),
    ("Isya", timings["Isha"]),
]

now = datetime.now()

for name, t in prayers:
    prayer = datetime.combine(
        now.date(),
        datetime.strptime(t[:5], "%H:%M").time()
    )

    if prayer > now:
        diff = prayer - now

        hours = diff.seconds // 3600
        minutes = (diff.seconds % 3600) // 60
        seconds = diff.seconds % 60

        #print(f"🕌 {name} {hours:02}:{minutes:02}:{seconds:02}")
        print(f"🕌 {name:<8} {hours:02}:{minutes:02}:{seconds:02} │ {t[:5]}")
        break
else:
    # setelah Isya → hitung menuju Subuh besok
    fajr = datetime.strptime(timings["Fajr"][:5], "%H:%M").time()
    prayer = datetime.combine(now.date() + timedelta(days=1), fajr)

    diff = prayer - now

    hours = diff.seconds // 3600 + diff.days * 24
    minutes = (diff.seconds % 3600) // 60
    seconds = diff.seconds % 60

    print(f"🕌 Subuh {hours:02}:{minutes:02}:{seconds:02} | {timings['Fajr'][:5]}")
