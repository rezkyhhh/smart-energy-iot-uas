# Konfigurasi bersama untuk seluruh program (Smart Energy - Kopi Senja Co-Working)
CLOUD_API_URL = 'http://localhost:5000/api/telemetry'
ERP_TICKET_URL = 'http://localhost:5001/api/erp/service-ticket'
ERP_BASE_URL = 'http://localhost:5001'
CLOUD_BASE_URL = 'http://localhost:5000'

TARIF_PER_KWH = 1444.70      # Rp/kWh, PLN B-2/TR
ZONES = ['ZONA-A', 'ZONA-B', 'ZONA-C', 'ZONA-D']
BOBOT_ZONA = [0.40, 0.30, 0.20, 0.10]
LAMPU_KW = [0.16, 0.14, 0.09, 0.06]   # daya lampu LED tiap zona (kW)
AC_KW = 0.8                  # daya 1 unit AC 1 PK saat menyala (kW)
AC_ALARM_KW = 1.0            # ambang alarm: daya AC di atas ini dianggap tidak wajar
BEBAN_DASAR_KW = 0.85        # kulkas, mesin kopi, router, PC kasir (menyala 24 jam, tidak bisa dihemat)
JAM_BUKA, JAM_TUTUP = 8, 22

DETIK_PER_JAM_SIMULASI = 2   # 1 jam simulasi = 2 detik nyata (turunkan angka untuk lebih cepat)
