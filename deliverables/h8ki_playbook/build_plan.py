"""Build the H8KI Logistik Lionindo 52-week Reels plan: content_plan.csv (read by future sessions) and
H8KI_Content_Plan_52_Weeks.xlsx (shared with the team).  python3 build_plan.py"""
import csv, datetime as dt
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.comments import Comment

PILLARS = {
    "A": ("Kerja Nyata", "Behind the scenes: real work, volume, process", "FDE7D3"),
    "B": ("Tips & Edukasi", "Useful how-to that people save and share", "D9EAF7"),
    "C": ("Series", "Recurring formats: Kiriman Paling Ribet, Pesan dari Lapangan, Kenalan sama Tim", "E8DDF4"),
    "D": ("Musiman & Komunitas", "Holidays, seasons, thank-yous to customers and team", "DDF1E2"),
}
D = dt.date
# (date, time, pillar, season/occasion, format, hook, concept, footage needed, CTA)
P = [
 (D(2027,1,6),"19.30","A","Awal tahun","Timelapse","Satu hari di H8KI: dari pagi sampai malam","Jam berjalan dari pagi ke malam, dari pickup sampai loading.","Klip pendek tiap 1-2 jam selama satu hari kerja (pagi, siang, sore, malam)","Follow untuk cerita tim kami"),
 (D(2027,1,13),"19.30","B","","Explainer","Berat volume itu apa sih?","Penjelasan sederhana berat volume dengan kardus nyata dan meteran.","Tim mengukur kardus dengan meteran, menimbang di timbangan, angka di layar","Simpan biar nggak kaget ongkir"),
 (D(2027,1,20),"19.30","C","","Kiriman Paling Ribet #2","5 kiriman paling ribet bulan ini","Hitung mundur #5 sampai #1, #1 jadi kejutan.","Satu klip 5 detik untuk tiap barang besar/aneh yang dikirim bulan ini","Barang paling ribet yang pernah kamu kirim?"),
 (D(2027,1,27),"19.30","C","","Kenalan sama Tim #1","Kenalan sama tim: siapa yang packing paketmu?","Satu anggota tim, tiga pertanyaan singkat, teks besar.","Wawancara 30 detik (izin anggota tim), klip ia bekerja","Sapa dia di komentar"),
 (D(2027,2,3),"19.30","D","Imlek (6 Feb)","Tips + ucapan","Kirim hampers Imlek tanpa drama","Tips kirim hampers dan ucapan Gong Xi Fa Cai dari tim.","Hampers dibungkus, tim memberi salam","Chat WhatsApp, link di bio"),
 (D(2027,2,10),"20.30","D","Awal Ramadan (perkiraan 8 Feb)","Real footage","Ramadan, tim tetap jalan","Suasana kerja saat puasa, momen buka bersama di outlet.","Tim bekerja sore hari, buka puasa bersama (izin semua yang tampil)","Tag teman kerja kamu"),
 (D(2027,2,17),"20.30","B","Ramadan","Tips list","Packing parcel Lebaran biar sampai utuh","Langkah packing parcel makanan dan kaca.","Close-up packing parcel: kardus double, sekat, stiker FRAGILE","Simpan sebelum kirim parcel"),
 (D(2027,2,24),"20.30","D","Ramadan","Reminder","Jangan mepet! Batas aman kirim sebelum Lebaran","Tanggal batas aman kirim (dari H8KI), dibuat sangat jelas.","Kalender/teks + tumpukan paket + tim","Share ke keluarga yang mau kirim paket"),
 (D(2027,3,3),"20.30","A","Puncak musim kirim","Real footage + counter","Seminggu sebelum Lebaran, ini yang terjadi di gudang kami","Volume puncak, kerja malam, penghitung paket.","Malam hari: loading truk, tumpukan paket, tim lembur","Follow untuk cerita tim kami"),
 (D(2027,3,10),"08.00","D","Idul Fitri (perkiraan 10 Mar)","Ucapan","Selamat Idul Fitri dari keluarga besar H8KI","Ucapan hangat dari tim semua cabang.","Foto/klip tim semua cabang berbaju Lebaran","Mohon maaf lahir dan batin"),
 (D(2027,3,17),"19.30","C","Setelah Lebaran","Pesan dari Lapangan #2","Terima kasih untuk tim yang lembur sebelum Lebaran","Pesan Owner untuk tim, klip kerja malam.","Rekaman suara Owner + klip lembur dari minggu sebelumnya","Tag teman kerja kamu"),
 (D(2027,3,24),"19.30","B","","Tips","Paket datang? Rekam saat buka paket","Kenapa video unboxing penting sebagai bukti.","Tangan membuka paket sambil merekam dengan HP","Simpan & share"),
 (D(2027,3,31),"19.30","C","","Kiriman Paling Ribet #3","5 kiriman paling ribet setelah Lebaran","Hitung mundur, #1 kejutan.","Klip 5 detik per barang besar/aneh","Barang paling ribet yang pernah kamu kirim?"),
 (D(2027,4,7),"19.30","C","","Kenalan sama Tim #2","Kenalan sama tim: kurir kami","Satu kurir, tiga pertanyaan, satu hari kerja.","Wawancara 30 detik + klip di jalan (izin)","Sapa dia di komentar"),
 (D(2027,4,14),"19.30","B","","Explainer","Cara hitung ongkir sendiri: P × L × T","Rumus sederhana, contoh dengan kardus nyata.","Meteran, kardus, kalkulator di HP","Cek ongkir via WhatsApp, link di bio"),
 (D(2027,4,21),"19.30","D","Hari Kartini","Spotlight","Perempuan di balik paketmu","Tim perempuan H8KI: admin, packing, kasir.","Klip tim perempuan bekerja + kalimat singkat (izin)","Tag perempuan hebat di sekitarmu"),
 (D(2027,4,28),"19.30","A","","Customer story","Dari toko online kecil ke seluruh Indonesia","Kisah pelanggan UMKM yang rutin kirim (dengan izin pelanggan).","Klip toko/produk pelanggan + paketnya di outlet","Punya toko online? Chat WhatsApp"),
 (D(2027,5,5),"19.30","D","Hari Buruh (1 Mei)","Tribute","Terima kasih, para pekerja logistik","Montase tim bekerja, ucapan terima kasih.","Klip tangan & wajah tim bekerja (izin)","Tag teman kerja kamu"),
 (D(2027,5,12),"19.30","B","","Tips","Kirim elektronik: kapan perlu packing kayu?","Barang apa yang perlu packing kayu dan kenapa.","Proses membuat packing kayu, barang elektronik","Simpan sebelum kirim elektronik"),
 (D(2027,5,19),"19.30","D","Idul Adha (perkiraan 17 Mei)","Ucapan","Selamat Idul Adha dari tim H8KI","Ucapan singkat, nilai berbagi.","Foto/klip tim","Follow untuk cerita tim kami"),
 (D(2027,5,26),"19.30","C","","Kiriman Paling Ribet #4","5 kiriman paling ribet bulan ini","Hitung mundur, #1 kejutan.","Klip 5 detik per barang besar/aneh","Barang paling ribet yang pernah kamu kirim?"),
 (D(2027,6,2),"19.30","A","","Real footage + counter","Satu truk muat berapa paket?","Menghitung paket saat satu truk dimuat sampai penuh.","Satu sesi loading truk dari kosong sampai penuh (rekam terus)","Tebak dulu di komentar"),
 (D(2027,6,9),"19.30","C","","Kenalan sama Tim #3","Kenalan sama tim: admin di balik layar","Satu admin, tiga pertanyaan.","Wawancara 30 detik + klip di meja (izin)","Sapa dia di komentar"),
 (D(2027,6,16),"19.30","B","","Tips","Alamat kurang lengkap? Ini akibatnya","Checklist alamat lengkap: nama, nomor HP, patokan, kode pos.","Contoh label kosong (tanpa data asli) diisi benar","Simpan & share"),
 (D(2027,6,23),"19.30","C","Pertengahan tahun","Pesan dari Lapangan #3","Setengah tahun: pesan Owner untuk tim","Refleksi singkat dan semangat untuk semester kedua.","Rekaman suara Owner + klip tim","Tag teman kerja kamu"),
 (D(2027,6,30),"19.30","D","Pertengahan tahun","Recap","Enam bulan, terima kasih pelanggan","Rangkuman momen terbaik enam bulan, terima kasih.","Potongan dari Reels sebelumnya","Follow untuk cerita tim kami"),
 (D(2027,7,7),"19.30","A","","Real footage","Begini proses sortir paket kami","Alur paket dari datang sampai siap berangkat.","Klip tiap tahap sortir (tanpa label terbaca)","Follow untuk cerita tim kami"),
 (D(2027,7,14),"19.30","B","","Tips","Kirim dokumen penting biar aman","Tips amplop, map, dan pengecekan sebelum kirim.","Dokumen contoh (tanpa data asli) dimasukkan ke amplop","Simpan & share"),
 (D(2027,7,21),"19.30","C","","Kiriman Paling Ribet #5","5 kiriman paling ribet bulan ini","Hitung mundur, #1 kejutan.","Klip 5 detik per barang besar/aneh","Barang paling ribet yang pernah kamu kirim?"),
 (D(2027,7,28),"19.30","D","Tahun ajaran baru","Tips","Anak kos baru? Kirim barang pindahan begini","Tips kirim barang pindahan untuk mahasiswa baru.","Kardus pindahan, buku, kipas, dibungkus","Share ke teman yang mau ngekos"),
 (D(2027,8,4),"19.30","C","","Kenalan sama Tim #4","Kenalan sama tim: yang paling lama bekerja","Anggota tim paling senior, kisahnya singkat.","Wawancara 30 detik (izin) + foto lama jika ada","Sapa dia di komentar"),
 (D(2027,8,11),"19.30","D","Menjelang 17 Agustus","Real footage","Merah putih di gudang kami","Tim menghias outlet dan bekerja dengan semangat kemerdekaan.","Tim memasang bendera/dekorasi, baju merah putih","Tag teman kerja kamu"),
 (D(2027,8,17),"09.00","D","HUT RI ke-82","Ucapan","Dirgahayu Indonesia dari tim H8KI","Ucapan singkat dari tim semua cabang.","Foto/klip tim semua cabang memberi hormat/senyum","Merdeka!"),
 (D(2027,8,25),"19.30","B","","Tips","Paket berat? Cara kirim yang aman","Tips packing dan mengangkat barang berat.","Tim mengangkat dan mengemas barang berat dengan benar","Simpan sebelum kirim barang berat"),
 (D(2027,9,1),"19.30","C","","Pesan dari Lapangan #4","Pesan Owner: tentang melayani pelanggan","Pesan singkat Owner tentang pelayanan.","Rekaman suara Owner + klip pelayanan di outlet","Tag teman kerja kamu"),
 (D(2027,9,8),"19.30","D","Hari Pelanggan Nasional (4 Sep)","Thank-you","Terima kasih, pelanggan setia","Ucapan terima kasih, sapaan untuk pelanggan (dengan izin).","Tim memegang tulisan terima kasih, klip pelanggan datang (izin)","Tag pelanggan setia kami"),
 (D(2027,9,15),"19.30","C","","Kiriman Paling Ribet #6","5 kiriman paling ribet bulan ini","Hitung mundur, #1 kejutan.","Klip 5 detik per barang besar/aneh","Barang paling ribet yang pernah kamu kirim?"),
 (D(2027,9,22),"19.30","B","Musim promo online","Tips seller","Seller online: siapkan paket sebelum kurir datang","Checklist seller untuk pengiriman cepat.","Meja seller dengan paket siap, tim pickup","Punya toko online? Chat WhatsApp"),
 (D(2027,9,29),"19.30","A","","Real footage","Pickup ke tempatmu, begini prosesnya","Dari chat WhatsApp sampai paket dijemput.","Layar chat (tanpa data asli), kurir datang, paket diambil","Chat WhatsApp, link di bio"),
 (D(2027,10,6),"19.30","D","Hari Batik (2 Okt)","Real footage","Hari ini tim kami kerja pakai batik","Tim berbatik saat bekerja.","Klip tim berbatik di semua cabang","Tag teman kerja kamu"),
 (D(2027,10,13),"19.30","C","","Kenalan sama Tim #5","Kenalan sama tim: wajah baru","Anggota tim baru, kesan pertama.","Wawancara 30 detik (izin)","Sapa dia di komentar"),
 (D(2027,10,20),"19.30","B","Menjelang 11.11","Tips seller","Siap-siap 11.11: tips kirim saat ramai","Tips seller menghadapi lonjakan pesanan.","Tumpukan paket, tim menyortir","Simpan & share"),
 (D(2027,10,27),"19.30","D","Sumpah Pemuda (28 Okt)","Spotlight","Anak muda di balik pengiriman","Tim muda H8KI dan semangatnya.","Klip tim muda bekerja + kalimat singkat (izin)","Tag teman seumuranmu"),
 (D(2027,11,3),"19.30","C","","Kiriman Paling Ribet #7","5 kiriman paling ribet bulan ini","Hitung mundur, #1 kejutan.","Klip 5 detik per barang besar/aneh","Barang paling ribet yang pernah kamu kirim?"),
 (D(2027,11,10),"19.30","D","Hari Pahlawan","Tribute","Pahlawan paketmu: kurir kami","Penghormatan untuk kurir yang mengantar setiap hari.","Klip kurir di jalan dan saat serah terima (izin)","Tag kurir langgananmu"),
 (D(2027,11,17),"19.30","B","Setelah 11.11","Tips","Paket belum sampai? Cara cek statusnya","Cara cek status paket lewat WhatsApp H8KI.","Layar chat contoh (tanpa data asli)","Chat WhatsApp, link di bio"),
 (D(2027,11,24),"19.30","C","Akhir tahun","Pesan dari Lapangan #5","Satu tahun konsisten: pesan Owner","Refleksi satu tahun konten dan kerja tim.","Rekaman suara Owner + klip terbaik setahun","Tag teman kerja kamu"),
 (D(2027,12,1),"19.30","B","Akhir tahun","Tips list","3 cara packing biar paket nggak rusak","Tiga langkah packing barang mudah pecah, satu per satu dengan teks besar.","Tangan tim membungkus barang: bubble wrap, kardus double, stiker FRAGILE (close-up)","Simpan video ini sebelum kirim paket"),
 (D(2027,12,8),"19.30","D","Natal & akhir tahun","Reminder","Mau kirim kado akhir tahun? Kirim lebih awal","Pengingat kirim lebih awal sebelum libur akhir tahun, dengan tanggal batas dari H8KI.","Paket kado dibungkus rapi, tim tersenyum menyerahkan paket","Chat WhatsApp, link di bio"),
 (D(2027,12,15),"19.30","A","Setelah 12.12 (Harbolnas)","Real footage + counter","Setelah 12.12, ini isi gudang kami","Tumpukan paket setelah Harbolnas, penghitung paket naik, tim bekerja cepat.","Wide shot tumpukan paket, tim menyortir, truk dimuat (10-20 detik per shot)","Follow untuk cerita tim kami"),
 (D(2027,12,22),"19.30","C","Akhir tahun","Kiriman Paling Ribet #8","5 kiriman paling ribet tahun ini","Hitung mundur edisi akhir tahun, #1 kejutan.","Klip terbaik barang besar/aneh sepanjang tahun","Barang paling ribet yang pernah kamu kirim?"),
 (D(2027,12,29),"19.30","D","Penutup FY27","Recap","52 minggu, satu cerita: terima kasih","Montase 52 Reels, terima kasih untuk tim dan pelanggan.","Potongan dari semua Reels","Follow untuk cerita tahun depan"),
]
assert len(P) == 52, len(P)
DAYS = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
WA = "Nomor WA pusat di layar penutup + di caption; \"klik link di bio\" (wa.me dengan pesan otomatis)"
ADS_END = D(2027, 12, 31)


