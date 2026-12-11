# Tata bahasa adegan — dokumenter ala channel explainer besar

Status: **[T] hipotesis kerja.** Pola di bawah ditulis dari pengetahuan umum tentang gaya channel explainer besar, BELUM diukur di repo ini. Sebelum film pertama di sebuah niche, bedah 3–5 video acuan lewat `video-analyzer` dan ganti angka [T] dengan angka terukur [V].

## 1. Acuan per niche (pilih yang paling dekat dengan topik)

| Niche | Contoh channel acuan | Gaya skill | Yang diambil |
|---|---|---|---|
| Geopolitik, perdagangan, perbatasan | Vox, Johnny Harris, RealLifeLore, Wendover, PolyMatter | peta-data | peta sebagai panggung, angka yang dipertaruhkan, rute |
| Ekonomi, bisnis, data | Vox, PolyMatter, Economics Explained | peta-data | grafik tunggal yang jelas, satu angka per poin |
| Sejarah | Kings and Generals, Johnny Harris | peta-data | peta berurutan waktu, rute pasukan/perdagangan |
| Kasus nyata, misteri, kejahatan | LEMMiNO, JCS, Barely Sociable | case-file | berkas, bukti disambung, ketegangan pelan |

Nama channel hanya acuan ritme dan tata bahasa visual. Jangan meniru logo, judul seri, musik, font, atau tampilan merek mereka (SKILL §0 L6).

## 2. Pola struktur [T]

1. **Dingin terbuka (0–30 dtk):** satu gambar + satu klaim yang aneh/bertaruhan tinggi ("Kapal ini membawa …"). Peta-data: `peta_sorot` dengan angka. Case-file: `berkas_judul` lalu `potongan_objek`.
2. **Pertanyaan inti** diucapkan eksplisit sebelum menit 1. `kutipan_sorot` atau `kartu_fig`.
3. **Bab bernomor** (3–6) dengan `judul_bab`; tiap bab menjawab satu sub-pertanyaan.
4. **Eskalasi:** angka membesar, peta melebar dari lokal ke global, atau papan bukti makin padat.
5. **Balik ke pertanyaan inti** dan jawab; tutup dengan implikasi, bukan ringkasan.

## 3. Ritme visual [T]

- Perubahan visual tiap ~3–6 dtk di peta-data, ~5–9 dtk di case-file (lebih pelan, lebih banyak napas).
- Satu adegan menahan satu ide. Bila narasi berganti ide, adegan berganti atau sesuatu baru muncul di adegan itu.
- Angka besar ditahan cukup lama untuk dibaca dua kali (≥2,5 dtk setelah selesai menghitung).
- Peta selalu memberi orientasi dulu (wilayah lebih luas, lalu zoom ke titik).
- Hening/napas 1–2 dtk sebelum pengungkapan penting; ini dianggarkan di `napas`, bukan sisa waktu.

## 4. Pemetaan kalimat → tipe adegan

| Narasi berbicara tentang… | Tipe |
|---|---|
| tempat + apa yang dipertaruhkan | `peta_sorot` |
| perjalanan, aliran, penyebaran | `peta_rute` / `potongan_objek` |
| satu angka kunci | `angka_besar` / `angka_tebusan` |
| perubahan dari waktu ke waktu | `grafik_garis` |
| kata orang/dokumen | `kutipan_sorot` (atribusi wajib) |
| perbandingan dua keadaan | `foto_belah` |
| hubungan antar orang/bukti | `papan_bukti` |
| rangkuman fakta yang diketahui | `kartu_fig` |
| ganti bagian | `judul_bab` / `berkas_judul` |

## 5. Yang membuat gaya ini gagal

- Teks layar mengulang narasi kata per kata (kecuali `kutipan_sorot` yang memang kutipan).
- Dua angka bersaing di satu layar.
- Peta tanpa label tempat yang disebut narasi.
- Animasi dekoratif yang tidak mengikuti kalimat (gerak tanpa arti).
- Case-file dipakai untuk topik ringan sampai terasa parodi; atau peta-data untuk kisah personal yang butuh keintiman.
