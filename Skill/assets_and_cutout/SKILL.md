---
name: kidsbook-assets-and-cutout
description: >-
  Optional skill for preparing clean RGBA PNG sticker cutouts, bold B&W
  coloring pages, and character-consistent storybook scenes via slice_cutouts.py.
---

# Skill Aset Ilustrasi & Cutout (`slice_cutouts.py`)

> **Catatan Opsional**: Selalu pertahankan aset ilustrasi berwarna sebagai **RGBA Cutout PNG transparan** (jangan pernah vector-trace `potracer` ilustrasi penuh warna/detail!) dan daftarkan lewat `slice_cutouts.py` agar `assets_manifest.json` menyimpan rasio aspek eksak.

## 1. Strategi Workbook (`writing`, `reading`, `math`, `coloring`, `themed_bundle`)
1. Buat **`work/style_ref.png`** terlebih dahulu sebagai jangkar gaya visual agar Cover Hero & semua paket stiker seragam.
2. **Cover Hero**: Generate 1 ilustrasi di latar putih polos `#FFFFFF` $\rightarrow$ ekstrak:
   `python3 scripts/slice_cutouts.py work/raw_cover.png --mode single --names "cover_hero" --out-dir work/cutouts --manifest work/assets_manifest.json`
3. **Sticker Pack (`2×2`, `3×2`, atau `3×3` di `#FFFFFF` polos, tanpa shadow lantai, tanpa teks)**:
   `python3 scripts/slice_cutouts.py work/pack_1.png --mode islands --names "..." --make-shadows --out-dir work/cutouts --manifest work/assets_manifest.json`
   *(Atau `--mode grid --cols 3 --rows 2` bila tersusun rapat baris-kolom.)*
4. **Halaman Mewarnai (`--coloring`)**: Prompt garis hitam tebal `#000000` tertutup di atas `#FFFFFF` polos tanpa shading abu/arsir/teks, lalu potong dengan `--coloring`:
   `python3 scripts/slice_cutouts.py work/coloring_pack.png --mode grid --cols 2 --rows 2 --coloring --names "..." --out-dir work/cutouts --manifest work/assets_manifest.json`

---

## 2. Strategi Storybook & Komik (`character_sheet.png`)
1. Generate **`work/character_sheet.png`** (referensi pose/warna/pakaian karakter utama di latar putih bersih).
2. Lampirkan `work/character_sheet.png` saat me-generate `work/scene_cover.png` dan seluruh adegan/panel (`work/scene_01.png`...) — **wajib nol teks & nol balon kata di dalam gambar AI**, rasio menyesuaikan frame halaman (`4:3` untuk `split` / panel komik, atau sesuai orientasi `full_scene`).
3. Daftarkan setiap scene aman ke manifest (auto-cap `1600 px` tanpa membuang latar langit):
   `python3 scripts/slice_cutouts.py work/scene_01.png --mode scene --names "scene_01" --out-dir work/cutouts --manifest work/assets_manifest.json`

## 3. Verifikasi Cutout
Pastikan di `work/assets_manifest.json` semua aset memiliki dimensi memadai (`>= 180px` ikon/stiker, `>= 700px` scene/coloring) dan tidak ada dua objek yang menempel jadi satu saat di-slice.
