# Illustration, Sticker Pack & Cutout Pipeline Skill (`slice_cutouts.py`)

> **NEVER vector-trace (`potracer`) full-color or detailed preschool illustrations!**
> Always keep crisp **transparent RGBA Cutout PNGs** (or cleaned crisp white-background line-art for coloring pages), and let `slice_cutouts.py` record exact `width`, `height`, and `aspect_ratio` in `work/assets_manifest.json` so `build_ebook.py` NEVER stretches any artwork.

---

## 1. Two Image Strategies (Keep Total Image-Gen Calls Efficient & Within Timeout!)

### Strategy A — Workbooks (`writing`, `reading`, `math`, `coloring`, `themed_bundle`): `style_ref.png` + Sticker Pack Grids!
0. **Mandatory Visual Style Reference (`AUTO MESIN`)**: Before generating the Cover & Sticker Packs in `AUTO MESIN`, **first generate `work/style_ref.png`** (a crisp visual style anchor showing your target illustration aesthetic, color harmony, line quality, and character mood), visually inspect it, and **attach `work/style_ref.png`** when generating the Cover Hero and Sticker Packs (~80–90% style coherence across the whole book!).
1. Generate **1 Clean Cover Hero Illustration** on pure white background `#FFFFFF` (for the Cover center showcase) -> extract via:
   `python3 scripts/slice_cutouts.py work/raw_cover.png --mode single --names "cover_hero" --out-dir work/cutouts --manifest work/assets_manifest.json`
2. Generate **1–3 Sticker Pack Sheets** (`2x2`, `3x2`, or `3x3` separated objects on **pure flat `#FFFFFF` background**, NO overlapping objects, NO drop shadows on the floor, NO text labels inside the image!):
   - Extract ALL cutouts + automatic silhouette shadows in 1 second:
     ```bash
     python3 scripts/slice_cutouts.py work/pack_1.png --mode islands --names "apel,pisang,jeruk,anggur,semangka,nanas" --make-shadows --out-dir work/cutouts --manifest work/assets_manifest.json
     ```
   - *(Tip: Use `--mode grid --cols 3 --rows 2` if objects are arranged in strict rows/columns cleanly, or `--mode islands` when well-separated on `#FFFFFF`! Always inspect `work/cutouts/` or check the logged count `[ok] Extracted N asset(s)` matches your `--names` count!)*
3. **Coloring Illustrations (`coloring` / `focus_coloring`)**:
   - Prompt image-gen strictly for: **`bold thick pure black #000000 closed outlines on pure solid white #FFFFFF background, toddler coloring book page style, large open unshaded white areas, NO gray shading, NO hatching, NO text`**.
   - Can generate `2x2` grids of 4 distinct coloring illustrations per call (or single crisp sheets for detailed scenes) and pass **`--coloring`**:
     ```bash
     python3 scripts/slice_cutouts.py work/coloring_pack_1.png --mode grid --cols 2 --rows 2 --coloring --names "col_gajah,col_jerapah,col_singa,col_kura" --out-dir work/cutouts --manifest work/assets_manifest.json
     ```

### Strategy B — Storybooks (`storybook` / Jumat): Mandatory `Character Sheet` Visual Anchor!
To guarantee the main character NEVER morphs face, hair, hijab, or outfit across pages:
1. First generate **`work/character_sheet.png`**: clean character turnaround/pose reference showing clear colors, outfit, and expression on plain white background.
2. For Cover (`work/scene_cover.png`) and EVERY story page (`work/scene_01.png` ... `work/scene_10.png`):
   - **MUST attach `work/character_sheet.png` as visual reference input** to the image-gen tool!
   - Prompt constraints:
     - **ZERO text, ZERO speech bubbles, ZERO page numbers inside the image!**
     - Same consistent art style (e.g., *Warm Gouache & Colored Pencil Storybook Illustration*) and exact character appearance from `character_sheet.png`.
     - Landscape/4:3 proportion (`4:3` fits our top 65% `story_page` frame cleanly!).
   - **MUST use `scripts/slice_cutouts.py --mode scene`** to cap oversized pixels (`max 1600px`) cleanly and update `work/assets_manifest.json` in 1 safe command without stripping painted sky/backgrounds:
     ```bash
     python3 scripts/slice_cutouts.py work/scene_01.png --mode scene --names "scene_01" --out-dir work/cutouts --manifest work/assets_manifest.json
     ```
   - **NEVER write ad-hoc `work/*.py` helper scripts or inline `python3 -c` to resize or register scenes!** Always inspect each scene visually with `read_file` to ensure 0 text inside the image.

---

## 2. Visual Verification of Cutouts
- After running `slice_cutouts.py`, confirm every named asset in `work/assets_manifest.json` has `width >= 180` and `height >= 180` (for full coloring pages/scenes, aim `>= 700px`), and spot-check cutouts visually so no sticker accidentally merged two adjacent objects or kept clipped edges!
