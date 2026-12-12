"""Génère data/slots.json : créneaux libres de 30 min (instants UTC) à partir des événements Google Agenda.
Usage : python3 slots.py events.json out.json  (events.json = liste de {"start":iso,"end":iso})"""
import json, sys
from datetime import datetime, timedelta, date, time, timezone
from zoneinfo import ZoneInfo
PAR = ZoneInfo("Europe/Paris")
def windows(d):
    if d.weekday() >= 5: return []
    if d.isoformat() in {"2026-12-24","2026-12-25","2026-12-31","2027-01-01","2027-01-15"}: return []
    if d <= date(2027,1,16):  # à Pékin : 16-19 h et 21-23 h heure de Pékin
        return [(time(9,0),time(12,0)),(time(14,0),time(16,0))]
    return [(time(9,30),time(12,0)),(time(14,0),time(18,0))]
def main(src, out, now=None):
    ev = json.load(open(src))
    busy = [(datetime.fromisoformat(e["start"]) - timedelta(minutes=15), datetime.fromisoformat(e["end"]) + timedelta(minutes=15)) for e in ev]
    now = now or datetime.now(timezone.utc)
    first = (now + timedelta(hours=40)).astimezone(PAR).date()
    slots = []
    for k in range(0, 22):
        d = first + timedelta(days=k)
        for a, b in windows(d):
            t = datetime.combine(d, a, PAR)
            while t + timedelta(minutes=30) <= datetime.combine(d, b, PAR):
                e = t + timedelta(minutes=30)
                if t > now + timedelta(hours=40) and not any(s < e and t < f for s, f in busy):
                    slots.append(t.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
                t = e
    json.dump({"updated": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "durationMin": 30, "homeTz": "Europe/Paris",
               "location": {"fr": "Actuellement à Pékin (Chine), de retour en France mi-janvier 2027", "en": "Currently in Beijing (China), back in France mid-January 2027"},
               "available": {"fr": "Disponible à partir de février 2027", "en": "Available from February 2027"},
               "slots": slots, "tz": ("Asia/Shanghai" if now.astimezone(PAR).date() <= date(2027,1,15) else "Europe/Paris")}, open(out, "w"), ensure_ascii=False, indent=1)
    print(len(slots), "créneaux")
if __name__ == "__main__": main(sys.argv[1], sys.argv[2])
