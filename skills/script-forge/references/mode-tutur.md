# Mode tutur untuk FAKTA — DOKUMENTER vs DRAMATIS

Rujukan lengkap untuk SKILL.md §1.2 dan §7.3. Tujuan: dua naskah atas **fakta yang sama** harus berbeda **secara struktur**, bukan hanya register. Uji v1 (Juliane) menghasilkan dua versi yang hampir sama karena beda hanya di diksi dan beberapa kata "barangkali"; urutan, unit bab, kala, dan cara memakai sumber identik. Perbedaan dibuat di sini lewat **enam keputusan struktural**: hook, urutan, kala, unit bab, perlakuan sumber/kutipan, dan kait akhir bab.

Tanda: **[T]** = target rancangan, belum diukur pada kanal nyata. Data terukur dari transkrip kanal nyata (MrBallen, Mr. Nightmare, Relatos de la Noche, Sosok Tua, studi Tuan Le) ada di dokumen proyek yang **tidak terbaca oleh sesi yang menulis v2** (alat proyek tak tersedia); satu-satunya data terukur yang dipakai di sini berasal dari ringkasan riset gaya (`profil-gaya.md`): dua transkrip penuh (MrBallen "Nigerian death factory"; Mr. Nightmare kompilasi) dengan hasil kualitatif — angka kata/kalimat per kanal **belum diukur**. Langkah yang disarankan: ganti semua [T] di §4 dengan angka dari `bedah-mendalam-*` setelah dibaca.

## 1. Tabel kontras (keputusan struktural)

| Dimensi | DOKUMENTER | DRAMATIS |
|---|---|---|
| **Hook** | Pertanyaan/taruhan, ATAU **hasil-dulu**: 1–3 baris hasil/akibat terdokumentasi dalam kala lampau (bukan adegan kala kini rekaan), lalu pertanyaan "bagaimana"; tetap fakta anomali + janji ruang lingkup (perbaikan C2/A1-A3, 2026-12-03) | Cold open: 2–5 baris adegan puncak, kala kini, dipotong sebelum jawaban; lalu **putar balik** |
| **Urutan** | Kronologis **dengan konteks**: latar → kronologi → titik perdebatan → dampak | Cold open → mundur ke konteks (singkat) → adegan demi adegan maju → kembali ke titik cold open → sesudahnya |
| **Kala** | Lampau untuk peristiwa; kini hanya untuk bingkai ("Hari ini, …") | **Kini** untuk adegan rekonstruksi; lampau hanya untuk latar yang mundur dan kilas balik |
| **Unit bab** | Tema/waktu ("Sang ibu dan stasiun riset", "Apa kata penyelidik") — sering dibuka dengan penjelas | **Adegan** (tempat+waktu+tindakan) — dibuka dengan aksi atau indra |
| **Eksposisi** | Berhenti dan menjelaskan mekanisme, sebab, dan "mengapa" (baris `jelaskan=ya`) | Minimal; konteks dijahit dalam adegan (satu klausa), tak ada penjelasan terpisah |
| **Sumber** | **Atribusi dalam kalimat** padat; konflik antar sumber disebut tegas | Label layar + deskripsi; dalam kalimat hanya untuk isi batin ("ia kelak menulis…") dan klaim rawan |
| **Kutipan** | Dibaca narator + atribusi ("kata penyelidik: …") | Kutipan terdokumentasi dirender sebagai **dialog** `D<nn>` bertanda penutur; tak ada dialog baru |
| **POV** | Narator analis, jarak; boleh "kita" | Orang ketiga dekat pada satu tokoh; kamera hanya melihat yang ia lihat/dengar |
| **Kait akhir bab** | **Jembatan**: taruhan atau pertanyaan bab berikutnya | **Cliffhanger** (ancaman terungkap, hasil ditahan); janji dibayar ≤90 dtk |
| **Sensorik** | Secukupnya, satu detail per bab | Inti: ≥1 indra konkret per adegan; dari palet terdokumentasi dulu |
| **Penutup** | Refleksi berbasis fakta + konteks lanjutan + objek loop | Gambar akhir/aksi kecil di titik yang sama dengan cold open (loop adegan) |
| **Label** | Sumber di deskripsi | "Rekonstruksi dramatis berdasarkan kesaksian/sumber" di layar + deskripsi |
| **Visual yang dituju** | Peta, arsip, diagram **yang diperagakan bergerak**, artefak asli. Kartu teks statis adalah jalan terakhir, bukan bawaan (perbaikan C2/A1-A3, 2026-12-03) | Rekonstruksi stilistik, siluet, close-up benda (tanpa wajah bila orang nyata) |

## 2. Resep struktur

