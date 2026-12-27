"""
Generator data dummy Smart Energy Management - Kopi Senja Co-Working (studi kasus hipotetis)
Periode: 1-30 November 2026, resolusi per jam, 4 zona ruangan (masing-masing 1 unit AC 1 PK + lampu).
Menghasilkan: dataset_smart_energy_cafe.csv
"""
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
TARIF = 1444.70            # Rp/kWh, PLN B-2/TR (6.600 VA - 200 kVA)
AC_KW = 0.8                # daya masukan 1 unit AC 1 PK saat kompresor menyala (kW)
LAMPU_KW = np.array([0.16, 0.14, 0.09, 0.06])   # total 0,45 kW (LED)
BOBOT_ZONA = np.array([0.40, 0.30, 0.20, 0.10])
BASELOAD_KW = 0.85         # kulkas, mesin kopi, router, PC kasir (menyala 24 jam)
JAM_BUKA, JAM_TUTUP = 8, 22  # buka 08.00, tutup 22.00
LAMBDA_WEEKDAY = {8:1,9:2,10:4,11:6,12:7,13:4,14:2,15:4,16:6,17:7,18:8,19:9,20:7,21:4}

rows = []
for day in pd.date_range("2026-11-01", "2026-11-30"):
    weekend = day.dayofweek >= 5
    sisa_jam = rng.choice([0,1,2,3], p=[0.55,0.15,0.20,0.10])   # AC/lampu lupa dimatikan staf setelah tutup
    for hour in range(24):
        ts = day + pd.Timedelta(hours=hour)
        buka = JAM_BUKA <= hour < JAM_TUTUP
        lam = LAMBDA_WEEKDAY.get(hour, 0) * (1.5 if weekend else 1.0)
        occ_zona = rng.poisson(lam * BOBOT_ZONA) if buka else np.zeros(4, int)
        occ = int(occ_zona.sum())
        zona_kosong = int((occ_zona == 0).sum()) if buka else 4

        # ---------- BASELINE (manual) ----------
        ac_on = np.zeros(4); lampu_on = np.zeros(4); duty = 0
        if buka:
            ac_on[:] = 1; lampu_on[:] = 1
            duty = np.minimum(0.55 + 0.04 * occ_zona, 0.95)           # beban AC naik jika ramai
        elif hour == JAM_BUKA - 1:                                       # pre-cooling 07.00
            ac_on[:] = 1; lampu_on[:] = 0.5; duty = np.full(4, 0.9)
        elif JAM_TUTUP <= hour < JAM_TUTUP + sisa_jam:                   # lupa dimatikan
            ac_on[:] = 1; lampu_on[:] = 1; duty = np.full(4, 0.5)
        ac_kw_b = float(np.sum(AC_KW * ac_on * duty)) if np.ndim(duty) else 0.0
        lampu_kw_b = float(np.sum(LAMPU_KW * lampu_on))
        base = BASELOAD_KW * rng.normal(1.0, 0.04)
        p_base = ac_kw_b + lampu_kw_b + base

        # ---------- DENGAN IoT (auto-shutdown per zona) ----------
        ac_iot = ac_on.copy(); lampu_iot = lampu_on.copy(); duty_i = duty
        if buka:
            kosong = (occ_zona == 0)
            ac_iot = np.where(kosong, 0.15, 1.0)      # zona kosong: AC mode eco (15% daya)
            lampu_iot = np.where(kosong, 0.10, 1.0)   # zona kosong: lampu diredupkan/mati
        elif hour == JAM_BUKA - 1:
            ac_iot = np.full(4, 0.5); lampu_iot = np.zeros(4)   # pre-cooling dipersingkat 30 menit
        else:
            ac_iot = np.zeros(4); lampu_iot = np.zeros(4)       # auto-shutdown setelah tutup
        ac_kw_i = float(np.sum(AC_KW * ac_iot * duty_i)) if np.ndim(duty_i) else 0.0
        lampu_kw_i = float(np.sum(LAMPU_KW * lampu_iot))
        p_iot = ac_kw_i + lampu_kw_i + base

        volt = rng.normal(220, 3)
        arus = p_base * 1000 / (volt * 0.85)
        boros = int((buka and zona_kosong > 0) or (not buka and (ac_kw_b + lampu_kw_b) > 0 and hour >= JAM_TUTUP))
        rows.append({
            "timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
            "tanggal": ts.strftime("%Y-%m-%d"),
            "jam": hour,
            "hari": ts.day_name(),
            "status_operasional": "BUKA" if buka else "TUTUP",
            "jumlah_pengunjung": occ,
            "zona_kosong": zona_kosong,
            "tegangan_v": round(volt, 1),
            "arus_a": round(arus, 2),
            "daya_kw_baseline": round(p_base, 3),
            "kwh_baseline": round(p_base, 3),
            "kwh_ac_baseline": round(ac_kw_b, 3),
            "kwh_lampu_baseline": round(lampu_kw_b, 3),
            "kwh_beban_dasar": round(base, 3),
            "kwh_dengan_iot": round(p_iot, 3),
            "penghematan_kwh": round(p_base - p_iot, 3),
            "biaya_baseline_rp": round(p_base * TARIF),
            "biaya_dengan_iot_rp": round(p_iot * TARIF),
            "status_alert": "BOROS" if (p_base - p_iot) > 0.5 else "NORMAL",
        })

df = pd.DataFrame(rows)
import os
os.makedirs("data", exist_ok=True)
df.to_csv("data/dataset_smart_energy_cafe.csv", index=False)
if __name__ == "__main__":
    print(df.shape)