def ads_for(d, first_of_month):
    """Paid-ads action for the week (FY27)."""
    if d > ADS_END:
        return "Sesuai keputusan evaluasi bulan ke-6"
    test = "Cek 24 jam; jika lolos: uji iklan Rp 50rb/hari x 3 hari (kunjungan profil)"
    if d.month == 1 and d.year == 2027:
        if first_of_month:
            return ("Minggu ini: uji Reels 5, 6, 7 yang sudah tayang + Reels ini (Rp 50rb/hari x 3 hari masing-masing); "
                    "Reels dengan biaya/follower termurah dipromosikan ± Rp 65rb/hari sampai akhir Januari")
        return test
    if first_of_month:
        return test + ". + Mulai promosi follower bulan ini: Reels termurah biaya/follower bulan lalu, ± Rp 65rb/hari"
    return test


def wa_target(d):
    return {3: "15", 4: "20", 5: "25"}.get(d.month, "dicatat") if D(2027, 3, 1) <= d <= ADS_END else ("dicatat" if d <= ADS_END else "")

with open("content_plan.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["no", "date", "day", "time_wib", "pillar", "pillar_name", "occasion", "format", "hook", "concept",
                "footage_needed", "cta", "whatsapp", "paid_ads", "status"])
    seen = set()
    for k, (d, t, p, occ, fmt, hook, con, foot, cta) in enumerate(P, 1):
        fm = (d.year, d.month) not in seen; seen.add((d.year, d.month))
        w.writerow([k, d.isoformat(), DAYS[d.weekday()], t, p, PILLARS[p][0], occ, fmt, hook, con, foot, cta, WA, ads_for(d, fm), "Planned"])

