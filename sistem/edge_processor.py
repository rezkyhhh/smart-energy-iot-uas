"""Edge Gateway (simulasi ESP32): membangkitkan data sensor virtual per zona, menjalankan aturan
auto-shutdown secara lokal, lalu mengirim data terfilter ke Cloud API."""
import time, random, math
import requests
from config import *

LAMBDA = {8: 1, 9: 2, 10: 4, 11: 6, 12: 7, 13: 4, 14: 2, 15: 4, 16: 6, 17: 7, 18: 8, 19: 9, 20: 7, 21: 4}
buffer = []   # cache lokal bila Cloud API tidak terjangkau

def poisson(lam):
    L, k, p = math.exp(-lam), 0, 1.0
    while p > L:
        k += 1; p *= random.random()
    return k - 1

def kirim(payload):
    """Kirim ke cloud; jika gagal simpan ke buffer, jika berhasil kirim ulang isi buffer."""
    buffer.append(payload)
    try:
        while buffer:
            requests.post(CLOUD_API_URL, json=buffer[0], timeout=3)
            buffer.pop(0)
    except Exception:
        print(f'[EDGE WARNING] API Cloud tidak terjangkau. {len(buffer)} data disimpan di cache lokal.')

def proses_zona(idx, zona, hari, jam, sisa_jam):
    buka = JAM_BUKA <= jam < JAM_TUTUP
    lam = LAMBDA.get(jam, 0) * (1.5 if hari % 7 in (5, 6) else 1.0)
    occ = poisson(lam * BOBOT_ZONA[idx]) if buka else 0

    # ---- kondisi tanpa IoT (manual): AC dan lampu menyala sepanjang jam buka + lupa dimatikan ----
    if buka:
        ac_b = AC_KW * min(0.55 + 0.04 * occ, 0.95); lampu_b = LAMPU_KW[idx]
    elif jam == JAM_BUKA - 1:
        ac_b = AC_KW * 0.9; lampu_b = LAMPU_KW[idx] * 0.5
    elif JAM_TUTUP <= jam < JAM_TUTUP + sisa_jam:
        ac_b = AC_KW * 0.5; lampu_b = LAMPU_KW[idx]
    else:
        ac_b = lampu_b = 0.0

    # ---- aturan Edge (auto-shutdown) ----
    if buka and occ == 0:
        ac_state, lampu_state, f_ac, f_l = 'ECO', 'OFF', 0.15, 0.10
    elif buka:
        ac_state, lampu_state, f_ac, f_l = 'NORMAL', 'ON', 1.0, 1.0
    elif jam == JAM_BUKA - 1:
        ac_state, lampu_state, f_ac, f_l = 'PRE-COOLING', 'OFF', 0.5, 0.0
    else:
        ac_state, lampu_state, f_ac, f_l = 'OFF', 'OFF', 0.0, 0.0
    ac_i = ac_b * f_ac; lampu_i = lampu_b * f_l

    # ---- simulasi gangguan AC: sesekali daya melonjak tidak wajar (misal filter kotor / freon kurang) ----
    ac_measured = ac_i
    if buka and occ > 0 and random.random() < 0.03:
        ac_measured = round(AC_KW * random.uniform(1.4, 1.7), 2)

    status = 'NORMAL'
    if ac_measured > AC_ALARM_KW:
        status = 'ANOMALY_ALARM'
        print(f'[EDGE ALARM] {zona}: daya AC tidak wajar {ac_measured} kW (ambang {AC_ALARM_KW} kW)!')
    elif ac_state in ('ECO', 'OFF') and buka:
        status = 'HEMAT'
        print(f'[EDGE HEMAT] {zona} kosong -> AC {ac_state}, lampu {lampu_state}')
    else:
        print(f'[EDGE OK] {zona} {occ} orang -> AC {ac_state}, lampu {lampu_state}')

    dasar = BEBAN_DASAR_KW / len(ZONES)          # beban dasar dibagi rata ke 4 zona
    base_kwh = ac_b + lampu_b + dasar
    iot_kwh = ac_measured + lampu_i + dasar
    return {'zone_id': zona, 'jam': jam, 'occupancy': occ, 'ac_state': ac_state, 'lampu_state': lampu_state,
            'kwh_baseline': round(base_kwh, 3), 'kwh_iot': round(iot_kwh, 3),
            'ac_kw_measured': round(ac_measured, 3), 'status': status}

print('[SIMULATOR] Edge Gateway Smart Energy aktif. Memantau 4 zona (virtual sensor)...')
print(f'[SIMULATOR] 1 jam simulasi = {DETIK_PER_JAM_SIMULASI} detik. Tekan Ctrl+C untuk berhenti.\n')
hari, jam = 1, 6
sisa_jam = random.choice([0, 0, 1, 2, 3])
while True:
    print(f'--- Hari {hari}, pukul {jam:02d}.00 ---')
    for idx, zona in enumerate(ZONES):
        data = proses_zona(idx, zona, hari, jam, sisa_jam)
        data['sim_time'] = f'Hari {hari:02d} {jam:02d}:00'
        kirim(data)
    time.sleep(DETIK_PER_JAM_SIMULASI)
    jam += 1
    if jam == 24:
        jam = 0; hari += 1; sisa_jam = random.choice([0, 0, 1, 2, 3])
