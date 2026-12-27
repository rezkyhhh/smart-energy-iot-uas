"""Simulasi BIS/ERP: menerima tiket servis dan mengelola stok suku cadang AC (Inventory)."""
from flask import Flask, request, jsonify

app = Flask(__name__)
tickets = []
inventory = {'Filter AC': 6, 'Freon R32 (tabung)': 3}   # stok awal suku cadang
REORDER_MIN = 2

@app.route('/api/erp/service-ticket', methods=['POST'])
def create_ticket():
    data = request.json
    # cegah tiket ganda: satu zona hanya punya satu tiket terbuka
    for t in tickets:
        if t['zone_id'] == data['zone_id'] and t['status'] == 'OPEN':
            return jsonify({'status': 'DUPLICATE', 'ticket_id': t['ticket_id']}), 200
    data['ticket_id'] = f'TKT-{len(tickets) + 1:03d}'
    data['status'] = 'OPEN'
    for part in data.get('spare_parts', []):          # reservasi suku cadang
        if part in inventory and inventory[part] > 0:
            inventory[part] -= 1
    data['reorder'] = [p for p, s in inventory.items() if s <= REORDER_MIN]
    tickets.append(data)
    print(f"[ERP] Tiket baru {data['ticket_id']}: {data['zone_id']} | stok: {inventory}")
    if data['reorder']:
        print(f"[ERP] PERINGATAN stok menipis, perlu reorder: {data['reorder']}")
    return jsonify({'status': 'CREATED', 'ticket_id': data['ticket_id']}), 201

@app.route('/api/erp/tickets', methods=['GET'])
def list_tickets():
    return jsonify(tickets)

@app.route('/api/erp/tickets/<tid>/close', methods=['POST'])
def close_ticket(tid):
    for t in tickets:
        if t['ticket_id'] == tid:
            t['status'] = 'CLOSED'
            return jsonify(t)
    return jsonify({'error': 'tidak ditemukan'}), 404

@app.route('/api/erp/inventory', methods=['GET'])
def get_inventory():
    return jsonify(inventory)

if __name__ == '__main__':
    app.run(port=5001, debug=False)