wb = Workbook()
ws = wb.active
ws.title = "Plan 52 Weeks"
F = "Arial"
thin = Side(style="thin", color="CFD3DA")
navy = PatternFill("solid", fgColor="14213D")
ws["A1"] = "H8KI Logistik Lionindo — Instagram Reels plan FY27, 52 weeks (January – December 2027)"
ws["A1"].font = Font(name=F, size=14, bold=True, color="14213D")
ws["A2"] = ("One Reel a week. Times are WIB and get a final check each week (Instagram peak + timing chart). "
            "Edit only the Status column (yellow) and Notes. Islamic holiday dates are estimates until the government sets them.")
ws["A2"].font = Font(name=F, size=10, italic=True, color="6B7280")
hdr = ["No", "Date", "Day", "Time (WIB)", "Pillar", "Occasion", "Format", "Hook (on screen)", "Concept",
       "Footage needed from the team", "Call to action", "WhatsApp in the Reel", "Paid ads this week", "Status", "Notes"]
widths = [5, 12, 9, 10, 20, 24, 22, 38, 46, 52, 30, 34, 44, 18, 30]
for c, (h, wd) in enumerate(zip(hdr, widths), 1):
    cell = ws.cell(row=4, column=c, value=h)
    cell.font = Font(name=F, size=10, bold=True, color="FFFFFF")
    cell.fill = navy
    cell.alignment = Alignment(vertical="center", wrap_text=True)
    ws.column_dimensions[cell.column_letter].width = wd