### 2.1 DOKUMENTER (mid-form 5–7 mnt; ±5 bab pendek)
1. **Hook** (pertanyaan/taruhan) + janji (§4 SKILL).
2. **Bab 1 Latar**: siapa, di mana, mengapa penting; konteks bersumber (penjelas).
3. **Bab 2 Kronologi inti** dengan engsel waktu; di sela, **penjelas** satu-dua baris: mekanisme ("mengapa kursi berputar memperlambat jatuh — menurut para ahli…"), sebab, perbandingan.
4. **Bab 3 Titik perdebatan**: konflik antar sumber dinyatakan terbuka; apa yang diketahui vs tak diketahui.
5. **Bab 4 Dampak/penyelidikan**: laporan resmi, konsekuensi.
6. **Penutup**: refleksi faktual + objek loop. Jembatan antar bab berupa pertanyaan/taruhan yang dijawab bab berikutnya.
7. **Kait ulang (re-hook)** (perbaikan C2/A1-A3, 2026-12-03): pertanyaan/taruhan baru (`kait=PERTANYAAN`, boleh di tengah bab) minimal tiap ±90 dtk waktu ucap [T]. `naskah_cek.py ukur` melaporkan `jarak_loop_maks` (kata dan dtk) antar baris bertag `kait=` CLIFF/PERTANYAAN.

### 2.2 DRAMATIS (mid-form 5–7 mnt)
1. **Cold open** (adegan puncak, kala kini).
2. **Putar balik** (`putar=ya`): kartu/judul + satu kalimat yang menandai kembali ke awal.
3. **Adegan-adegan** (tiap bab = satu adegan: tempat+waktu+tindakan+indra), masing-masing diakhiri **cliffhanger**.
4. **Titik temu**: adegan cold open terulang dari sisi lain, sekarang dengan konteks.
5. **Sesudahnya**: dua-tiga baris faktual (jejak, dampak) + gambar penutup.
6. Eksposisi dijahit ke dalam adegan (≤1 klausa), tak ada baris penjelas berdiri sendiri.

### 2.3 Aturan "dramatisasi bertanda" (tokoh nyata) — ulang dari SKILL §1.2
Tiga lapis boleh (lingkungan plausibel, tindakan kecil konsisten, batin dari catatan tokoh sendiri); semua diberi tag `rekon=`. Lapis 1–2 (LINGKUNGAN, TINDAKAN: tak bersumber) **≤15% baris**; lapis 3 (BATIN-SENDIRI) bersumber dan dihitung terpisah; fakta bersumber yang hanya disajikan sebagai adegan **tidak** diberi `rekon`. Daftar di bagian `## Hasil gerbang`. Dilarang: dialog karangan; motif/niat yang tak tercatat; tokoh bernama baru; waktu/warna/merek/nomor kursi di luar lembar fakta. Pengujian batas: **hapus semua baris `rekon=`** — adegan tetap harus benar secara faktual; bila rusak, ada fakta yang diselundupkan.

### 2.4 Catatan per bahasa
- **ID**: bahasa Indonesia tidak menandai kala secara gramatikal. "Kala kini" diwujudkan dengan: tanpa penanda lampau (sudah, telah, pernah, waktu itu, kala itu, dulu), kata kerja aktif langsung, penanda waktu yang berjalan ("Satu detik. Dua."), dan kalimat pendek. "Lampau/dokumenter" diwujudkan dengan penanda ("pada 24 Desember 1971", "sudah", "kemudian", "menurut laporan").
- **EN**: kala gramatikal (present for scene, past for documentary). Hindari "historical present" di dokumenter; hindari past perfect berlapis di dramatis.

## 3. Daftar tag untuk pengukuran (di awal kolom Catatan sutradara)
`[jenis=ADEGAN|EKSPOSISI|ATRIBUSI|KUTIPAN|JEMBATAN|DISCLAIMER; kala=PRESEN|LAMPAU|NETRAL; kait=CLIFF|PERTANYAAN|—; putar=ya; rekon=LINGKUNGAN|TINDAKAN|BATIN-SENDIRI; jelaskan=ya; jeda=<dtk>]`
Definisi: ADEGAN = baris yang menaruh pembaca di tempat+waktu tertentu dengan tindakan/indra; EKSPOSISI = penjelasan/latar/ringkasan; ATRIBUSI = baris yang pokoknya menyebut siapa/apa sumbernya; KUTIPAN = baris berisi ucapan terdokumentasi; JEMBATAN = baris transisi antar bab; DISCLAIMER = baris label. Satu baris satu `jenis`.

## 4. Pita metrik dan ambang kontras (dihitung `scripts/naskah_cek.py ukur|kontras`)

