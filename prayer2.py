#!/usr/bin/env python3

import json
import os
from pathlib import Path
from datetime import datetime, timedelta

import requests

# ===========================
# Konfigurasi
# ===========================

CITY = "Yogyakarta"
COUNTRY = "Indonesia"
METHOD = 11

CACHE_DIR = Path.home() / ".cache"
CACHE_FILE = CACHE_DIR / "prayer_times.json"

API = (
    "https://api.aladhan.com/v1/timingsByCity"
    f"?city={CITY}&country={COUNTRY}&method={METHOD}"
)

PRAYERS = [
    ("Subuh", "Fajr"),
    ("Dzuhur", "Dhuhr"),
    ("Ashar", "Asr"),
    ("Maghrib", "Maghrib"),
    ("Isya", "Isha"),
]


# ===========================
# Cache
# ===========================

def load_cache():
    if not CACHE_FILE.exists():
        return None

    with open(CACHE_FILE, "r") as f:
        return json.load(f)


def save_cache(data):
    CACHE_DIR.mkdir(parents=True, exist_ok=True)

    with open(CACHE_FILE, "w") as f:
        json.dump(data, f)


# ===========================
# API
# ===========================

def download_schedule():

    r = requests.get(API, timeout=10)
    r.raise_for_status()

    timings = r.json()["data"]["timings"]

    cache = {
        "date": datetime.now().strftime("%Y-%m-%d"),
        "timings": timings,
    }

    save_cache(cache)

    return cache


# ===========================
# Jadwal
# ===========================

def get_schedule():

    today = datetime.now().strftime("%Y-%m-%d")

    cache = load_cache()

    if cache and cache["date"] == today:
        return cache

    try:
        return download_schedule()

    except Exception:
        if cache:
            # gunakan cache lama jika internet mati
            return cache

        raise RuntimeError("Tidak ada cache dan tidak dapat menghubungi API.")


# ===========================
# Countdown
# ===========================

def countdown():

    schedule = get_schedule()["timings"]

    now = datetime.now()

    for display_name, api_name in PRAYERS:

        prayer_time = schedule[api_name][:5]

        target = datetime.combine(
            now.date(),
            datetime.strptime(prayer_time, "%H:%M").time(),
        )

        if target > now:

            diff = target - now

            total = int(diff.total_seconds())

            h = total // 3600
            m = (total % 3600) // 60
            s = total % 60

            return (
                f"{display_name} "
                f"{h:02}:{m:02}:{s:02} | "
                f"{prayer_time}"
            )

    # Setelah Isya → Subuh besok

    fajr = schedule["Fajr"][:5]

    target = datetime.combine(
        now.date() + timedelta(days=1),
        datetime.strptime(fajr, "%H:%M").time(),
    )

    diff = target - now

    total = int(diff.total_seconds())

    h = total // 3600
    m = (total % 3600) // 60
    s = total % 60

    return (
        f"Subuh "
        f"{h:02}:{m:02}:{s:02} | "
        f"{fajr}"
    )


if __name__ == "__main__":
    print(countdown())
