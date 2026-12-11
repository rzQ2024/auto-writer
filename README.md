# الكاتب الآلي | Auto Writer

**العربية** | [English](#english)

وسيط صغير بملف بايثون واحد. تعطيه أمراً بالعربية أو الإنجليزية، فيقرر هل المطلوب تعبئة نموذج على موقع أم في برنامج على الحاسوب، ثم يستدعي الأداة المناسبة لقراءة الشاشة وتعبئة الفراغات:

| نوع الأمر | الأداة المستدعاة | النظام |
|---|---|---|
| فيه رابط أو كلمات مثل: موقع، نموذج، استمارة | [autofill](https://github.com/jayzuccarelli/autofill) | ماك ولينكس (ويندوز غير مختبر عندهم) |
| أي أمر آخر (برنامج على الحاسوب) | [Windows-Use](https://github.com/Jeomon/Windows-Use) | ويندوز |

> **القاعدة الثابتة:** الكاتب الآلي لا يضغط إرسال أو حفظ أو تأكيد أو دفع أبداً، ولا يكتب كلمات مرور. أنت تراجع ثم ترسل بنفسك.

## التثبيت

```bash
git clone https://github.com/rzQ2024/auto-writer.git
cd auto-writer

# مسار الويب (ماك/لينكس)
curl -fsSL https://raw.githubusercontent.com/jayzuccarelli/autofill/main/install.sh | bash

# مسار سطح المكتب (ويندوز)
pip install windows-use
set ANTHROPIC_API_KEY=مفتاحك
```

يكفي تثبيت المسار الذي تحتاجه.

## الاستخدام

```bash
python auto_writer.py "عبّي النموذج في https://example.com/register"
python auto_writer.py "افتح برنامج الجرد وعبّي حقل الاسم بـ أحمد"
python auto_writer.py --tool desktop "املأ الحقول الفارغة في النافذة المفتوحة"
python auto_writer.py --profile profile.md "عبّي الفراغات"
python auto_writer.py --dry-run "عبّي الاستمارة في الموقع"   # يعرض المسار المختار دون تنفيذ
python auto_writer.py                                        # وضع تفاعلي
```

ملف `profile.md` نص عادي ببياناتك (الاسم، البريد، ...). لا ترفعه إلى GitHub، فهو في `.gitignore`.

## الاختبار

```bash
python -m unittest discover tests
```

## الخصوصية والأمان

- الأداتان تتحكمان بحاسوبك وتُرسلان ما تراه إلى مزود النموذج الذي تختاره. راجع سياسته قبل استخدام بيانات حساسة.
- لا تضع مفاتيح API داخل الملفات. استخدم متغيرات البيئة.
- جرّبه أولاً على نموذج تجريبي قبل نماذج مهمة.

## شكر

يعتمد على عمل [jayzuccarelli/autofill](https://github.com/jayzuccarelli/autofill) و[Jeomon/Windows-Use](https://github.com/Jeomon/Windows-Use)، وكلاهما برخصة MIT. هذا المشروع غير تابع لهما.

---

## English

A single-file Python router. Give it a command in Arabic or English and it decides whether the job is a web form or a desktop app, then calls the right open-source screen-reading agent to fill in the blanks:

- **Web form** (a URL, or words like "website", "form") → [autofill](https://github.com/jayzuccarelli/autofill) (macOS/Linux)
- **Anything else** (desktop app) → [Windows-Use](https://github.com/Jeomon/Windows-Use) (Windows)

**Hard rule:** it never clicks Submit, Save, Confirm or Pay and never types passwords. You review, then submit yourself.

```bash
python auto_writer.py "fill the form at https://example.com/register"
python auto_writer.py --tool desktop "fill the empty fields in the open window"
python auto_writer.py --dry-run "fill the form on the website"   # print the chosen route only
python -m unittest discover tests
```

Install only the tool for the route you need (see the Arabic section above). Both underlying tools control your computer and send what they see to the LLM provider you configure, so review that provider's data policy before using sensitive data.

Built on [autofill](https://github.com/jayzuccarelli/autofill) and [Windows-Use](https://github.com/Jeomon/Windows-Use) (both MIT). Not affiliated with either.

## License

MIT
