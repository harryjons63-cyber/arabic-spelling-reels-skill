# Visual Styles & HyperFrames 0.9.33 Contract

## 1. HyperFrames `0.9.33` Sub-Composition Contract (Zero Lint Errors)

### Root `index.html`
- Load GSAP once in `<head>`:
  `<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>`
- Define local `@font-face` rules (`Amiri Bold`, `IBM Plex Sans Arabic Regular/Medium/Bold`) relative to `index.html` (`assets/fonts/...`).
- Root wrapper:
  `<div id="root" data-composition-id="epNN_<slug>" data-start="0" data-duration="<TOTAL_SEC>" data-width="1080" data-height="1920">`
- Mount each scene:
  ```html
  <div id="s1_hook" class="clip scene-host"
       data-composition-id="s1_hook"
       data-composition-src="compositions/s1_hook.html"
       data-start="0" data-duration="7.65"
       data-track-index="1" data-track-kind="graphics"
       data-width="1080" data-height="1920"></div>
  ```
- Register the root progress-bar timeline:
  `window.__timelines["epNN_<slug>"] = tl; tl.seek(0);`
- Audio tracks:
  - `data-track-index="2"`: Voiceover (`data-volume="1.0"`)
  - `data-track-index="3"`: Subtle ambient BGM (`data-volume="0.12–0.16"`, `data-fade-in="1.0"`, `data-fade-out="1.8"`)
  - `data-track-index="4"`: Sample-locked real physical foley SFX (`data-volume="0.40–0.52"`)

### Scene Files (`compositions/sN_*.html`)
- Wrap each scene in `<template id="sN_...">...</template>`.
- Use `<div id="root" data-composition-id="sN_..." data-width="1080" data-height="1920">` and style it with `#root { ... }` (never style the sub-composition root with a class, or `hyperframes lint` fails with `subcomposition_root_styled_by_class`).
- All image/icon paths inside `<template>` are relative to `index.html` (`assets/icons/...`).
- Register the scene GSAP timeline: `window.__timelines["sN_..."] = tl;`.
- Prefix element IDs per scene (`#s1-...`, `#s2-...`) so GSAP selectors never collide.

---

## 2. Proven Visual Style Presets

### Style A: Emerald Infographic Editorial
- **Ground:** Mint-offwhite `#F6F9F8` + subtle `54px` architectural grid (`rgba(19, 38, 41, 0.04)`).
- **Dark Contrast / Banners:** Deep pine-slate `#132629` + subtle gold grid (`rgba(200, 158, 67, 0.06)`).
- **Correct:** Emerald `#1B6B4F`
- **Highlight:** Warm Gold `#C89E43`
- **Error:** Muted Terracotta `#C0524D` (pair with `✕` badge; never slash across sacred words).
- **Best for:** Multi-case maps, split comparisons, and episodes featuring custom infographic icons.

### Style B: Ink Press
- **Ground:** Warm paper `#F2EEE6` with thin archival frame (`rgba(19, 17, 15, 0.16)`).
- **Primary Ink:** Charcoal `#13110F`
- **Accent:** Brass amber `#AE6700`
- **Error:** Editorial crimson `#B8292F`
- **Best for:** Classical lexicon deep-dives and single-rule spelling lessons.

### Style C: Editorial Collage / Flat UI
- **Ground:** Alternating cream `#EFEDE4` and deep charcoal `#1A1918` with crimson `#C8001E` highlights.
- **Best for:** Fast-paced myth-busting and chat-message correction reels.

---

## 3. Arabic Typography & Quality Checkpoints

- **Diacritic Clearance:** Leave `margin-bottom: 40px–54px` on kickers/chips above `Amiri Bold` (`84–112px`) so stacked Arabic diacritics never collide.
- **Mobile Legibility:** Headlines `80–112px`, primary cards `46–76px`, auxiliary/reference labels `>= 32px`.
- **Safe Areas:** Keep content `>= 96px` from top and `>= 148px` from bottom (above the centered watermark at `bottom: 72px–86px`, `opacity: 0.35`).
- **Outro Hold:** Hold the closing creator badge steadily for `>= 1.5s`.
- **Foley SFX:** Use only real-world physical sounds (`page_turn`, `card_settle`, `key_tap`, `shutter`, `stamp`) — never game-like UI bloops.
