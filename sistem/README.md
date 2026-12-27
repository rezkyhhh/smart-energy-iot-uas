# Praktikum Smart Energy - Simulasi Sistem IoT (Python)

Sistem ini meniru alur panduan praktikum IoT (Edge -> Cloud API -> ERP -> Dashboard),
tetapi untuk topik UAS: **Smart Energy di café / co-working space** (4 zona, AC + lampu).
Tanpa alat fisik: data sensor dibangkitkan oleh skrip Python.

## Isi folder
| File | Fungsi |
|---|---|
| `config.py` | Pengaturan bersama (tarif, zona, ambang alarm, kecepatan simulasi) |
| `edge_processor.py` | Edge gateway virtual: sensor 4 zona + aturan auto-shutdown + kirim ke Cloud |
| `cloud_api.py` | REST API (port 5000): terima data, simpan ke database, picu tiket ERP |
| `database_handler.py` | Penyimpanan data ke SQLite (`energy.db`) |
| `erp_mock.py` | Simulasi ERP (port 5001): tiket servis AC + stok suku cadang |
| `dashboard.py` | Dashboard Streamlit (port 8501) |
| `jalankan_semua.bat` | Menjalankan keempat program sekaligus (Windows) |

## Cara kerja singkat
1. **Edge** membuat data tiap zona (jumlah orang, daya AC, lampu). 1 jam simulasi = 2 detik.
2. Jika zona kosong, Edge memutuskan AC ke mode ECO dan lampu mati (status HEMAT).
3. Jika daya AC melebihi 1,0 kW, status ANOMALY_ALARM (AC bermasalah, misal filter kotor).
4. **Cloud API** menyimpan semua data. Saat ada alarm, API otomatis membuat **tiket servis** di ERP.
5. **ERP** membuat tiket, mengurangi stok suku cadang (filter AC, freon), dan memberi peringatan reorder.
6. **Dashboard** menampilkan konsumsi, penghematan, status zona, tiket, dan stok.

## Langkah di VS Code (Windows)
1. Buka folder ini: **File > Open Folder**.
2. Buka terminal: `Ctrl + ~`, lalu pasang library (sekali saja):
   ```
   py -m pip install flask requests streamlit pandas
   ```
3. **Cara mudah:** klik dua kali `jalankan_semua.bat`. Empat jendela terbuka, dan dashboard muncul di browser
   (`http://localhost:8501`).
4. **Cara manual:** buka 4 terminal (ikon +), jalankan berurutan, satu per terminal:
   ```
   py erp_mock.py
   py cloud_api.py
   py edge_processor.py
   py -m streamlit run dashboard.py
   ```
   Urutan penting: ERP, Cloud API, Edge, lalu Dashboard.

## Tanda berhasil
- Terminal Edge: `[EDGE HEMAT] ZONA-C kosong -> AC ECO, lampu OFF`
- Terminal Edge saat alarm: `[EDGE ALARM] ZONA-B: daya AC tidak wajar 1.2 kW`
- Terminal Cloud API: `[API] Tiket ERP: CREATED untuk ZONA-B`
- Terminal ERP: `[ERP] Tiket baru TKT-001 ...`
- Dashboard: angka kWh, status zona, tabel tiket, dan stok suku cadang bergerak sendiri.
- Cek mentah di browser: `http://localhost:5000/api/summary` dan `http://localhost:5001/api/erp/tickets`

## Mengatur
- Lebih cepat/lambat: ubah `DETIK_PER_JAM_SIMULASI` di `config.py`.
- Hentikan program: klik terminalnya, tekan `Ctrl + C`.
- Data dikosongkan tiap `cloud_api.py` dijalankan ulang (supaya demo selalu bersih).

## Jika error
- `can't open file`: terminal tidak berada di folder ini.
- `Address already in use`: program lama masih jalan, tutup terminalnya.
- `Server belum aktif` di dashboard: jalankan ERP, Cloud API, dan Edge dulu.
- Gunakan `py` bukan `python` jika `python` tidak dikenali.

Catatan: seluruh data adalah simulasi (dummy), bukan pengukuran nyata.
