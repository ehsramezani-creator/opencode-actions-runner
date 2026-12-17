# OpenCode Actions Runner

زیرساختی مستقل و عمومی برای واگذاری وظایف قابل‌انتقال OpenCode به GitHub Actions و بازگرداندن نتیجه به OpenCode. هدف، ساخت یک Workflow قابل‌استفاده مجدد است؛ نه ساخت Workflow اختصاصی برای هر پروژه یا درخواست.

## هدف و معماری

زنجیره ورود درخواست در سامانه فعلی:

`ChatGPT → GitHub Issue → Windows Local Agent → OpenCode`

مسیر اجرای ابری:

`OpenCode → Task Dispatcher → GitHub API → Generic Workflow → Runner → Result Artifact → OpenCode`

OpenCode هماهنگ‌کننده اصلی است و بین اجرای محلی و ابری تصمیم می‌گیرد. GitHub Actions فقط محیط اجرای جایگزین است؛ نتیجه باید به OpenCode بازگردد تا درخواست اصلی را ادامه دهد. وظایف وابسته به فایل‌های محلی، سخت‌افزار، دسکتاپ یا نرم‌افزار نصب‌شده محلی ممکن است قابل انتقال نباشند.

## اسناد اجرایی

- **[MVP.md](MVP.md)** — مرجع یگانه محدوده MVP، مراحل اجرایی، وضعیت پیشرفت و معیارهای پذیرش نسخه اولیه.
- **[ROADMAP.md](ROADMAP.md)** — قابلیت‌های تکمیلی و مسیر توسعه پس از MVP.

برای جلوگیری از دوباره‌شماری، وظایف و معیارهای MVP فقط در `MVP.md` نگهداری می‌شوند؛ اسناد دیگر آن‌ها را به‌عنوان کارهای باقی‌مانده تکرار نمی‌کنند.

## ساختار فعلی مخزن

- `.github/workflows/task-runner.yml` — Workflow عمومی مبتنی بر `repository_dispatch` با event type برابر `task.requested`.
- `runner/execute.py` — اعتبارسنجی اولیه و اجرای پروفایل‌های مجاز.
- `protocol/task-schema.json` — قرارداد اولیه Task و Result.
- `README.md` — معرفی و راهنمای سطح بالا.
- `MVP.md` — برنامه اجرایی نسخه اولیه.
- `ROADMAP.md` — مسیر توسعه بعد از MVP.

## قابلیت اجرایی فعلی

دو پروفایل ثابت در Runner تعریف شده‌اند:

| Profile | فرمان ثابت |
|---|---|
| `python-unittest` | `python -m unittest discover -v` |
| `python-pytest` | `python -m pytest -q` |

فرمان دلخواه از payload پذیرفته نمی‌شود. Workflow روی `ubuntu-latest` اجرا می‌شود؛ برای pytest، بسته pytest نصب می‌شود. محدودیت Job برابر ۱۵ دقیقه و timeout اجرای تست ۱۰ دقیقه است.

Workflow با نام **Generic Task Runner** در GitHub فعال است؛ اما در آخرین بررسی ثبت‌شده، هیچ Workflow Run وجود نداشت. بنابراین اجرای واقعی و موفق هنوز اثبات نشده است. وضعیت و معیارهای دقیق پذیرش در [MVP.md](MVP.md) نگهداری می‌شود.

## مرزهای معماری و امنیت

- مخزن Runner از مخزن اصلی پروژه جداست.
- Workflow فعلی مجوز `contents: read` دارد.
- Actionهای استفاده‌شده pin شده‌اند و checkout با `persist-credentials: false` انجام می‌شود.
- اجرای فرمان دلخواه از payload پشتیبانی نمی‌شود.
- کد مخزن منبع روی Runner اجرا می‌شود؛ عمومی بودن مخزن به معنی قابل اعتماد بودن کد نیست.
- Runner نباید دسترسی نوشتن پیش‌فرض به مخزن اصلی داشته باشد.

## دامنه توسعه آتی

تشخیص خودکار قابلیت انتقال، انتقال امن فایل‌های محلی، پروفایل‌های اجرایی بیشتر و مدیریت پیشرفته هم‌زمانی/بازیابی، قابلیت‌های تکمیلی‌اند و در [ROADMAP.md](ROADMAP.md) نگهداری می‌شوند.
