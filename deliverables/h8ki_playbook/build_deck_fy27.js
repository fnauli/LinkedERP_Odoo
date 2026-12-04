// H8KI Logistik Lionindo — Rencana Instagram FY27 (Januari – Desember 2027), Bahasa Indonesia
const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa");
const { applyTheme } = require(process.env.PPTX_SKILL + "/scripts/apply_theme.js");

const THEME = { name: "H8KI Growth", headFontFace: "Arial", bodyFontFace: "Arial",
  colors: { dk1: "1B1F2A", lt1: "FFFFFF", dk2: "14213D", lt2: "F2F3F5", accent1: "25A85A", accent2: "E9C46A",
    accent3: "E63946", accent4: "6B7280", accent5: "C9A678", accent6: "264653", hlink: "25A85A", folHlink: "6B7280" } };
const HEX = { ink: "14213D", green: "25A85A", gold: "E9C46A", red: "E63946", white: "FFFFFF", muted: "6B7280" };

async function icon(Comp, color, size = 256) {
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(Comp, { color: "#" + color, size: String(size) }));
  return "image/png;base64," + (await sharp(Buffer.from(svg)).png().toBuffer()).toString("base64");
}

(async () => {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE";
  pres.title = "H8KI Logistik Lionindo — Instagram jadi sumber order";
  pres.author = "LinkedERP";
  pres.theme = { headFontFace: "Arial", bodyFontFace: "Arial" };
  const C = pres.SchemeColor;
  pres.defineSlideMaster({ title: "DARK", background: { color: C.text2 }, objects: [] });
  pres.defineSlideMaster({ title: "CONTENT", background: { color: C.background1 },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.4, w: 12.1, h: 0.8, fontSize: 34, bold: true,
        color: C.text2, valign: "middle", align: "left", margin: 0 }, text: "" } },
      { text: { text: "H8KI Logistik Lionindo  ·  Rencana Instagram FY27", options: { x: 0.6, y: 7.0, w: 8, h: 0.3, fontSize: 10, color: C.accent4, margin: 0 } } },
    ],
    slideNumber: { x: 12.2, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: C.accent4, align: "right" } });

  const I = {
    film: await icon(fa.FaFilm, HEX.white), bull: await icon(fa.FaBullhorn, HEX.white), user: await icon(fa.FaUserPlus, HEX.white),
    wa: await icon(fa.FaWhatsapp, HEX.white), cart: await icon(fa.FaBoxOpen, HEX.white), waG: await icon(fa.FaWhatsapp, HEX.green),
    end: await icon(fa.FaMobileAlt, HEX.white), cap: await icon(fa.FaAlignLeft, HEX.white), link: await icon(fa.FaLink, HEX.white),
    ad: await icon(fa.FaAd, HEX.white), check: await icon(fa.FaCheckCircle, HEX.green),
  };
  const T = (s, txt, o) => s.addText(txt, Object.assign({ margin: 0, isTextBox: true }, o));

  // 1. Cover
  let s = pres.addSlide({ masterName: "DARK" });
  T(s, "H8KI Logistik Lionindo", { x: 0.8, y: 1.3, w: 8, h: 0.4, fontSize: 18, bold: true, color: C.accent2 });
  T(s, "Tumbuhkan Instagram H8KI", { x: 0.8, y: 1.85, w: 11.5, h: 1.0, fontSize: 50, bold: true, color: C.background1 });
  T(s, "Rencana FY27 yang realistis: 1 Reels setiap minggu + iklan kecil yang terukur, dan setiap Reels mengarah ke WhatsApp.",
    { x: 0.8, y: 3.0, w: 9.5, h: 0.9, fontSize: 20, color: "D1D5DB" });
  [["Januari – Desember 2027", 0.8], ["Untuk diputuskan tim H8KI", 5.1]].forEach(([t, x]) =>
    T(s, t, { x, y: 4.2, w: 4.0, h: 0.5, shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.25, fill: { color: "1F2E4F" },
      fontSize: 15, bold: true, color: C.background1, align: "center", valign: "middle" }));
  s.addImage({ data: I.waG, x: 10.6, y: 4.6, w: 1.9, h: 1.9 });
  T(s, "Disiapkan oleh LinkedERP · Desember 2026", { x: 0.8, y: 6.5, w: 8, h: 0.4, fontSize: 12, color: "9CA3AF" });

  // 2. Goal and how it works
  s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Tujuan FY27: akun Instagram tumbuh dulu", { placeholder: "title" });
  const steps = [[I.film, "Reels", "1 Reels setiap minggu, cerita kerja nyata tim"], [I.bull, "Iklan kecil", "Reels yang sudah bagus dipromosikan ke orang baru"],
    [I.user, "Follow", "Penonton mampir ke profil dan follow"], [I.wa, "Chat WhatsApp", "Nomor WA ada di setiap Reels dan di bio"]];
  steps.forEach(([ic, h, d], j) => {
    const x = 0.6 + j * 3.07;
    s.addShape(pres.shapes.OVAL, { x: x + 0.92, y: 1.6, w: 1.0, h: 1.0, fill: { color: j === 3 ? C.accent1 : C.text2 } });
    s.addImage({ data: ic, x: x + 1.17, y: 1.85, w: 0.5, h: 0.5 });
    if (j < 3) s.addShape(pres.shapes.LINE, { x: x + 2.05, y: 2.1, w: 1.8, h: 0, line: { color: C.accent4, width: 1.5, endArrowType: "triangle" } });
    T(s, h, { x, y: 2.8, w: 2.85, h: 0.45, fontSize: 18, bold: true, color: C.text2, align: "center" });
    T(s, d, { x: x + 0.15, y: 3.3, w: 2.55, h: 0.9, fontSize: 13, color: C.text1, align: "center", valign: "top" });
  });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 4.6, w: 12.1, h: 2.0, rectRadius: 0.12, fill: { color: C.background2 } });
  T(s, "Perkiraan FY27", { x: 0.95, y: 4.8, w: 6, h: 0.4, fontSize: 16, bold: true, color: C.text2 });
  [["± 5.700", "follower di akhir 2027 (± 3.000 di Juni). 10.000 = target jangka panjang"], ["± 80.000", "tayangan per bulan dari iklan"], ["≥ 10 orang", "tim siaga di 30 menit pertama setiap posting"]].forEach(([b, l], j) => {
    const x = 0.95 + j * 3.95;
    T(s, b, { x, y: 5.25, w: 3.7, h: 0.7, fontSize: 30, bold: true, color: j === 0 ? C.accent1 : C.text2 });
    T(s, l, { x, y: 5.95, w: 3.6, h: 0.5, fontSize: 13, color: C.accent4, valign: "top" });
  });

  // 3. WhatsApp in every Reel
  s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Setiap Reels mengarah ke WhatsApp", { placeholder: "title" });
  const tp = [[I.end, "Akhir video", "Nomor WhatsApp tampil besar di layar penutup setiap Reels."],
    [I.cap, "Caption", "Nomor WhatsApp tertulis di caption + \"klik link di bio\"."],
    [I.link, "Link di bio", "Link wa.me dengan pesan otomatis: \"Halo H8KI, saya dari Instagram, mau cek ongkir.\""],
    [I.check, "Bisa dihitung", "Chat yang diawali pesan otomatis itu dicatat admin: dari situ kita tahu hasil Instagram."]];
  tp.forEach(([ic, h, d], j) => {
    const x = 0.6 + j * 3.07;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.5, w: 2.85, h: 3.2, rectRadius: 0.12, fill: { color: C.background2 } });
    s.addShape(pres.shapes.OVAL, { x: x + 0.3, y: 1.8, w: 0.85, h: 0.85, fill: { color: j === 3 ? C.text2 : C.accent1 } });
    s.addImage({ data: j === 3 ? I.cart : ic, x: x + 0.52, y: 2.02, w: 0.41, h: 0.41 });
    T(s, h, { x: x + 0.3, y: 2.85, w: 2.3, h: 0.4, fontSize: 18, bold: true, color: C.text2 });
    T(s, d, { x: x + 0.3, y: 3.3, w: 2.3, h: 1.3, fontSize: 13, color: C.text1, valign: "top" });
  });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 5.0, w: 12.1, h: 1.6, rectRadius: 0.12, fill: { color: C.text2 } });
  T(s, "Yang dibutuhkan dari H8KI", { x: 0.95, y: 5.2, w: 5, h: 0.4, fontSize: 15, bold: true, color: C.accent2 });
  T(s, "Satu nomor WhatsApp pusat untuk semua cabang, dan satu admin yang membalas chat dalam 15 menit pada jam kerja. Jumlah chat dicatat setiap minggu (belum dijadikan target).",
    { x: 0.95, y: 5.65, w: 11.4, h: 0.85, fontSize: 14, color: C.background1, valign: "top" });

  // 4. Ad budget (max Rp 3 juta incl. PPN)
  s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Iklan maksimal Rp 3 juta per bulan", { placeholder: "title" });
  const parts = [["Rp 1.950.000", "Tambah follower", "Satu Reels terbaik dipromosikan sekitar Rp 65 ribu per hari, tujuan \"kunjungan profil\". Target: orang di sekitar semua cabang, usia 20–45."],
    ["Rp 750.000", "Uji Reels baru", "Setiap Reels baru yang lolos cek 24 jam diuji Rp 50 ribu per hari selama 3 hari. Yang paling murah biaya per follower-nya jadi Reels promosi bulan berikutnya."]];
  parts.forEach(([rp, h, d], j) => {
    const x = 0.6 + j * 4.13;
    const dark = j === 0;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.5, w: 3.85, h: 4.5, rectRadius: 0.12, fill: { color: dark ? C.text2 : C.background2 } });
    T(s, rp, { x: x + 0.35, y: 1.8, w: 3.3, h: 0.8, fontSize: 32, bold: true, color: dark ? C.accent2 : C.accent1 });
    T(s, "per bulan", { x: x + 0.35, y: 2.6, w: 3.2, h: 0.35, fontSize: 14, color: dark ? "D1D5DB" : C.accent4 });
    T(s, h, { x: x + 0.35, y: 3.15, w: 3.2, h: 0.45, fontSize: 22, bold: true, color: dark ? C.background1 : C.text2 });
    T(s, d, { x: x + 0.35, y: 3.7, w: 3.15, h: 2.2, fontSize: 13, color: dark ? "E5E7EB" : C.text1, valign: "top" });
  });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 8.86, y: 1.5, w: 3.85, h: 4.5, rectRadius: 0.12, fill: { color: C.background1 }, line: { color: "CFD3DA", width: 1 } });
  T(s, "Total iklan", { x: 9.2, y: 1.8, w: 3.2, h: 0.4, fontSize: 16, bold: true, color: C.text2 });
  [["Iklan", "Rp 2.700.000"], ["PPN 11% (Meta)", "Rp 297.000"], ["Total", "Rp 2.997.000"]].forEach(([a, b], k) => {
    T(s, a, { x: 9.2, y: 2.45 + k * 0.6, w: 1.7, h: 0.45, fontSize: 14, bold: k === 2, color: C.text1 });
    T(s, b, { x: 10.8, y: 2.45 + k * 0.6, w: 1.65, h: 0.45, fontSize: 14, bold: k === 2, color: k === 2 ? C.accent1 : C.text1, align: "right" });
  });
  T(s, "± 80.000 tayangan berbayar/bulan: ± 55.000–60.000 dari promosi bulanan + ± 5.000 per Reels uji. Minimal ± 55.000 jika tidak ada uji.",
    { x: 9.2, y: 4.35, w: 3.2, h: 1.5, fontSize: 12, italic: true, color: C.accent4, valign: "top" });
  T(s, "Aturan: hanya Reels yang lolos cek 24 jam yang diiklankan. Tidak pernah membeli follower (merusak akun).",
    { x: 0.6, y: 6.2, w: 12.1, h: 0.45, fontSize: 12, italic: true, color: C.accent4 });

  // 5. Monthly cycle
  s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Sebulan sekali rekam, 4 minggu posting", { placeholder: "title" });
  const wk = [["Awal bulan", "Panduan rekam", "LinkedERP mengirim panduan rekam untuk 4 Reels bulan depan: tema dan daftar adegan yang mudah."],
    ["Tanggal 1–20", "Tim merekam", "Cukup dengan HP. Ikuti daftar adegan, upload file asli ke Google Drive paling lambat tanggal 20."],
    ["Tanggal 21–28", "Kami siapkan", "4 Reels + cover + caption + panduan posting dikirim sebelum akhir bulan."],
    ["Bulan berikutnya", "Posting", "Setiap Rabu 19.30, satu Reels. Minimal 10 orang tim siaga di 30 menit pertama."],
    ["Kamis & Senin", "Cek & laporan", "Cek 24 jam, uji iklan jika lolos, dan laporan singkat setiap Senin."]];
  wk.forEach(([d, h, t], j) => {
    const x = 0.6 + j * 2.47;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.5, w: 2.3, h: 4.6, rectRadius: 0.12, fill: { color: j === 1 ? C.text2 : C.background2 } });
    const dark = j === 1;
    T(s, String(j + 1), { x: x + 0.25, y: 1.75, w: 0.6, h: 0.6, shape: pres.shapes.OVAL, fill: { color: C.accent1 }, fontSize: 18, bold: true,
      color: C.background1, align: "center", valign: "middle" });
    T(s, d, { x: x + 0.25, y: 2.55, w: 1.9, h: 0.35, fontSize: 13, bold: true, color: dark ? C.accent2 : C.accent1 });
    T(s, h, { x: x + 0.25, y: 2.95, w: 1.9, h: 0.45, fontSize: 17, bold: true, color: dark ? C.background1 : C.text2 });
    T(s, t, { x: x + 0.25, y: 3.5, w: 1.85, h: 2.4, fontSize: 13, color: dark ? "E5E7EB" : C.text1, valign: "top" });
  });
  T(s, "Tim H8KI cukup merekam sekali sebulan, posting setiap Rabu, siaga saat posting, dan membalas chat. Contoh: video Januari direkam di Desember.",
    { x: 0.6, y: 6.3, w: 12.1, h: 0.45, fontSize: 13, bold: true, color: C.text2 });

  // 5b. Standby team
  s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Tim siaga: 30 menit pertama setiap posting", { placeholder: "title" });
  T(s, "Instagram menilai Reels dari reaksi di menit-menit pertama. Reaksi asli dari tim membuat Reels dikirim ke lebih banyak orang, dan membuat iklan lebih murah.",
    { x: 0.6, y: 1.35, w: 12.1, h: 0.7, fontSize: 16, color: C.text1, valign: "top" });
  [["≥ 10 orang", "minimum setiap posting (target 20), dari semua cabang"], ["19.30 – 20.00", "siaga di jam posting, sudah follow akun H8KI"]].forEach(([b, l], j) => {
    const x = 0.6 + j * 3.2;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 2.25, w: 3.0, h: 1.9, rectRadius: 0.12, fill: { color: C.text2 } });
    T(s, b, { x: x + 0.3, y: 2.45, w: 2.5, h: 0.7, fontSize: 28, bold: true, color: C.accent2 });
    T(s, l, { x: x + 0.3, y: 3.2, w: 2.45, h: 0.85, fontSize: 13, color: C.background1, valign: "top" });
  });
  const acts = [["Tonton sampai habis", "jangan di-skip, ini sinyal terpenting"], ["Like + simpan", "tombol hati dan tombol simpan"],
    ["Komentar asli", "minimal 4 kata, jawab pertanyaan di caption (jangan sama semua)"], ["Share", "ke Story dan ke Status / grup WhatsApp"]];
  acts.forEach(([h, d], j) => {
    const y = 2.25 + j * 0.95;
    s.addImage({ data: I.check, x: 7.2, y: y + 0.08, w: 0.38, h: 0.38 });
    T(s, h, { x: 7.75, y, w: 5.0, h: 0.4, fontSize: 17, bold: true, color: C.text2 });
    T(s, d, { x: 7.75, y: y + 0.4, w: 5.0, h: 0.45, fontSize: 13, color: C.text1 });
  });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 5.95, w: 12.1, h: 0.8, rectRadius: 0.12, fill: { color: C.background2 } });
  T(s, "Cara kerjanya: pukul 19.15 koordinator mengirim pengingat ke grup tim; pukul 19.31 link Reels dikirim; pukul 20.00 koordinator mencatat berapa orang yang ikut.",
    { x: 0.95, y: 6.05, w: 11.5, h: 0.6, fontSize: 13, color: C.text1, valign: "middle" });

  // 6. Timeline FY27
  s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Rencana FY27: Januari – Desember 2027", { placeholder: "title" });
  const months = [["Jan", "Mulai & ukur", "Reels Januari tayang (direkam Desember). Uji Reels; ukur biaya per follower."],
    ["Feb", "Promosi terbaik", "Reels termurah dipromosikan sebulan penuh. Imlek, awal Ramadan."],
    ["Mar", "Musim Lebaran", "Reels \"batas aman kirim Lebaran\". Evaluasi bulan ke-3."],
    ["Apr", "Kolaborasi", "Collab dengan akun cabang dan pelanggan (dengan izin)."],
    ["Mei", "Seri andalan", "Format yang terbukti berhasil diulang. Idul Adha."],
    ["Jun", "Laporan semester", "Angka nyata vs perkiraan. Putuskan anggaran semester 2."]];
  months.forEach(([m, h, d], j) => {
    const x = 0.6 + j * 2.05;
    const dark = j === 2;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.45, w: 1.88, h: 3.55, rectRadius: 0.12, fill: { color: dark ? C.text2 : C.background2 } });
    T(s, m, { x: x + 0.2, y: 1.6, w: 1.5, h: 0.55, fontSize: 24, bold: true, color: dark ? C.accent2 : C.accent1 });
    T(s, h, { x: x + 0.2, y: 2.2, w: 1.55, h: 0.7, fontSize: 14, bold: true, color: dark ? C.background1 : C.text2, valign: "top" });
    T(s, d, { x: x + 0.2, y: 2.95, w: 1.55, h: 1.95, fontSize: 12, color: dark ? "E5E7EB" : C.text1, valign: "top" });
  });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 5.2, w: 12.1, h: 1.25, rectRadius: 0.12, fill: { color: C.text2 } });
  T(s, "Jul – Des", { x: 0.95, y: 5.3, w: 2.2, h: 1.05, fontSize: 24, bold: true, color: C.accent2, valign: "middle" });
  T(s, "Semester 2: format terbaik semester 1 diteruskan. Tahun ajaran baru, 17 Agustus, Hari Pelanggan, Batik, 11.11 dan 12.12 (biaya iklan naik), lalu laporan FY27 dan rencana FY28.",
    { x: 3.2, y: 5.3, w: 9.2, h: 1.05, fontSize: 13, color: C.background1, valign: "middle" });
  T(s, "Desember 2026 = persiapan: nomor WhatsApp pusat, link di bio, akun iklan, dan tim merekam video untuk Januari. Iklan mulai Januari.",
    { x: 0.6, y: 6.55, w: 12.1, h: 0.35, fontSize: 12, italic: true, color: C.accent4 });

  // 7. Projection FY27
  s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Proyeksi FY27 (sengaja hati-hati)", { placeholder: "title" });
  const hdrR = ["Akhir bulan", "Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agt", "Sep", "Okt", "Nov", "Des"];
  const folR = ["Total follower", "1.200", "1.550", "1.900", "2.300", "2.650", "3.000", "3.450", "3.900", "4.350", "4.800", "5.250", "5.700"];
  const viewR = ["Tayangan berbayar", "80rb", "80rb", "80rb", "80rb", "80rb", "80rb", "80rb", "80rb", "80rb", "80rb", "80rb", "80rb"];
  const cell = (v, i, c, extra) => ({ text: v, options: Object.assign({ bold: i === 0 || c === 0, color: i === 0 ? "FFFFFF" : "1B1F2A",
    fill: { color: i === 0 ? "14213D" : (i % 2 ? "FFFFFF" : "F2F3F5") }, align: c === 0 ? "left" : "center", valign: "middle", fontSize: 12, fontFace: "Arial" }, extra || {}) });
  const rows = [hdrR.map((v, c) => cell(v, 0, c)), folR.map((v, c) => cell(v, 1, c)), viewR.map((v, c) => cell(v, 2, c)),
    [cell("Chat WhatsApp", 3, 0), cell("dicatat setiap minggu, belum dijadikan target", 3, 1, { colspan: 12, italic: true, color: "6B7280" })]];
  s.addTable(rows, { x: 0.6, y: 1.4, w: 12.1, colW: [2.38].concat(Array(12).fill(0.81)), rowH: 0.5, border: { type: "solid", pt: 0.5, color: "CFD3DA" } });
  [["Dari mana angkanya", "± 400–450 / bulan", "± 300 dari promosi follower (± Rp 6.000/follower), ± 60 dari uji iklan, ± 50–100 organik (naik di semester 2). Januari setengahnya karena masih uji."],
   ["Rentang", "Jun: 2.500–4.500\nDes: 4.500–8.500", "Bawah: Rp 8.000/follower. Atas: Rp 4.000/follower. Angka pasti diketahui setelah Januari."],
   ["Jika di atas Rp 8.000", "Kami ubah cara", "Ganti Reels yang dipromosikan, ganti target penonton, atau perbaiki hook. Dilaporkan terbuka setiap minggu."]].forEach(([h, b, d], j) => {
    const x = 0.6 + j * 4.13;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 3.6, w: 3.85, h: 2.6, rectRadius: 0.12, fill: { color: C.background2 } });
    T(s, h, { x: x + 0.3, y: 3.8, w: 3.3, h: 0.35, fontSize: 13, bold: true, color: C.accent4 });
    T(s, b, { x: x + 0.3, y: 4.1, w: 3.3, h: 0.7, fontSize: j === 1 ? 16 : 24, bold: true, color: C.text2, valign: "middle" });
    T(s, d, { x: x + 0.3, y: 4.8, w: 3.3, h: 1.3, fontSize: 12, color: C.text1, valign: "top" });
  });
  T(s, "Tayangan = jumlah dari Reels yang dipromosikan (bukan per Reels): ± 55–60 ribu dari promosi bulanan + ± 5 ribu per Reels uji. Bisa lebih rendah saat Ramadan–Lebaran dan 11.11/12.12 karena biaya iklan naik.",
    { x: 0.6, y: 6.4, w: 12.1, h: 0.4, fontSize: 12, italic: true, color: C.accent4 });

  // 7b. When is 10.000 realistic
  s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Target 10.000 follower: kapan realistis?", { placeholder: "title" });
  T(s, "Perlu ± 9.000 follower baru. Dengan biaya rata-rata ± Rp 6.500 per follower dari iklan (promosi + uji) dan ± 100 follower organik per bulan:",
    { x: 0.6, y: 1.3, w: 12.1, h: 0.6, fontSize: 15, color: C.text1, valign: "top" });
  const opt = [["Pilihan", "Biaya per bulan (termasuk PPN)", "Follower Juni", "Follower Desember 2027", "Capai 10.000", "Total FY27"],
    ["A · Rencana saat ini", "± Rp 3 juta", "± 3.000", "± 5.700", "± 18 bulan (pertengahan 2028)", "Rp 36 juta"],
    ["B · Dinaikkan", "± Rp 5 juta", "± 5.000", "± 10.000", "± 12 bulan (akhir 2027)", "Rp 60 juta"],
    ["C · Agresif", "± Rp 10 juta", "± 8.000–9.000", "10.000+", "± 7–9 bulan (Agt–Sep 2027)", "Rp 120 juta"]];
  const orows = opt.map((r, i) => r.map((v, c) => ({ text: v, options: {
    bold: i === 0 || c === 0, color: i === 0 ? "FFFFFF" : "1B1F2A",
    fill: { color: i === 0 ? "14213D" : (i === 1 ? "E8F5EC" : (i % 2 ? "FFFFFF" : "F2F3F5")) },
    align: c === 0 ? "left" : "center", valign: "middle", fontSize: 14, fontFace: "Arial" } })));
  s.addTable(orows, { x: 0.6, y: 2.05, w: 12.1, colW: [2.6, 2.1, 1.6, 1.9, 2.4, 1.5], rowH: 0.62, border: { type: "solid", pt: 0.5, color: "CFD3DA" } });
  [["Kenapa tidak lebih cepat", "Area di sekitar cabang terbatas. Semakin besar anggaran, biaya per follower biasanya naik karena orang yang sama terus melihat iklan."],
   ["Kenapa tidak beli follower", "Follower palsu merusak akun: Reels makin jarang ditampilkan dan tidak ada yang mengirim paket."],
   ["Angka pasti", "Diketahui setelah Januari (biaya per follower yang sebenarnya). Tabel ini diperbarui saat itu dan di laporan Juni."]].forEach(([h, d], j) => {
    const x = 0.6 + j * 4.13;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 4.85, w: 3.85, h: 1.85, rectRadius: 0.12, fill: { color: C.background2 } });
    T(s, h, { x: x + 0.3, y: 5.0, w: 3.3, h: 0.4, fontSize: 15, bold: true, color: C.text2 });
    T(s, d, { x: x + 0.3, y: 5.42, w: 3.3, h: 1.2, fontSize: 12, color: C.text1, valign: "top" });
  });

  // 7c. Estimates and what drives results
  s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Perkiraan, bukan janji: apa yang menentukan hasil", { placeholder: "title" });
  const colw = (x, dark, head, items) => {
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.45, w: 5.9, h: 4.5, rectRadius: 0.12, fill: { color: dark ? C.text2 : C.background2 } });
    T(s, head, { x: x + 0.4, y: 1.7, w: 5.1, h: 0.5, fontSize: 20, bold: true, color: dark ? C.accent2 : C.text2 });
    items.forEach((it, k) => {
      s.addImage({ data: I.check, x: x + 0.4, y: 2.42 + k * 0.85, w: 0.3, h: 0.3 });
      T(s, it, { x: x + 0.85, y: 2.38 + k * 0.85, w: 4.75, h: 0.7, fontSize: 15, color: dark ? C.background1 : C.text1, valign: "top" });
    });
  };
  colw(0.6, true, "Yang kami perkirakan", ["Follower: ± 3.000 di Juni, ± 5.700 di Desember 2027", "Tayangan berbayar: ± 80.000 per bulan", "10.000 follower: pertengahan 2028 dengan anggaran saat ini", "Chat WhatsApp: dicatat, belum dijadikan target"]);
  colw(6.8, false, "Yang menentukan hasil", ["Kualitas video dan pengiriman tepat waktu dari tim", "Tim siaga ikut setiap posting", "Biaya iklan Meta yang naik-turun (musim ramai lebih mahal)", "Respon pasar terhadap setiap Reels"]);
  T(s, "Semua proyeksi adalah perkiraan berdasarkan rata-rata pasar Indonesia, bukan jaminan hasil. Angka diperbarui dengan data H8KI sendiri setelah Januari.",
    { x: 0.6, y: 6.2, w: 12.1, h: 0.5, fontSize: 13, bold: true, color: C.text2 });

  // 8. Investment: Meta ads only
  s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Investasi: hanya biaya iklan Meta", { placeholder: "title" });
  const inv = [["Per bulan", "Jumlah"],
    ["Promosi follower (Reels terbaik bulan itu)", "Rp 1.950.000"],
    ["Uji Reels baru", "Rp 750.000"],
    ["PPN 11% (ditambahkan Meta)", "Rp 297.000"],
    ["Total per bulan, dibayar langsung H8KI ke Meta", "Rp 2.997.000"]];
  const irows = inv.map((r, i) => r.map((v, c) => ({ text: v, options: {
    bold: i === 0 || i === inv.length - 1, color: i === 0 ? "FFFFFF" : "1B1F2A",
    fill: { color: i === 0 ? "14213D" : (i === inv.length - 1 ? "E9C46A" : (i % 2 ? "FFFFFF" : "F2F3F5")) },
    align: c === 0 ? "left" : "right", valign: "middle", fontSize: 15, fontFace: "Arial" } })));
  s.addTable(irows, { x: 0.6, y: 1.45, w: 8.2, colW: [5.6, 2.6], rowH: 0.6, border: { type: "solid", pt: 0.5, color: "CFD3DA" } });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 9.1, y: 1.45, w: 3.6, h: 3.0, rectRadius: 0.12, fill: { color: C.text2 } });
  T(s, "TOTAL FY27 (12 BULAN)", { x: 9.4, y: 1.7, w: 3.0, h: 0.35, fontSize: 12, bold: true, color: C.accent2, charSpacing: 2 });
  T(s, "Rp 36,0 juta", { x: 9.4, y: 2.1, w: 3.1, h: 0.8, fontSize: 34, bold: true, color: C.background1 });
  T(s, "semuanya untuk iklan Meta, dibayar langsung oleh H8KI", { x: 9.4, y: 2.95, w: 3.0, h: 0.9, fontSize: 13, color: "D1D5DB", valign: "top" });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 4.85, w: 12.1, h: 1.85, rectRadius: 0.12, fill: { color: C.background2 } });
  T(s, "Titik evaluasi", { x: 0.95, y: 5.0, w: 11, h: 0.4, fontSize: 15, bold: true, color: C.text2 });
  T(s, "Akhir Januari: biaya per follower yang sebenarnya dan proyeksi baru. Akhir Maret: lanjut, ubah, atau berhenti. Akhir Juni: laporan semester dan anggaran semester 2. Iklan bisa dikurangi atau dihentikan kapan saja, dan uang uji tidak terpakai jika Reels tidak lolos cek 24 jam.",
    { x: 0.95, y: 5.45, w: 11.4, h: 1.1, fontSize: 13, color: C.text1, valign: "top" });

  // 9. Decisions
  s = pres.addSlide({ masterName: "DARK" });
  T(s, "Yang perlu diputuskan tim H8KI", { x: 0.8, y: 0.8, w: 11.5, h: 0.9, fontSize: 38, bold: true, color: C.background1 });
  const dec = [["Setujui anggaran iklan", "Maksimal Rp 3 juta/bulan (termasuk PPN), dibayar langsung ke Meta"],
    ["Nomor WhatsApp pusat", "Untuk semua cabang + satu admin yang membalas dalam 15 menit"],
    ["Tim siaga", "Minimal 10 orang (target 20) siaga 30 menit pertama setiap Rabu 19.30"],
    ["Akses iklan", "Akun Instagram profesional + metode pembayaran iklan atas nama H8KI"],
    ["Perekam video", "Satu orang di tiap cabang yang merekam video sesuai daftar mingguan"]];
  dec.forEach(([h, d], j) => {
    const y = 2.0 + j * 0.9;
    s.addShape(pres.shapes.OVAL, { x: 0.8, y: y + 0.05, w: 0.55, h: 0.55, fill: { color: C.accent1 } });
    T(s, String(j + 1), { x: 0.8, y: y + 0.05, w: 0.55, h: 0.55, fontSize: 18, bold: true, color: C.background1, align: "center", valign: "middle" });
    T(s, h, { x: 1.6, y, w: 4.2, h: 0.65, fontSize: 19, bold: true, color: C.background1, valign: "middle" });
    T(s, d, { x: 5.9, y, w: 6.8, h: 0.65, fontSize: 15, color: "D1D5DB", valign: "middle" });
  });
  T(s, "LinkedERP  ·  Terima kasih", { x: 0.8, y: 6.6, w: 6, h: 0.4, fontSize: 13, bold: true, color: C.accent2 });

  const out = "H8KI_Rencana_Instagram_FY27.pptx";
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  console.log("written", out);
})();