ws.row_dimensions[4].height = 30
yellow = PatternFill("solid", fgColor="FFF4C2")
seen = set()
for k, (d, t, p, occ, fmt, hook, con, foot, cta) in enumerate(P, 1):
    r = 4 + k
    fm = (d.year, d.month) not in seen; seen.add((d.year, d.month))
    vals = [k, d, DAYS[d.weekday()], t, f"{p} · {PILLARS[p][0]}", occ, fmt, hook, con, foot, cta, WA, ads_for(d, fm), "Planned", ""]
    for c, v in enumerate(vals, 1):
        cell = ws.cell(row=r, column=c, value=v)
        cell.font = Font(name=F, size=10, bold=(c == 8))
        cell.alignment = Alignment(vertical="top", wrap_text=True)
        cell.border = Border(bottom=thin)
    ws.cell(row=r, column=2).number_format = "DD MMM YYYY"
    ws.cell(row=r, column=5).fill = PatternFill("solid", fgColor=PILLARS[p][2])
    ws.cell(row=r, column=14).fill = yellow
    ws.row_dimensions[r].height = 58
last = 4 + len(P)
dv = DataValidation(type="list", formula1='"Planned,Footage requested,Footage received,Edited,Approved,Posted,Skipped"', allow_blank=False)
ws.add_data_validation(dv)
dv.add(f"N5:N{last}")
ws.freeze_panes = "C5"
ws.auto_filter.ref = f"A4:O{last}"
ws.cell(row=5, column=14).comment = Comment("Choose from the list: Planned, Footage requested, Footage received, Edited, Approved, Posted, Skipped.", "LinkedERP")

