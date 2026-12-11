# Kontrak plan.json (explainer-kode v1.0)

`plan.json` milik story-and-shots (blok explainer-kode), dibaca `align.py` lalu `render.py`. Koordinat selalu relatif layar 0–1 kecuali disebut px. Ukuran px ditulis untuk 1920×1080 dan diskalakan otomatis (preview, 9:16).

## Akar

```json
{
  "versi": "1.0",
  "meta": {
    "judul": "…", "gaya": "peta-data | case-file", "format": "16:9 | 9:16", "fps": 30,
    "palet": {"aksen": "#e0313b"},
    "audio": {"vo": "vo-rakit.wav", "bed": "bed.wav", "bed_db": -22, "lufs": -16}
  },
  "adegan": [ … ]
}
```

- `meta.palet` opsional, menimpa kunci palet gaya (`latar`, `kertas`, `tinta`, `aksen`, `aksen2`, `laut`, `teks`, …).
- `meta.audio.vo` diisi `align.py`. `bed` opsional (dari pencipta-bgm-sfx, lisensi bebas). `bed_db` = penurunan bed relatif, `lufs` = target integrated.

## Kunci bersama setiap adegan

| Kunci | Wajib | Isi |
|---|---|---|
| `id` | ya | unik, mis. `s03` |
| `tipe` | ya | salah satu katalog SKILL §4, sesuai keluarga gaya |
| `durasi` | ya | detik; ditulis ulang `align.py` |
| `baris` | untuk mode manifest | daftar ID baris naskah, mis. `["S04","S05"]`; satu ID hanya untuk satu adegan |
| `napas` | tidak | detik tanpa narasi yang dianggarkan (ditambahkan ke durasi) |
| `narasi` | untuk mode `--vo` | teks narasi adegan (dasar bagi proporsional) |
| `durasi_asal` | diisi align | `vo-manifest` (master) atau `proporsional-kata` (draf) |
| `sumber` | wajib untuk angka/grafik | ditampilkan di layar |
| `warna` | tidak | timpa palet per adegan |

## Objek peta (`peta`)

| Kunci | Isi |
|---|---|
| `geojson` | path GeoJSON domain publik (Natural Earth dsb.) — wajib untuk master |
| `bbox` | `[lon_min, lat_min, lon_max, lat_max]` jendela peta |
| `tampilan` | `satelit` (bawaan) atau `atlas` |
| `miring` | `true` = kemiringan 3D ringan |
| `uji_gaya` | `true` = daratan prosedural, hanya untuk G-GAYA; lint master menolak |
| `seed` | untuk daratan prosedural |

## Per tipe

- `judul_bab`: `nomor`, `judul`.
- `peta_sorot`: `peta`, `fokus [x,y]` (titik tengah kamera), `zoom [awal, akhir]` (bawaan [1.0, 1.12]), `titik [x,y]`, `radius` (px), `angka {nilai, awalan, akhiran, desimal, hitung, ukuran}`, `label` (tag), `sumber`, `redup`.
- `peta_rute`: `peta`, `titik [{xy, nama}]` (≥2), `tekuk` (lengkung, bawaan 0.2), `sumber` bila rute adalah data.
- `angka_besar`: `atas`, `angka {…}`, `bawah`, `sumber`.
- `grafik_garis`: `judul`, `data [[label_x, nilai], …]`, `y_min`, `y_max`, `awalan`, `akhiran`, `desimal`, `sumber`.
- `kutipan_sorot`: `teks`, `sorot ["kata", …]`, `atribusi` (wajib untuk kutipan orang/lembaga).
- `foto_belah`: `foto [{path, keterangan, kredit}]` ×2; tanpa `path` tampil placeholder (tidak boleh di master).
- `berkas_judul`: `judul`, `sub`, `nomor_berkas`, `stempel`, `stempel_detik`, `fig {nomor, judul}`.
- `potongan_objek`: `objek {bentuk | path, lebar, rasio, ikut_arah, ikut_arah_faktor}`, `dari [x,y]`, `ke [x,y]`, `tekuk` (bawaan -0.12), `jejak` (garis putus-putus, bawaan true), `awan [{xy, lebar}]`, `hujan`, `fig`, `seed`.
- `papan_bukti`: `bukti [{xy, label, path, rot}]`, `sambung [[i,j], …]` (bawaan berurutan), `fig`.
- `angka_tebusan`: `teks`, `bawah`, `cps` (karakter per detik), `seed`.
- `kartu_fig`: `nomor`, `judul`, `isi`, `cps`, `rot`.

## Aturan align

- Mode manifest: durasi adegan = Σ(`durasi_dtk` + jeda sesudah terukur, atau rancang bila belum terukur) untuk semua `baris`-nya + `napas`. Satu ID hanya boleh dipakai satu adegan (galat bila ganda). Unit manifest yang tidak dipetakan dilaporkan sebagai PERINGATAN — untuk master harus nol.
- Mode `--vo`: durasi total berkas dibagi proporsional jumlah kata `narasi`; adegan tanpa narasi memakai `napas` atau durasinya sendiri.
- Hasil di `plan.aligned.json`; plan asli tidak ditimpa.
