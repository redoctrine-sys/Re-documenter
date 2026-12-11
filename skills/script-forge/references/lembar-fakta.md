# Membangun lembar fakta (protokol riset) — untuk jenis FAKTA

Rujukan SKILL.md §2. Naskah FAKTA tidak mulai sebelum lembar fakta lolos §6 dokumen ini. Fiksi memakai story bible (`fiksi.md`), bukan dokumen ini.

## 1. Alur riset (urut)
1. **Rumuskan pertanyaan** (apa yang akan dijanjikan hook?) dan **ruang lingkup** (bab apa yang perlu fakta apa). Hitung kebutuhan fakta dari anggaran (SKILL §3.1) sebelum mencari.
2. **Kumpulkan sumber bertingkat** (lihat §2). Catat URL/judul/tanggal akses. Alat penelusur sering mengembalikan ringkasan model kecil, bukan teks halaman — **perlakukan ringkasan sebagai petunjuk, bukan bukti**; fakta penting diperiksa pada sumber yang lebih langsung bila tersedia.
3. **Ekstrak fakta atomik** (satu klaim per baris), dengan kode sumber.
4. **Triangulasi:** setiap fakta ≥2 sumber independen (§3). Yang hanya satu → SATU SUMBER.
5. **Catat konflik** (§4) — sebelum menulis rumusan.
6. **Palet sensorik** (DRAMATIS) — §5.
7. **Cek etika** (SKILL §8) dan **data visual** bila tokoh nyata digambar.
8. **Cek cukup-tidaknya** terhadap durasi (SKILL §3.2) → riset tambahan / segmen konteks / pendekkan.
9. **Gerbang masuk** (§6).

## 2. Hierarki sumber
| Tingkat | Jenis | Contoh | Peran |
|---|---|---|---|
| 1 Primer | Kesaksian dan dokumen asli | memoar, wawancara langsung, putusan/laporan resmi, arsip, rekaman | Dasar fakta penting; kutipan terdokumentasi |
| 2 Jurnalisme bereputasi | Reportase sendiri berbyline, editorial jelas | surat kabar besar, majalah, penyiar publik | Dasar fakta; konfirmasi tingkat 1 |
| 3 Sekunder/tersier | Ringkasan, ensiklopedia, agregator, blog, video orang lain | wiki, "10 fakta", ulasan YouTube | Petunjuk dan peta; **tidak cukup sendirian** untuk fakta penting |

Aturan: fakta penting (tanggal, angka, penyebab, tuduhan, kutipan) wajib bertumpu pada ≥1 sumber tingkat 1–2. Video YouTube kanal lain bukan sumber fakta (hanya petunjuk). Klaim dari media sosial anonim: tidak dipakai.

## 3. Definisi "independen"
Dua sumber **independen** bila: (a) tidak saling menyalin atau menerjemahkan; (b) tidak berasal dari satu rantai kutipan (dua artikel yang merujuk satu memoar = **satu rantai**); (c) tidak satu keluarga penerbit/halaman (halaman Wikipedia dan salinannya = satu). Memoar + laporan resmi = dua. Tiga artikel yang semuanya mengutip satu wawancara = satu. Bila ragu, hitung satu dan tandai.

## 4. Konflik antar sumber (angka **dan peristiwa**)
Konflik mencakup: angka, tanggal, urutan, siapa pelaku, di mana, mengapa, bagaimana. Prosedur:
1. Catat di **tabel konflik**: butir · sumber A berkata · sumber B berkata · tingkat tiap sumber. ID butir konflik berformat `KF<nn>` (KF01, KF02, …); sebelumnya `K#`, diganti agar tidak bertabrakan dengan metrik mode K1–K8 (script-forge) dan kasus K1–K9 clipper-ultimate (perbaikan C1/A2, 2026-12-03). ID ini **internal**: tidak pernah tampil ke penonton (SKILL §11 butir 14).
2. Putuskan perlakuan, berurutan: **(a)** satu sumber tingkat 1 jelas menjadi penentu dan alasannya tertulis → pakai itu, atribusikan; **(b)** kisaran/kualitatif ("hari kesembilan atau kesepuluh"); **(c)** atribusi per sumber ("sumber A menyebut…, sumber B menyebut…") — di DOKUMENTER ini justru bahan titik perdebatan; **(d)** buang dari naskah.
3. Konflik peristiwa yang menentukan tuduhan: **jangan** memilih; (c) atau (d).
4. Jangan menjumlah/menyederhanakan diam-diam (rata-rata dua angka berbeda = fabrikasi).

