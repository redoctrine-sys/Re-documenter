# Gaya peta-data

Rasa: ruang redaksi data malam hari. Gelap, tenang, satu warna yang berteriak.

| Unsur | Nilai bawaan |
|---|---|
| Latar | #0d1015 |
| Aksen (lingkaran, sorot, garis grafik) | #e0313b |
| Aksen 2 (rute, stabilo) | #f2c14e |
| Laut (satelit) | #0a1724 |
| Teks | putih #e9edf2, sans tebal, bayangan lembut |
| Grain / vinyet | 0,035 / 0,55 |

**Peta.** `satelit`: laut gelap, daratan hijau-cokelat ber-hillshade (cahaya dari barat laut), bisa dimiringkan. `atlas`: laut pucat, daratan krem, garis pantai tinta — cocok untuk sejarah. Relief dihitung dari noise; untuk master, bentuk daratan dari GeoJSON nyata, relief tetap prosedural (dekoratif, bukan data elevasi — jangan dipakai untuk klaim ketinggian).

**Lingkaran sorot.** Putus-putus merah berpendar, tergambar melingkar 0→100%, garis putus berjalan pelan. Angka di dalam/ dekat lingkaran menghitung naik lalu berhenti tepat di nilai naskah.

**Tag & sumber.** Tag lembaga = kotak kecil terang di dekat titik. Label sumber kecil di kiri bawah, selalu ada untuk angka/grafik.

**Gerak kamera.** Ken Burns pelan (bawaan zoom 1,0→1,12 per adegan peta). Tidak ada goyang, tidak ada transisi kilat.

**Tipografi.** Satu keluarga sans (disarankan Inter, OFL) untuk semua; angka besar memakai bobot paling tebal.
