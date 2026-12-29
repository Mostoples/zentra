// Suasana tempat: rumah adat tiap budaya, digambar pada empat waktu, dipilih menurut jam di perangkat.
export const WAKTU = ['pagi', 'siang', 'sore', 'malam'], KUNCI = 'zentra.suasana';
export const LOK = {
  jawa: ['Rumah Joglo', 'Jawa Tengah', 'Joglo house', 'Central Java'], bali: ['Pura Ulun Danu Beratan', 'Danau Beratan, Bali', 'Ulun Danu Beratan temple', 'Lake Beratan, Bali'],
  sunda: ['Rumah Julang Ngapak', 'Priangan, Jawa Barat', 'Julang Ngapak house', 'Priangan, West Java'], batak: ['Rumah Bolon', 'Danau Toba, Samosir', 'Bolon house', 'Lake Toba, Samosir'],
  aceh: ['Rumoh Aceh', 'Aceh Besar', 'Rumoh Aceh', 'Aceh Besar'], papua: ['Rumah Kariwari', 'Danau Sentani, Papua', 'Kariwari house', 'Lake Sentani, Papua'],
  betawi: ['Rumah Kebaya', 'Jakarta', 'Kebaya house', 'Jakarta'], dayak: ['Rumah Betang', 'Danau Sentarum, Kalimantan Barat', 'Betang longhouse', 'Lake Sentarum, West Kalimantan'],
  minahasa: ['Walewangko', 'Minahasa, Sulawesi Utara', 'Walewangko house', 'Minahasa, North Sulawesi'], bugis: ['Saoraja', 'Sulawesi Selatan', 'Saoraja house', 'South Sulawesi'],
  toraja: ['Tongkonan', 'Tana Toraja', 'Tongkonan house', 'Tana Toraja'], melayu: ['Selaso Jatuh Kembar', 'Riau', 'Selaso Jatuh Kembar house', 'Riau'], dani: ['Honai', 'Lembah Baliem, Papua', 'Honai huts', 'Baliem Valley, Papua']
};
export const CIRI = {
  jawa: ['Penari serimpi, batik Kawung, dan candi di kaki gunung', 'Serimpi dancers, Kawung batik and a temple below the volcano'],
  bali: ['Gebogan, penjor, dan kain poleng di tepi danau', 'Gebogan offerings, penjor and poleng cloth by the lake'],
  sunda: ['Kebun teh, suling, dan angklung', 'Tea gardens, suling flutes and angklung'],
  batak: ['Tari tortor berselempang ulos dan perahu solu', 'Tortor dance in ulos cloth and a solu boat'],
  aceh: ['Penari ratoh dan masjid berkubah hitam', 'Ratoh dancers and a black-domed mosque'],
  papua: ['Tifa, mahkota bulu, dan perahu di danau', 'Tifa drums, feather crowns and a lake canoe'],
  betawi: ['Ondel-ondel, kembang kelapa, dan Monas', 'Ondel-ondel, kembang kelapa and Monas'],
  dayak: ['Tameng talawang, bulu enggang, dan burungnya', 'Talawang shield, hornbill feathers and the birds'],
  minahasa: ['Penari kabasaran, waruga, dan ladang bunga', 'Kabasaran dancers, waruga stones and flower fields'],
  bugis: ['Baju bodo dan kapal pinisi di pesisir', 'Baju bodo dress and a pinisi ship on the coast'],
  toraja: ['Kandaure, kerbau, dan menhir di bukit karst', 'Kandaure beads, buffalo and menhirs below the karst'],
  melayu: ['Tanjak, tepak sirih, dan istana kuning', 'Tanjak headcloth, betel set and a yellow palace'],
  dani: ['Noken, honai berasap, dan puncak bersalju', 'Noken bags, smoking honai and snowy peaks']
};
const QJ = new URLSearchParams(location.search).get('jam');
export const pilihan = () => { let p; try { p = localStorage[KUNCI]; } catch { } return WAKTU.includes(p) ? p : 'auto'; };
export function waktu(h = new Date().getHours()) { if (WAKTU.includes(QJ)) return QJ; const p = pilihan(); return p !== 'auto' ? p : h < 5 || h >= 18 ? 'malam' : h < 11 ? 'pagi' : h < 15 ? 'siang' : 'sore'; }
export const gambar = (et, w = waktu()) => `/assets/suasana/${et}-${w}.webp`;
// memasang gambar ke variabel CSS, dan ke wadah .lok (bila ada) dengan peralihan halus setelah gambar siap
let akhir = '', giliran = 0;
export function suasana(et, wadah) {
  const w = waktu(), u = gambar(et, w), r = document.documentElement; r.dataset.waktu = w; if (u === akhir) return; akhir = u; const g = ++giliran, im = new Image();
  im.onload = () => { if (g !== giliran) return; r.style.setProperty('--lok', `url(${u})`); if (!wadah) return; const i = document.createElement('i'); i.style.backgroundImage = `url(${u})`; wadah.append(i); setTimeout(() => { while (wadah.children.length > 1 && wadah.lastChild !== wadah.firstChild) wadah.firstChild.remove(); }, 1600); };
  im.onerror = () => { if (g === giliran) akhir = ''; }; im.src = u;
}
