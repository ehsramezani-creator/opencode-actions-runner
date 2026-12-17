# OpenCode Actions Runner

زیرساختی مستقل و عمومی برای واگذاری وظایف قابل‌انتقال OpenCode به GitHub Actions و بازگرداندن نتیجه به OpenCode. هدف، ساخت یک Workflow قابل‌استفاده مجدد است؛ نه ساخت Workflow اختصاصی برای هر پروژه یا درخواست.

## هدف نسخه اولیه (MVP)

نسخه اولیه باید فقط چرخه اصلی واگذاری و دریافت نتیجه را اثبات کند:

1. OpenCode یک Task مشخص و پشتیبانی‌شده را برای اجرای ابری انتخاب کند.
2. Task Dispatcher آن را از طریق GitHub API به Workflow عمومی ارسال کند.
3. Runner وظیفه مجاز را اجرا و یک Result ساختاریافته تولید کند.
4. فراخواننده اجرای متناظر را پیدا کند، Artifact را دریافت و Result را اعتبارسنجی کند.
5. نتیجه به OpenCode بازگردد تا درخواست اصلی را ادامه دهد.

در MVP، انتخاب وظیفه می‌تواند با فراخوانی صریح ابزار/ماژول انجام شود. تشخیص خودکار همه محدودیت‌های محلی و تصمیم‌گیری خودکار Local در برابر Cloud جزو حداقل نسخه نیست.

## معماری

زنجیره ورود درخواست در سامانه فعلی:

`ChatGPT → GitHub Issue → Windows Local Agent → OpenCode`

مسیر اجرای ابری:

`OpenCode → Task Dispatcher → GitHub API → Generic Workflow → Runner → Result Artifact → OpenCode`

OpenCode هماهنگ‌کننده اصلی باقی می‌ماند:
- **Local Execution:** وظایف وابسته به فایل‌ها، محیط یا امکانات محلی.
- **GitHub Actions:** وظایف قابل‌انتقال با ورودی مشخص و پروفایل پشتیبانی‌شده.

GitHub Actions فقط محیط اجرای جایگزین است؛ تصمیم‌گیری و تکمیل درخواست اصلی بر عهده OpenCode است.

## اجزای ضروری MVP

| جزء | مسئولیت |
|---|---|
| Task/Result Protocol | تعریف ورودی و خروجی استاندارد و قابل اعتبارسنجی |
| Generic Workflow | دریافت Task و راه‌اندازی Runner |
| Runner Executor | اجرای پروفایل‌های ثابت و مجاز و تولید Result |
| Task Dispatcher | ارسال Task و شناسایی Run متناظر |
| Result Retrieval | دریافت Artifact، اعتبارسنجی و تحویل نتیجه به OpenCode |
| اتصال صریح به OpenCode | فراهم‌کردن امکان فراخوانی Dispatcher و دریافت نتیجه |

## وضعیت فعلی مخزن

- `.github/workflows/task-runner.yml` — Workflow عمومی مبتنی بر `repository_dispatch` با event type برابر `task.requested`.
- `runner/execute.py` — اعتبارسنجی اولیه و اجرای پروفایل‌های مجاز.
- `protocol/task-schema.json` — قرارداد اولیه Task و Result.
- `README.md` و `ROADMAP.md` — راهنمای پروژه و برنامه اجرا.

Workflow با نام **Generic Task Runner** در GitHub فعال است؛ اما در آخرین بررسی، هیچ Workflow Run ثبت‌شده‌ای وجود نداشت. بنابراین اجرای واقعی و موفق هنوز اثبات نشده است.

## قابلیت اجرایی موجود

دو پروفایل ثابت فعلی:

| Profile | فرمان ثابت |
|---|---|
| `python-unittest` | `python -m unittest discover -v` |
| `python-pytest` | `python -m pytest -q` |

فرمان دلخواه از payload پذیرفته نمی‌شود. Workflow روی `ubuntu-latest` اجرا می‌شود؛ برای pytest، بسته pytest نصب می‌شود. محدودیت Job برابر ۱۵ دقیقه و timeout اجرای تست ۱۰ دقیقه است.

## نمونه Task

رویداد مورد انتظار، `repository_dispatch` با نوع `task.requested` است:

```json
{
  "event_type": "task.requested",
  "client_payload": {
    "task_id": "prime-tests-001",
    "source_repository": "OWNER/PUBLIC-REPOSITORY",
    "source_ref": "main",
    "profile": "python-unittest",
    "working_directory": "."
  }
}
```

فیلدها باید با قرارداد `protocol/task-schema.json` سازگار باشند. هم‌ترازی کامل Schema و اعتبارسنجی Python هنوز از کارهای ضروری پیش از اتکا به Runner است.

## حداقل الزامات امنیتی MVP

- اجرای فقط مخازن و refهای مورد اعتماد، با allowlist یا کنترل معادل.
- اعتبارسنجی سخت‌گیرانه ورودی و رد فیلدهای ناشناخته.
- اجرای پروفایل‌های ثابت؛ اجرای فرمان دلخواه ممنوع.
- حداقل مجوزهای GitHub و عدم افشای Token/Secret به کد اجراشده.
- تولید Result ساختاریافته برای موفقیت، شکست و timeout، با حفظ شناسه Task.
- تطبیق قطعی Task و Workflow Run؛ عدم پذیرش Artifact متعلق به اجرای دیگر.
- عدم اعطای دسترسی نوشتن به مخزن اصلی.

کد مخزن منبع روی Runner اجرا می‌شود؛ عمومی بودن مخزن به معنی قابل اعتماد بودن آن نیست.

## چیزهایی که برای MVP لازم نیست

موارد زیر به نسخه تکمیلی موکول می‌شوند:
- تشخیص خودکار همه محدودیت‌های OpenCode و انتخاب خودکار Local/Cloud.
- انتقال workspace یا فایل‌های محلی دلخواه.
- پشتیبانی از زبان‌ها و پروفایل‌های متعدد فراتر از نیاز آزمایش اولیه.
- اجرای فرمان دلخواه.
- اجرای هم‌زمان پیچیده، صف پیشرفته و retryهای گسترده.
- ساخت Pull Request یا تغییر مستقیم مخزن اصلی.

وظایف وابسته به فایل محلی، سخت‌افزار، دسکتاپ یا نرم‌افزار نصب‌شده محلی ممکن است از Runner ابری قابل انجام نباشند.

## آزمون پذیرش MVP

سناریوی نخست، اجرای تست‌های برنامه اعداد اول است؛ با همان Workflow عمومی و بدون ساخت Workflow اختصاصی برای آن برنامه.

MVP زمانی پذیرفته می‌شود که یک اجرای واقعی این چرخه را اثبات کند:
1. ارسال Task معتبر.
2. اجرای تست در GitHub Actions.
3. پیگیری و شناسایی Run متناظر.
4. دریافت Artifact همان Run و اعتبارسنجی Result.
5. بازگرداندن نتیجه به OpenCode و ادامه درخواست اصلی.

اجرای موفق Workflow به‌تنهایی کافی نیست؛ اتصال ارسال، بازیابی نتیجه و ادامه کار در OpenCode نیز باید آزموده شود.

## نقشه راه

جزئیات مراحل، معیارهای پذیرش و قابلیت‌های تکمیلی در [ROADMAP.md](ROADMAP.md) آمده است.