s2 = wb.create_sheet("Pillars & Rules")
s2.column_dimensions["A"].width = 26
s2.column_dimensions["B"].width = 70
s2.column_dimensions["C"].width = 14
s2.column_dimensions["D"].width = 14
s2["A1"] = "Content pillars"
s2["A1"].font = Font(name=F, size=13, bold=True, color="14213D")
for c, h in enumerate(["Pillar", "What it is", "Reels planned", "Posted so far"], 1):
    cell = s2.cell(row=3, column=c, value=h)
    cell.font = Font(name=F, size=10, bold=True, color="FFFFFF")
    cell.fill = navy
for i, (key, (name, desc, col)) in enumerate(PILLARS.items()):
    r = 4 + i
    s2.cell(row=r, column=1, value=f"{key} · {name}").fill = PatternFill("solid", fgColor=col)
    s2.cell(row=r, column=2, value=desc)
    s2.cell(row=r, column=3, value=f"=COUNTIF('Plan 52 Weeks'!$E$5:$E${last},\"{key} ·*\")")
    s2.cell(row=r, column=4, value=f"=COUNTIFS('Plan 52 Weeks'!$E$5:$E${last},\"{key} ·*\",'Plan 52 Weeks'!$N$5:$N${last},\"Posted\")")
s2.cell(row=8, column=1, value="Total").font = Font(name=F, size=10, bold=True)
s2.cell(row=8, column=3, value="=SUM(C4:C7)").font = Font(name=F, size=10, bold=True)
s2.cell(row=8, column=4, value="=SUM(D4:D7)").font = Font(name=F, size=10, bold=True)
rules = [
    ("Brand name", "H8KI Logistik Lionindo (legal name: PT Hoki Logistik Lionindo). Owner credit: Gunardi Minah, Owner H8KI."),
    ("Never", "Tag or mention Lion Parcel. Name one city or one branch (content represents all branches). Show readable addresses or customer data."),
    ("Permission", "Everyone shown or heard must agree. Customer stories only with the customer's permission."),
    ("Footage", "Send original files (Google Drive), not via WhatsApp. Hold the phone steady; 10-20 seconds per shot; vertical unless noted."),
    ("Posting time", "Default Wednesday 19.30 WIB (after Isya). Ramadan: 20.30. Holiday greetings: morning of the day. Final slot is checked each week."),
    ("Music", "Licensed tracks only; keep the credit line in the caption when the licence asks for it."),
    ("WhatsApp", "Every Reel: central WhatsApp number on the end card and in the caption, plus 'klik link di bio' (wa.me link with the automatic message 'saya dari Instagram')."),
    ("Paid ads", "Max Rp 3 juta a month incl. PPN: Rp 1.95 jt follower promotion + Rp 750 rb tests. Only Reels that pass the 24-hour check. Never buy followers."),
    ("Standby team", "At least 10 people (target 20) from all branches watch to the end, like, save, comment (4+ words, not identical) and share in the first 30 minutes after every post (19.30-20.00)."),
    ("Every post", "Cover, caption with hashtags #H8KI #H8KILogistikLionindo, pinned first comment, Story share, report after 1 h / 24 h / 72 h."),
]
s2["A11"] = "Rules for every Reel"
s2["A11"].font = Font(name=F, size=13, bold=True, color="14213D")
for i, (a, b) in enumerate(rules):
    r = 12 + i
    s2.cell(row=r, column=1, value=a).font = Font(name=F, size=10, bold=True)
    s2.cell(row=r, column=2, value=b).alignment = Alignment(wrap_text=True, vertical="top")
    s2.row_dimensions[r].height = 32