## 5. Palet sensorik dan zona rekonstruksi (untuk DRAMATIS; boleh dikosongkan untuk DOKUMENTER)
- **Palet terdokumentasi:** detail indra yang dilaporkan tokoh/saksi sendiri (cahaya, bunyi, suhu, tekstur, rasa, bau) + sumber + (≥2 sumber, atau SATU SUMBER bertanda). Inilah bahan adegan.
- **Zona rekonstruksi:** daftar detail plausibel yang **tidak** dilaporkan (hujan di dedaunan di musim hujan, gelap di bawah kanopi) — bertanda **BUKAN FAKTA**, hanya lapis 1 dan 2 dramatisasi (SKILL §1.2), konsisten sepanjang naskah, tak pernah naik status.
- **Daftar terlarang:** apa pun yang akan menjadi klaim baru tentang orang (apa yang ia katakan/pikirkan/putuskan di luar catatannya).

## 6. Gerbang masuk (cek sebelum menulis)
- [ ] Tiap fakta ≥2 sumber independen atau bertanda SATU SUMBER; yang penting bertumpu pada tingkat 1–2.
- [ ] Konflik ada di tabel konflik, tiap butir punya perlakuan.
- [ ] SATU SUMBER hanya akan masuk dengan rumusan berjarak; yang tak bisa dirumuskan begitu dibuang.
- [ ] Fakta tentang video/bahan referensi hanya dari berkasnya sendiri.
- [ ] Data visual (tokoh nyata digambar): yang tak disebut sumber → BUKAN FAKTA.
- [ ] Cukup-tidaknya terhadap durasi dihitung (SKILL §3.2).
- [ ] Cek etika selesai (orang hidup, anak saat kejadian, keluarga korban, tuduhan).
- [ ] Mode DRAMATIS: palet sensorik terisi (≥6 butir bersumber) atau mode diganti.

## 7. Templat lembar fakta — `lembar-fakta-<slug>.md`

```
# Fakta: <judul>
Disusun: <tanggal> · Bahasa naskah: ID|EN · Mode: DOKUMENTER|DRAMATIS · Durasi target: <n> mnt · Kebutuhan fakta ≈ <n>
## Sumber (kode · tingkat · judul · penerbit/tanggal · URL)
| Kode | Tk | Judul | Penerbit / tanggal | URL |
## Fakta
| # | Fakta (satu klaim) | Sumber 1 | Sumber 2 | Status |
| F1 | … | KODE | KODE | 2 sumber |
| F2 | … | KODE | — | SATU SUMBER — rumusan berjarak |
| F3 | (angka/peristiwa bertentangan) | KODE | KODE | KONFLIK → KF03 |
## Fakta konteks (untuk segmen penjelas DOKUMENTER)
| # | Konteks/mekanisme | Sumber | Status |
## Tabel konflik
| KF# | Butir | Sumber A | Sumber B | Perlakuan di naskah |
## Palet sensorik (DRAMATIS)
| P# | Detail indra (dari tokoh/saksi) | Sumber | Status |
## Zona rekonstruksi (BUKAN FAKTA — lapis 1–2 saja)
## Data visual (tokoh nyata)
## Etika & label (SKILL §8)
## Perhitungan cukup (kata target ÷ ±20 = fakta minimum; tersedia: n)
```

**Mode ringan** (Shorts/segmen): hanya tabel `# | Fakta | Sumber ×2 | Status` + tabel konflik + satu baris etika.

## 8. Frasa atribusi bervariasi (agar suara lisan tidak berat)
ID: "menurut penuturannya" · "tercatat dalam laporan penyelidik" · "ia sendiri kelak menulis" · "sumber lain menyebut" · "versi yang paling sering dikutip" · "catatan resmi menyebut" · "dugaan para ahli". EN: "by her own account" · "the official report says" · "she later wrote" · "other accounts say" · "investigators concluded". Variasikan; jangan memakai frasa yang sama lebih dari 2× per 300 kata.

## 9. Catatan keterbatasan alat
Jika hanya ada akses ringkasan (bukan teks sumber), turunkan keyakinan: tandai di lembar fakta "dibaca lewat ringkasan" dan minta verifikasi manual terhadap sumber primer (memoar, film, laporan) sebelum rilis.
