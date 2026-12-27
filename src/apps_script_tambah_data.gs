function tambahDataSimulasi() {
  const sh = SpreadsheetApp.getActive().getSheetByName('data');
  const tz = 'Asia/Jakarta';
  const now = new Date();
  const jam = Number(Utilities.formatDate(now, tz, 'H'));
  const buka = jam >= 8 && jam < 22;
  const tarif = 1444.7;
  const occ = buka ? Math.floor(Math.random() * 10) : 0;
  const zonaKosong = buka ? Math.max(0, 4 - Math.min(4, Math.ceil(occ / 2))) : 4;
  const ac = buka ? 2.0 + 0.1 * occ : 0;
  const lampu = buka ? 0.45 : 0;
  const dasar = 0.85 + Math.random() * 0.06;
  const base = ac + lampu + dasar;
  const iot = buka ? base - zonaKosong * 0.42 : base;
  const hemat = base - iot;
  const volt = 218 + Math.random() * 6;
  const arus = base * 1000 / (volt * 0.85);
  const r3 = x => Math.round(x * 1000) / 1000;
  sh.appendRow([
    now, Utilities.formatDate(now, tz, 'yyyy-MM-dd'), jam,
    Utilities.formatDate(now, tz, 'EEEE'), buka ? 'BUKA' : 'TUTUP',
    occ, zonaKosong, Math.round(volt * 10) / 10, Math.round(arus * 100) / 100,
    r3(base), r3(base), r3(ac), r3(lampu), r3(dasar), r3(iot), r3(hemat),
    Math.round(base * tarif), Math.round(iot * tarif),
    hemat > 0.5 ? 'BOROS' : 'NORMAL'
  ]);
}
