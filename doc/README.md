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
- `dispatcher/` — چهار فایل پیاده‌سازی تاریخی PR #1 به محیط محلی بازیابی شده‌اند؛ هنوز untracked و commit‌نشده‌اند و در نسخه tracked شاخه `dev` وجود ندارند.

## پروفایل‌های اجرایی

| Profile | فرمان ثابت |
|---|---|
| `python-unittest` | `python -m unittest discover -v` |
| `python-pytest` | `python -m pytest -q` |

فرمان دلخواه از payload پذیرفته نمی‌شود. Runner از Python 3.12 استفاده می‌کند. اجرای تست حداکثر 10 دقیقه و Job حداکثر 15 دقیقه فرصت دارد. خروجی ذخیره‌شده حداکثر 30,000 نویسه است. Artifact تعریف‌شده در Workflow شامل `runner-result.json` و نام مبتنی بر Run ID است.

## پیش‌نیاز پیکربندی GitHub

پیش از dispatch باید Repository Variable زیر در مخزن Runner تعریف شود:

- `ALLOWED_SOURCE_REPOSITORIES`: فهرست جداشده با کاما از نام کامل مخازن مجاز به checkout، مانند `owner/project-a,owner/project-b`.

اگر این متغیر خالی یا تنظیم‌نشده باشد، Runner درخواست را رد می‌کند. افزودن مخزن به allowlist به معنی پذیرش آگاهانه اجرای کد آن مخزن روی GitHub-hosted runner است.

## وضعیت فعلی

- آخرین commit قرارداد/آزمون روی شاخه `dev` برابر `115327ea9931f67cfb782068683bf74d065481d8` است؛ شامل آزمون تطبیق الگوی `source_repository` در Schema و Runner.
- آخرین اجرای محلی گزارش‌شده روی working tree شامل کد tracked `dev` و Dispatcher untracked: 44 آزمون، 43 موفق، صفر شکست و 1 skipped؛ آزمون Symlink به‌علت `WinError 1314` در این اجرا skip شد. این نتیجه اجرای GitHub Actions نیست و 44 آزمون را نباید تعداد آزمون‌های tracked شاخه `dev` دانست.
- PR #2 در 2026-12-18 با commit `cb5b4732b764129a83a9aa0d04ace0dc8dd48cdc` به `main` ادغام شد.
- PR #1 برای Dispatcher و Result Retrieval در 2026-12-18 بسته شد و Merge نشد؛ چهار فایل آن به‌صورت محلی بازیابی شده‌اند، اما هنوز untracked هستند و در نسخه tracked شاخه `dev` وجود ندارند.
- در بررسی API در 2026-12-18، برای شاخه `dev` هیچ GitHub Actions Run ثبت نشده بود. dispatch زنده، بازیابی Artifact واقعی و اتصال OpenCode هنوز اثبات نشده‌اند.

وضعیت مرحله‌به‌مرحله و معیارهای پذیرش فقط در [MVP.md](MVP.md) نگهداری می‌شود؛ سوابق پیاده‌سازی در [jobdone.md](jobdone.md) است.

## اصول امنیتی

- Workflow فقط مجوز `contents: read` دارد.
- checkout با `persist-credentials: false` انجام می‌شود.
- Actionها با SHA ثابت pin شده‌اند.
- فقط مخازن allowlist‌شده و پروفایل‌های ثابت اجرا می‌شوند.
- کد مخزن منبع روی Runner اجرا می‌شود؛ عمومی بودن مخزن به معنی قابل اعتماد بودن کد نیست.
- هیچ Token نوشتن به مخزن منبع در اختیار کد اجراشده قرار نمی‌گیرد.
- خروجی و خطاها محدود می‌شوند؛ داده حساس نباید در خروجی تست چاپ شود.
