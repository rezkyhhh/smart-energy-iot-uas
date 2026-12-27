"""Dashboard Streamlit: KPI energi, status zona, tren konsumsi, tiket ERP, dan stok suku cadang."""
import pandas as pd
import requests
import streamlit as st
from config import CLOUD_BASE_URL, ERP_BASE_URL

st.set_page_config(page_title='Smart Energy Dashboard', layout='wide')
st.title('Smart Energy Dashboard - Kopi Senja Co-Working')
st.caption('Data simulasi (dummy). Diperbarui otomatis tiap 3 detik.')

def rupiah(x): return 'Rp ' + f'{x:,.0f}'.replace(',', '.')

@st.fragment(run_every=3)
def tampil():
    try:
        s = requests.get(f'{CLOUD_BASE_URL}/api/summary', timeout=2).json()
        tickets = requests.get(f'{ERP_BASE_URL}/api/erp/tickets', timeout=2).json()
        stok = requests.get(f'{ERP_BASE_URL}/api/erp/inventory', timeout=2).json()
    except Exception:
        st.error('Server belum aktif. Jalankan erp_mock.py, cloud_api.py, dan edge_processor.py dulu.')
        return
    c = st.columns(5)
    c[0].metric('Konsumsi tanpa IoT', f"{s['kwh_baseline']:.1f} kWh")
    c[1].metric('Konsumsi dengan IoT', f"{s['kwh_iot']:.1f} kWh")
    c[2].metric('Penghematan', f"{s['kwh_hemat']:.1f} kWh", f"{s['persen_hemat']}%")
    c[3].metric('Hemat biaya', rupiah(s['rp_hemat']))
    c[4].metric('Alarm AC', s['jumlah_alarm'])

    st.subheader('Status zona terkini')
    zc = st.columns(4)
    for col, z in zip(zc, s['zones']):
        warna = {'NORMAL': 'OK', 'HEMAT': 'HEMAT', 'ANOMALY_ALARM': 'ALARM'}.get(z['status'], z['status'])
        col.metric(z['zone_id'], f"{z['occupancy']} orang", warna, delta_color='off')
        col.caption(f"AC: {z['ac_state']} | Lampu: {z['lampu_state']} | {z['sim_time']}")

    if s['series']:
        st.subheader('Tren konsumsi per jam simulasi (kWh)')
        df = pd.DataFrame(s['series']).set_index('sim_time')
        st.line_chart(df.rename(columns={'baseline': 'Tanpa IoT', 'dengan_iot': 'Dengan IoT'}))

    a, b = st.columns([2, 1])
    with a:
        st.subheader(f'Tiket servis ERP ({len(tickets)})')
        if tickets:
            st.dataframe(pd.DataFrame(tickets)[['ticket_id', 'zone_id', 'issue', 'priority', 'status']][::-1], width='stretch')
        else:
            st.info('Belum ada tiket. Tiket muncul saat daya AC tidak wajar.')
    with b:
        st.subheader('Stok suku cadang')
        st.table(pd.DataFrame(stok.items(), columns=['Suku cadang', 'Stok']))
        menipis = [k for k, v in stok.items() if v <= 2]
        if menipis:
            st.warning('Perlu reorder: ' + ', '.join(menipis))

tampil()