for row in s2.iter_rows():
    for cell in row:
        if cell.font.name != F:
            cell.font = Font(name=F, size=cell.font.size or 10, bold=cell.font.bold, color=cell.font.color)
s3 = wb.create_sheet("Ads FY27")
s3["A1"] = "Paid ads plan FY27, January – December 2027 (max Rp 3 juta a month including PPN)"
s3["A1"].font = Font(name=F, size=13, bold=True, color="14213D")
cols = ["Month", "Follower promotion", "Tests of new Reels", "Ads total", "PPN 11%", "Paid to Meta", "Follower target (end of month)", "Views from ads (approx.)", "Focus"]
cw = [10, 20, 20, 16, 14, 16, 18, 16, 60]
for c, (h, wd) in enumerate(zip(cols, cw), 1):
    cell = s3.cell(row=3, column=c, value=h)
    cell.font = Font(name=F, size=10, bold=True, color="FFFFFF"); cell.fill = navy
    cell.alignment = Alignment(wrap_text=True, vertical="center")
    s3.column_dimensions[cell.column_letter].width = wd
s3.row_dimensions[3].height = 32
plan6 = [("Jan 2027", 1950000, 750000, 1200, 80000, "Start: January Reels (filmed in December) go live. Week 1: test Reels 5, 6, 7 + the new Reel; promote the cheapest per follower. Measure the real cost per follower."),
         ("Feb 2027", 1950000, 750000, 1550, 80000, "Promote last month's best Reel. Imlek, Ramadan starts."),
         ("Mar 2027", 1950000, 750000, 1900, 80000, "Lebaran season: 'batas aman kirim' Reel. Month-3 review: continue, change targets or change approach."),
         ("Apr 2027", 1950000, 750000, 2300, 80000, "Collab posts with branch accounts and customers (with permission)."),
         ("May 2027", 1950000, 750000, 2650, 80000, "Series formats that worked; Idul Adha."),
         ("Jun 2027", 1950000, 750000, 3000, 80000, "6-month report: real numbers vs estimate; decide the H2 budget (A, B or C)."),
         ("Jul 2027", 1950000, 750000, 3450, 80000, "H2 starts with the formats proven in H1. New school year."),
         ("Aug 2027", 1950000, 750000, 3900, 80000, "17 Agustus content."),
         ("Sep 2027", 1950000, 750000, 4350, 80000, "Hari Pelanggan Nasional; seller tips before the online-sale season."),
         ("Oct 2027", 1950000, 750000, 4800, 80000, "Hari Batik; prepare for 11.11 (ad prices rise in Nov–Dec)."),
         ("Nov 2027", 1950000, 750000, 5250, 80000, "11.11 season: views may come in lower as ad prices rise."),
         ("Dec 2027", 1950000, 750000, 5700, 80000, "12.12 and year end; FY27 report and FY28 plan.")]
