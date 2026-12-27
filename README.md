# Smart Energy dan Power Management System (Café dan Co-Working Space)

Proyek UAS Internet of Things for Business (ED625338), Opsi 3.
Mahasiswa: Rezkiyah Rahmadani (NIM 4423600013) - S1 Bisnis Digital, Universitas Pancasakti Tegal.

Sistem IoT untuk menghemat listrik café/co-working space: sensor daya dan kehadiran per zona,
aturan auto-shutdown di edge (ESP32), dan dashboard KPI di Looker Studio.
Proyek ini memakai pendekatan **non-hardware**: data sensor adalah **data dummy** hasil simulasi.

## Hasil simulasi (November 2026, 30 hari)
- Konsumsi tanpa IoT: 1.737,7 kWh, dengan IoT: 1.402,5 kWh, hemat 19,3%
- Hemat sekitar Rp484.262 per bulan (tarif PLN B-2/TR Rp1.444,70/kWh)
- CAPEX Rp3.179.000, payback sekitar 8 bulan

## Isi repository
| Folder / berkas | Keterangan |
|---|---|
| `src/generate_dataset.py` | Skrip Python pembangkit data dummy (seed tetap, hasil selalu sama) |
| `src/apps_script_tambah_data.gs` | Skrip Google Apps Script opsional untuk menambah baris data berkala |
| `data/dataset_smart_energy_cafe.csv` | Dataset 720 baris x 19 kolom |
| `sistem/` | Sistem simulasi Python lengkap (Edge, Cloud API, ERP, Dashboard Streamlit); lihat `sistem/README.md` |
| `docs/` | Laporan lengkap (PDF), laporan singkat cara kerja sistem, dan screenshot dashboard |

## Cara menjalankan
```bash
pip install -r requirements.txt
py src/generate_dataset.py        # Windows (di Mac/Linux: python3)
```
Hasil: `data/dataset_smart_energy_cafe.csv`. Unggah ke Google Sheets
(File > Settings > Locale: United States), lalu hubungkan ke Looker Studio.

## Tautan
- Dashboard Looker Studio: https://datastudio.google.com/reporting/dcc38613-7523-45bb-a634-c6c6cc521b36
