# مهارة إنتاج ريلز أخطاء الكتابة العربية (`arabic-spelling-reels`)

مهارة مفتوحة المصدر لوكلاء الذكاء الاصطناعي (**Antigravity / Claude Code / Cursor**) لإنتاج فيديوهات تعليمية عمودية (`1080×1920` — `9:16`) باللغة العربية الفصحى، مع **تزامن صوتي-بصري على مستوى الكلمة (Whisper)**، وتوثيق مرجعي صارم، وتصدير عالي الجودة عبر **HyperFrames**.

> **إعداد وتطوير:** محمد البصراوي (**`@mohammed94albasrawi`**)

---

## المميزات الرئيسية

- **توثيق لغوي صارم قبل الإنتاج:** قاعدة بيانات موثّقة (`errors.json`) لمنع تكرار الحلقات ومنع اختلاق أي قاعدة أو إحصائية.
- **مسودة قبل الرندر:** يعرض الوكيل خطة المشاهد والنص والمراجع أولاً قبل توليد الصوت أو الفيديو.
- **صوت طبيعي `1.0×` بلا تسريع وتحت 60 ثانية:** قصّ الفراغات الصامتة الزائدة فقط مع الحفاظ على سرعة النطق الطبيعية `100%`.
- **تزامن دقيق بالمللي ثانية:** سكربت جاهز (`scripts/generate_vo_and_sync.py`) يولّد الصوت عبر Gemini TTS ويستخرج توقيت كل كلمة عبر `faster-whisper` لربط حركات GSAP والمؤثرات الصوتية بنطق الكلمات حرفياً.
- **ضوابط الخط العربي والحساسية الثقافية:** قواعد جاهزة لتباعد الحركات والتشكيل في خط `Amiri Bold`، ومنع الشطب فوق لفظ الجلالة، وفحص اللقطات البصرية قبل التصدير النهائي.
- **3 أساليب بصرية جاهزة:**
  1. **Emerald Infographic Editorial** (البطاقة التوضيحية الزمردية)
  2. **Ink Press** (أسلوب الحبر والورق التوثيقي)
  3. **Editorial Collage / Flat UI**

---

## طريقة التثبيت

### في Google Antigravity
انسخ هذا المجلد إلى مجلد المهارات العالمي:
```bash
# Windows (PowerShell)
Copy-Item -Recurse . "$env:USERPROFILE\.gemini\config\skills\arabic-spelling-reels"

# macOS / Linux
cp -r . ~/.gemini/config/skills/arabic-spelling-reels
```

### في Claude Code / Cursor
انسخ المجلد إلى:
- `~/.claude/skills/arabic-spelling-reels` (لـ Claude Code)
- أو `.agents/skills/arabic-spelling-reels` داخل مشروعك.

---

## المتطلبات

- **Node.js** + **HyperFrames** (`npm i -g hyperframes`)
- **Python 3.10+** و **`ffmpeg`**
- مفتاح **`GEMINI_API_KEY`** في متغيرات البيئة (لتوليد الصوت)
- *(اختياري — موصى به للتزامن الدقيق)*:
  ```bash
  pip install faster-whisper numpy
  ```

---

## الاستخدام السريع

افتح محادثة جديدة واكتب للوكيل:
> «استخدم مهارة `arabic-spelling-reels` لنبدأ الحلقة الأولى عن الفرق بين الضاد والظاء»

---

## English Overview

**`arabic-spelling-reels`** is an open-source AI agent skill for producing RTL Arabic educational vertical videos (`1080×1920`, `9:16`, `< 60s`) for YouTube Shorts, Instagram Reels, and TikTok using **HyperFrames**, **Gemini TTS (`1.0×` natural narration)**, **Whisper word-level audio-visual sync**, and verified Arabic linguistic references.

### What's Included
- `SKILL.md` — Complete end-to-end production workflow and editorial guardrails.
- `references/visual-styles.md` — HyperFrames `0.9.33` sub-composition contract (zero lint errors), Arabic diacritic clearance rules, and 3 curated visual palettes.
- `scripts/generate_vo_and_sync.py` — Single-call Gemini TTS generator, natural `1.0×` dead-silence trimmer, loudness normalizer (`-16 LUFS`), and `faster-whisper` word-timestamp extractor (with zero-dependency RMS fallback).

### License
MIT © Mohammed Al-Basrawi (`@mohammed94albasrawi`)
