# OpenCode Actions Runner

زیرساختی مستقل و عمومی برای واگذاری وظایف قابل‌انتقال OpenCode به GitHub Actions و بازگرداندن نتیجه معتبر به OpenCode. برای هر پروژه یا درخواست Workflow اختصاصی ساخته نمی‌شود.

## هدف و معماری

زنجیره ورود درخواست در سامانه فعلی:

`ChatGPT → GitHub Issue → Windows Local Agent → OpenCode`

مسیر اجرای ابری:

`OpenCode → Task Dispatcher → GitHub API → Generic Workflow → Runner → Result Artifact → OpenCode`

OpenCode هماهنگ‌کننده اصلی است. GitHub Actions فقط محیط اجرای جایگزین برای وظایف قابل‌انتقال است. وظایف وابسته به فایل‌های محلی، سخت‌افزار، دسکتاپ یا نرم‌افزار نصب‌شده محلی باید در محیط محلی بمانند.

## اسناد پروژه

- [MVP.md](MVP.md) — مرجع یگانه محدوده، وضعیت پذیرش و کارهای باقی‌مانده MVP.
- [jobdone.md](jobdone.md) — سوابق پیاده‌سازی و تغییرات انجام‌شده؛ ثبت در این سند به معنی پذیرش عملی نیست.
- [ROADMAP.md](ROADMAP.md) — قابلیت‌های تکمیلی خارج از MVP.

## ساختار اصلی

- `doc/README.md` — معرفی، معماری و راهنمای کلی.
- `doc/MVP.md` — محدوده و معیارهای پذیرش.
- `doc/jobdone.md` — سوابق کارهای پیاده‌سازی‌شده.
- `doc/ROADMAP.md` — توسعه‌های پس از MVP.
- `protocol/task-schema.json` — قرارداد Task و Result.
- `runner/execute.py` — اعتبارسنجی Task و اجرای پروفایل‌های مجاز.
- `.github/workflows/task-runner.yml` — Workflow عمومی مبتنی بر `repository_dispatch` با event type برابر `task.requested`.
- `dispatcher/` — پیاده‌سازی اولیه در PR #1 ارائه شد؛ PR بسته و بدون Merge شد و شاخه آن حذف شده است. کد Dispatcher در `dev` فعلی موجود نیست و باید بازیابی یا بازپیاده‌سازی شود.

## پروفایل‌های اجرایی

| Profile | فرمان ثابت |
|---|---|
| `python-unittest` | `python -m unittest discover -v` |
| `python-pytest` | `python -m pytest -q` |

فرمان دلخواه از payload پذیرفته نمی‌شود. Runner از Python 3.12 استفاده می‌کند. اجرای تست حداکثر 10 دقیقه و Job حداکثر 15 دقیقه فرصت دارد. خروجی ذخیره‌شده حداکثر 30,000 نویسه است. Artifact با نام مبتنی بر Run ID و فایل `runner-result.json` تولید می‌شود.

## پیش‌نیاز پیکربندی GitHub

پیش از dispatch باید Repository Variable زیر در مخزن Runner تعریف شود:

- `ALLOWED_SOURCE_REPOSITORIES`: فهرست جداشده با کاما از نام کامل مخازن مجاز به checkout، مانند `owner/project-a,owner/project-b`.

اگر این متغیر خالی یا تنظیم‌نشده باشد، Runner درخواست را رد می‌کند. افزودن مخزن به allowlist به معنی پذیرش آگاهانه اجرای کد آن مخزن روی GitHub-hosted runner است.

## وضعیت فعلی

- PR #2 در 2026-12-18 با commit `cb5b4732b764129a83a9aa0d04ace0dc8dd48cdc` به `main` ادغام شد. این تغییرات شامل اصلاح اعتبارسنجی Runner و آزمون‌های regression و self-test های Runner در Workflow است.
- PR #1 برای Dispatcher و Result Retrieval در 2026-12-18 بسته شد و Merge نشد؛ شاخه آن حذف شده و کد Dispatcher در `dev` فعلی موجود نیست.
- اجرای محلی تاریخی شامل 33 آزمون موفق بوده و یک ResourceWarning مرتبط با cleanup پاسخ HTTP 401 گزارش شده است؛ این شاهد مربوط به ترکیب کد آن زمان است، نه نسخه فعلی `dev`. در بررسی اخیر، 9 آزمون موجود Runner در یک runtime ایزوله با موفقیت اجرا شدند؛ این اجرا روی سیستم محلی کاربر یا GitHub Actions نبود. جزئیات و محدودیت پذیرش فقط در [MVP.md](MVP.md) ثبت می‌شود.
- اجرای واقعی GitHub Actions، dispatch زنده، بازیابی Artifact واقعی و اتصال OpenCode هنوز اثبات نشده‌اند.

وضعیت مرحله‌به‌مرحله و معیارهای پذیرش فقط در [MVP.md](MVP.md) نگهداری می‌شود؛ سوابق پیاده‌سازی در [jobdone.md](jobdone.md) است.

## اصول امنیتی

- Workflow فقط مجوز `contents: read` دارد.
- checkout با `persist-credentials: false` انجام می‌شود.
- Actionها با SHA ثابت pin شده‌اند.
- فقط مخازن allowlist‌شده و پروفایل‌های ثابت اجرا می‌شوند.
- کد مخزن منبع روی Runner اجرا می‌شود؛ عمومی بودن مخزن به معنی قابل اعتماد بودن کد نیست.
- هیچ Token نوشتن به مخزن منبع در اختیار کد اجراشده قرار نمی‌گیرد.
- خروجی و خطاها محدود می‌شوند؛ داده حساس نباید در خروجی تست چاپ شود.
