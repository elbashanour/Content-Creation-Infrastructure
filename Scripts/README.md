# Scripts: الفكرة والبحث وكتابة السكريبت

المرحلة الأولى من أي فيديو: تجيب المعلومة الصح، وتحوّلها لسكريبت مكتوب بالعامية أو بالفصحى حسب جمهورك.

## الأدوات المستخدمة هنا

| الأداة | الوظيفة في هذا المجلد |
|---|---|
| Ollama (MIT) | النموذج اللي بيكتب الأفكار والمخطط والسكريبت، شغال على جهازك |
| Trafilatura (Apache-2.0) | بيسحب نص المقالة من اللينك وينضّفه |
| MarkItDown (MIT) | بيحوّل PDF و Word لـ Markdown |
| LanguageTool (LGPL-2.1) | تدقيق إملائي ونحوي (اختياري) |

## التثبيت

من **جذر المستودع** (مش من جوه المجلد ده)، لأن الأوامر كلها بتكتب في `data/`:

```bash
python -m venv .venv
```

```powershell
.venv\Scripts\Activate.ps1          # ويندوز PowerShell
```

```bash
source .venv/bin/activate           # لينكس / ماك / Git Bash
pip install -r Scripts/requirements.txt
ollama pull qwen2.5:7b
```

## الترتيب

من جذر المستودع:

```bash
python Scripts/01_collect_sources.py --urls "https://example.org/article" --out data/research
python Scripts/02_idea_and_outline.py --notes data/research --topic "موضوع الفيديو" --seconds 60 --out data/outline.md
python Scripts/03_write_script.py --outline data/outline.md --seconds 60 --out data/script.txt
python Scripts/04_check_script.py --file data/script.txt
```

1. `01_collect_sources.py` يجمع النصوص من اللينكات والملفات في `data/research/`.
2. `02_idea_and_outline.py` يقرأ النصوص ويكتب مخطط (مقدمة، نقاط، خاتمة).
3. `03_write_script.py` يحوّل المخطط لسكريبت كامل بطول محدد بالثواني.
4. `04_check_script.py` يدقق السكريبت قبل التسجيل (اختياري، محتاج LanguageTool شغال على `127.0.0.1:8010`).

أو كله مرة واحدة: `python pipeline.py --urls "..." --topic "..."` من جذر المستودع.

## ملاحظة على النماذج

`qwen2.5:7b` كويس للعربي. لو جهازك بطيء، استخدم `qwen2.5:3b`. غيّر النموذج من `.env` من غير ما تعدّل الكود.
