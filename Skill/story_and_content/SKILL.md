---
name: kidsbook-story-and-content
description: >-
  Optional skill for writing typo-free children's workbook exercises,
  monoline/outline tracing sequences, picture storybooks, and concise comic
  storybook spreads.
---

# Skill Penulisan Konten, Pedagogi, & Zero-Typo

> **Catatan Opsional**: Panduan menjaga konten edukatif, lembut untuk anak, progresif, dan bebas typo.

## 1. Prinsip Konten & Zero-Typo
- **Instruksi Hangat & Singkat**: Gunakan kalimat ajakan sederhana yang mudah dipahami anak & orang tua (*"Ayo tebalkan garis putus-putus ini pelan-pelan!"*, *"Count the objects and circle the matching number!"*).
- **Audit Ejaan Ketat**: Periksa seluruh kata di `work/book_config.json` (EYD/KBBI untuk `id`, US/UK konsisten untuk `en`), pastikan 0 teks placeholder (`Lorem`, `Item 1`) tersisa.

---

## 2. Panduan Teknis Per Jenis Buku
- **`focus_writing`**: Utamakan `"trace_style": "single_line"` (~70%, garis titik tengah tunggal `monoline_font.py` yang fungsional untuk alur tulis asli) dipadu variasi `"outline"` (~30%, huruf gelembung putus-putus untuk huruf besar/mewarnai), serta gunakan `tracing_lines` $\rightarrow$ `tracing_letters`/`numbers`/`words` $\rightarrow$ `tracing_grid`.
- **`focus_reading`**: Mulai dari huruf dasar / phonics $\rightarrow$ `reading_phonics` (`syllable_cards` lalu `pick_word`) $\rightarrow$ `matching_lines` (`word_to_image`).
- **`focus_math`**: Mulai dari `counting` (`1–10` dengan 3 pilihan unik) $\rightarrow$ `math_ops` (`+`/`-` visual) $\rightarrow$ `pattern_sequence` & `matching_lines` (`count_to_number`).
- **`focus_coloring`**: 1 objek/adegan garis hitam tebal terbuka lebar per halaman + `word_label` putus-putus besar di bawah.
- **`storybook`**: Alur cerita positif & hangat (Setup $\rightarrow$ Tantangan ringan & usaha $\rightarrow$ Resolusi baik), **maksimal 2–3 kalimat pendek (`18–35` kata) per halaman** agar nyaman dibacakan.
- **`comic_storybook` (`comic_page`)**: Hindari dinding teks! Maksimal **1 kalimat `narration` (`6–14` kata)** per halaman, **2–3 panel lega per halaman**, **0 teks bawaan di dalam gambar ilustrasi panel**, dan maksimal **1–2 balon kata (`3–7` kata)** per panel di area yang tidak menutupi wajah tokoh.
