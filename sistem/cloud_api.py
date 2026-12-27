"""REST API Cloud: menerima telemetri dari Edge, menyimpan ke database, dan memicu tiket servis ERP saat alarm."""
from flask import Flask, request, jsonify
import requests
from config import ERP_TICKET_URL
from database_handler import init_db, save_reading, summary

app = Flask(__name__)
init_db(reset=True)   # database dikosongkan tiap program dijalankan (untuk demo bersih)

@app.route('/api/telemetry', methods=['POST'])
def receive_telemetry():
    data = request.json
    save_reading(data)

    # Pemicuan otomatis tiket servis di BIS/ERP saat daya AC tidak wajar
    if data.get('status') == 'ANOMALY_ALARM':
        ticket = {'zone_id': data['zone_id'],
                  'issue': f"Daya AC tidak wajar terdeteksi ({data['ac_kw_measured']} kW)",
                  'priority': 'HIGH',
                  'action': 'Servis AC: cek filter dan freon sebelum shift berikutnya',
                  'spare_parts': ['Filter AC', 'Freon R32 (tabung)']}
        try:
            r = requests.post(ERP_TICKET_URL, json=ticket, timeout=3)
            print(f"[API] Tiket ERP: {r.json().get('status')} untuk {data['zone_id']}")
        except Exception:
            print('[API ERROR] Gagal menghubungi server ERP.')
    return jsonify({'message': 'Data diterima', 'status': 'SUCCESS'}), 200

@app.route('/api/summary', methods=['GET'])
def get_summary():
    return jsonify(summary())

if __name__ == '__main__':
    app.run(port=5000, debug=False)
