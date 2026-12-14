---
name: kidsbook-planner
description: >-
  Optional skill for planning diverse children's activity workbooks, storybooks,
  and comic storybooks with unrestricted custom palettes, chrome, and clear
  pedagogical page layouts.
---

# Skill Perencanaan Konsep & Ragam Layout Buku Anak

> **Catatan Opsional**: Panduan merancang struktur buku agar kaya variasi dan tidak monoton. Aturan bahasa, jadwal, atau pelabelan produk mengikuti prompt pengguna.

## 1. Pilihan Mode Buku
1. `focus_writing` — Pra-menulis, tracing huruf/angka/kata (`18–24` hal).
2. `focus_reading` — Phonics / suku kata / sight words / mencocokkan kata (`18–24` hal).
3. `focus_math` — Counting, visual `+/-`, pola urutan, mencocokkan jumlah (`18–24` hal).
4. `focus_coloring` — Line-art tebal bersih + kata putus-putus untuk ditebalkan (`18–24` hal).
5. `themed_bundle` — Buku aktivitas terpadu 1 tema (campuran coloring, tracing, counting, matching, maze — `18–22` hal).
6. `storybook` — Buku cerita bergambar konsisten memakai `character_sheet.png` (`10–16` hal).
7. `comic_storybook` — Buku cerita panel komik + balon kata singkat memakai `comic_page` (`10–14` hal).

---

## 2. Kebebasan Gaya & Anti-Monotoni
- **Orientasi & Kertas (`A4`)**: Pilih `"portrait"` atau `"landscape"` pada `"paper": "A4"` sesuai kebutuhan visual (`comic_storybook` umumnya lega di `landscape`, `storybook`/`coloring` luwes di keduanya).
- **Palet, Chrome, & Art Style Bebas Tanpa Preset Kaku**: Bebas meracik palet hex (`page_bg`, `cover_bg`, `accent`, `accent2`, `card_bg`, `card_border`, `title`, `body`), styling `chrome` (`frame`, `header_style`, `page_badge`, `bg_pattern`, `bg_image`), dan gaya ilustrasi apa pun (watercolor, flat kawaii, gouache, crayon, papercut, vintage storybook, dll.) tanpa mengunci jumlah gaya terbatas.
- **Variasi Struktur Halaman**: Campur tipe aktivitas (`odd_one_out`, `dot_to_dot`, `word_search_kids`, `cut_and_paste`, `maze`, `matching_lines`, `counting`, `math_ops`, `reading_phonics`, `tracing_grid`, `story_page` `"full_scene"|"alternating"|"split"`, `comic_page`, dan blok `freeform`) sambil **menjaga kejelasan instruksi** (1 judul singkat, 1 instruksi jelas agar orang tua & anak tidak bingung, jarak lega, nol tabrakan elemen).
- **Konsistensi Bahasa**: Pertahankan 1 bahasa konsisten per buku (`"lang": "id"` atau `"en"`, kecuali buku kosakata dwibahasa yang disengaja).