for i, (m, fol, tst, tgt, wa, focus) in enumerate(plan6):
    r = 4 + i
    s3.cell(row=r, column=1, value=m)
    s3.cell(row=r, column=2, value=fol); s3.cell(row=r, column=3, value=tst)
    s3.cell(row=r, column=4, value=f"=B{r}+C{r}")
    s3.cell(row=r, column=5, value=f"=ROUND(D{r}*0.11,0)")
    s3.cell(row=r, column=6, value=f"=D{r}+E{r}")
    s3.cell(row=r, column=7, value=tgt); s3.cell(row=r, column=8, value=wa); s3.cell(row=r, column=9, value=focus)
    for c in range(1, 10):
        cell = s3.cell(row=r, column=c)
        cell.font = Font(name=F, size=10, color="0000FF" if c in (2, 3, 7, 8) else "000000")
        cell.alignment = Alignment(wrap_text=True, vertical="top")
        if c in (2, 3, 4, 5, 6):
            cell.number_format = '"Rp "#,##0'
        if c in (7, 8):
            cell.number_format = '#,##0'
    s3.row_dimensions[r].height = 32
s3.cell(row=16, column=1, value="Total FY27").font = Font(name=F, size=10, bold=True)
for c in "BCDEF":
    cell = s3[f"{c}16"]; cell.value = f"=SUM({c}4:{c}15)"; cell.font = Font(name=F, size=10, bold=True); cell.number_format = '"Rp "#,##0'
s3["A18"] = ("Blue = planning inputs (edit them). December 2026 is preparation (no ad spend): WhatsApp number, ad account, filming January. "
             "January is the measuring month, so its follower estimate is lower. Estimates assume about Rp 6.500 per follower from ads plus organic growth; "
             "the real figure is known after January and the estimates are updated then. Months 7-12 are reviewed at the June report. Views: Rp 2,7 juta at Rp 23.000-32.000 per 1.000 views is about 84.000-117.000; 80.000 is the safe estimate. WhatsApp chats are recorded weekly but are not a target.")
s3["A18"].font = Font(name=F, size=10, italic=True, color="6B7280")
s3.merge_cells("A18:I19"); s3["A18"].alignment = Alignment(wrap_text=True, vertical="top")
s3.row_dimensions[18].height = 30
wb.save("H8KI_Content_Plan_52_Weeks.xlsx")
print("ok", len(P))
