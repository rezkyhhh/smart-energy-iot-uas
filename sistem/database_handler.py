"""Penyimpanan data telemetri ke SQLite (pengganti InfluxDB agar tidak perlu install server)."""
import sqlite3
from config import TARIF_PER_KWH

DB_FILE = 'energy.db'

def _conn():
    c = sqlite3.connect(DB_FILE)
    c.row_factory = sqlite3.Row
    return c

def init_db(reset=True):
    with _conn() as c:
        if reset:
            c.execute('DROP TABLE IF EXISTS readings')
        c.execute('''CREATE TABLE IF NOT EXISTS readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT, sim_time TEXT, jam INTEGER, zone_id TEXT,
            occupancy INTEGER, ac_state TEXT, lampu_state TEXT, kwh_baseline REAL, kwh_iot REAL,
            ac_kw_measured REAL, status TEXT)''')

def save_reading(d):
    with _conn() as c:
        c.execute('''INSERT INTO readings (sim_time, jam, zone_id, occupancy, ac_state, lampu_state,
                     kwh_baseline, kwh_iot, ac_kw_measured, status) VALUES (?,?,?,?,?,?,?,?,?,?)''',
                  (d['sim_time'], d['jam'], d['zone_id'], d['occupancy'], d['ac_state'], d['lampu_state'],
                   d['kwh_baseline'], d['kwh_iot'], d['ac_kw_measured'], d['status']))
    print(f"[DATABASE] {d['zone_id']} {d['sim_time']} tersimpan (status {d['status']}).")

def summary():
    with _conn() as c:
        t = c.execute('SELECT COALESCE(SUM(kwh_baseline),0) b, COALESCE(SUM(kwh_iot),0) i, COUNT(*) n, '
                      "COALESCE(SUM(status='ANOMALY_ALARM'),0) alarm FROM readings").fetchone()
        zones = [dict(r) for r in c.execute('''SELECT r.* FROM readings r JOIN
            (SELECT zone_id, MAX(id) mid FROM readings GROUP BY zone_id) m ON r.id = m.mid ORDER BY r.zone_id''')]
        series = [dict(r) for r in c.execute('''SELECT sim_time, SUM(kwh_baseline) baseline, SUM(kwh_iot) dengan_iot
            FROM readings GROUP BY sim_time ORDER BY MIN(id) DESC LIMIT 72''')][::-1]
    b, i = t['b'], t['i']
    return {'kwh_baseline': round(b, 2), 'kwh_iot': round(i, 2), 'kwh_hemat': round(b - i, 2),
            'persen_hemat': round((b - i) / b * 100, 1) if b else 0,
            'rp_hemat': round((b - i) * TARIF_PER_KWH), 'jumlah_data': t['n'], 'jumlah_alarm': t['alarm'],
            'zones': zones, 'series': series}