| # | Metrik | DOKUMENTER | DRAMATIS | Ambang selisih |
|---|---|---|---|---|
| K1 | % baris `kala=PRESEN` dari semua baris narasi | ≤10% | ≥45% | ≥35 poin |
| K2 | % baris `jenis=ADEGAN` | ≤25% | ≥55% | ≥30 poin |
| K3 | Cold open (3 baris pertama semua `ADEGAN`+`PRESEN`; ada baris `putar=ya` kemudian) | tidak | ya | berbeda |
| K4 | Atribusi dalam kalimat per 100 kata (frasa sumber: menurut, tercatat, kata, penyelidik menyimpulkan…) | 4,0–7,0 (pita, bukan lantai — A-1) | ≤2,5 | ≥1,5 |
| K5 | Jumlah `kait=CLIFF` | ≤1 | ≥3 dan ≥ jumlah bab −1 | ≥3 |
| K6 | % baris `jelaskan=ya` | ≥12% | ≤4% | ≥8 poin |
| K7 | Jumlah baris dialog `D` (kutipan terdokumentasi sebagai dialog) | 0 | ≥2 | ≥2 |
| K8 | Tumpang-tindih 5-gram antar versi (di luar baris kutipan/dialog), maks dari dua arah | — | — | ≤20% |

Metrik K1, K2, K5, K6 bergantung pada tag yang diberi penulis (rawan menilai diri sendiri); K4, K7, K8 dan metrik informasi bebas-tag (sensorik per 100 kata, kata/kalimat) dihitung langsung dari teks. Laporkan keduanya berdampingan. Semua pita **[T]** (ditetapkan sebagai rancangan; belum dikalibrasi pada kanal nyata). **Lolos kontras:** selisih K1–K7 memenuhi ambang (masing-masing versi juga berada di pita modenya) pada **≥5 dari 7**, **dan** K8 ≤20%. Gagal → ubah struktur (hook, urutan, kala, unit bab, cara memakai sumber), bukan kosakata.

Satu naskah tunggal diperiksa lewat pita modenya sendiri (`ukur --mode DOKUMENTER|DRAMATIS`): metrik di luar pita dilaporkan sebagai penyimpangan beralasan atau diperbaiki.

**K4 DOKUMENTER adalah pita, bukan lantai (aturan A-1, ditanam 2026-12-05 dari review pola Peraliya; doktrin penuh di SKILL.md §6.3):** 4,0–7,0 per 100 kata [T] DAN baris berpenanda atribusi ≤ 1/3 jumlah baris [T]. Di bawah lantai menandakan klaim rawan kurang berjarak; di atas plafon narator terdengar membaca catatan kaki — keduanya penyimpangan; baris ber-atribusi >50% = FAIL. Posisi: atribusi mengikuti klaimnya; baris yang dibuka formula atribusi maks 1 dari 5 baris [T], tidak pernah di jendela hook kecuali atribusinya sendiri adalah beritanya.

## 5. Contoh peta beat untuk fakta yang sama (kasus Juliane Koepcke, ±5–7 menit)

| | DOKUMENTER | DRAMATIS |
|---|---|---|
| Hook | "Dari sembilan puluh dua orang di pesawat itu, satu hidup. Bagaimana seorang remaja bertahan?" | Cold open: cahaya putih di sayap kanan; sabuk; hadiah Natal berhamburan; kata ibunya; jatuh dan berputar — potong |
| B1 | Latar: keluarga ilmuwan, stasiun riset, aturan air | Putar balik: pagi 24 Des, bandara Lima (konteks 1 klausa) |
| B2 | Pesawat dan badai (konteks) | Adegan: kabin dan kursi — cliff: "ia pingsan sebelum tanah" |
| B3 | Mengapa selamat: penjelasan ahli (mekanisme) | Adegan: lantai hutan pagi Natal — cliff: "kacamatanya tak ada" |
| B4 | Aturan air dan mengapa itu masuk akal; cerita hari-hari | Adegan: sungai — cliff: ranting dan sebaris kursi |
| B5 | Perdebatan sumber + penyelidikan resmi | Adegan: gubuk dan pagi hari kesebelas — cliff: langkah kaki |
| Penutup | Dampak dan pascakisah + loop kursi/air | Kembali ke kursi di udara, lalu air sungai pagi |

## 6. Kesalahan umum
- Mengganti "ia membuka mata" dengan "ia telah membuka mata" lalu menyebutnya mode berbeda — itu hanya kala. Ukur K2, K5, K6 untuk mendeteksi.
- DRAMATIS yang menumpuk atribusi di tiap kalimat sehingga adegan tak bernapas: pindahkan sumber ke label layar dan deskripsi.
- DOKUMENTER yang membuka dengan adegan **kala kini rekaan** adalah cold open. Hasil-dulu lampau yang bersumber adalah hook dokumenter yang sah (perbaikan C2/A1-A3, 2026-12-03).
- Menambah "rekon" demi panjang: dilarang (SKILL §3.2).
