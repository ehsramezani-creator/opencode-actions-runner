# OpenCode Actions Runner

زیرساختی مستقل و عمومی برای واگذاری وظایف قابل‌انتقال OpenCode به GitHub Actions و بازگرداندن نتیجه معتبر به OpenCode. این مخزن یک Workflow عمومی ارائه می‌کند؛ برای هر پروژه یا درخواست Workflow اختصاصی ساخته نمی‌شود.

## هدف و معماری

زنجیره ورود درخواست در سامانه فعلی:

`ChatGPT → GitHub Issue → Windows Local Agent → OpenCode`

مسیر اجرای ابری:

`OpenCode → Task Dispatcher → GitHub API → Generic Workflow → Runner → Result Artifact → OpenCode`

OpenCode هماهنگ‌کننده اصلی است. GitHub Actions فقط محیط اجرای جایگزین برای وظایف قابل‌انتقال است. وظایف وابسته به فایل‌های محلی، سخت‌افزار، دسکتاپ یا نرم‌افزار نصب‌شده محلی باید در محیط محلی بمانند.

## اسناد پروژه

- [MVP.md](MVP.md) — مرجع یگانه محدوده، مراحل، وضعیت و معیارهای پذیرش MVP.
- [ROADMAP.md](ROADMAP.md) — قابلیت‌های تکمیلی پس از MVP.

تمام مستندات متنی پروژه در پوشه `doc/` نگهداری می‌شوند. قرارداد ماشینی در `protocol/task-schema.json` است و کد اجرایی در `runner/` و `.github/workflows/` قرار دارد.

## ساختار مخزن

- `doc/README.md` — معرفی پروژه و معماری.
- `doc/MVP.md` — برنامه و چک‌لیست اجرایی نسخه اولیه.
- `doc/ROADMAP.md` — مسیر توسعه پس از MVP.
- `protocol/task-schema.json` — قرارداد Task و Result.
- `runner/execute.py` — اعتبارسنجی Task و اجرای پروفایل‌های مجاز.
- `.github/workflows/task-runner.yml` — Workflow عمومی مبتنی بر `repository_dispatch` با event type برابر `task.requested`.

## رفتار اجرایی پیاده‌سازی‌شده

دو پروفایل ثابت وجود دارد:

| Profile | فرمان ثابت |
|---|---|
| `python-unittest` | `python -m unittest discover -v` |
| `python-pytest` | `python -m pytest -q` |

فرمان دلخواه از payload پذیرفته نمی‌شود. Runner از Python 3.12 استفاده می‌کند. اجرای تست حداکثر ۱۰ دقیقه و Job حداکثر ۱۵ دقیقه فرصت دارد. خروجی ذخیره‌شده حداکثر ۳۰٬۰۰۰ نویسه است. Artifact با نام `task-result-<run_id>` و فایل `runner-result.json` برای ۷ روز نگهداری می‌شود.

## پیش‌نیاز پیکربندی GitHub

پیش از dispatch باید Repository Variable زیر در مخزن Runner تعریف شود:

- `ALLOWED_SOURCE_REPOSITORIES`: فهرست جداشده با کاما از نام کامل مخازن مجاز به checkout، مانند `owner/project-a,owner/project-b`.

اگر این متغیر خالی یا تنظیم‌نشده باشد، Runner درخواست را رد می‌کند و هیچ مخزن منبعی checkout نمی‌شود. این allowlist کنترل اعتماد اولیه است؛ افزودن مخزن به آن به معنی پذیرش آگاهانه اجرای کد آن مخزن روی GitHub-hosted runner است.

## وضعیت اثبات‌شده در زمان بازبینی

در زمان بازبینی این اسناد، GitHub API مقدار `total_count: 0` را برای Workflow Runs برگرداند. بنابراین وجود Workflow و کد Runner اثبات شده، اما اجرای واقعی موفق/ناموفق و تولید Artifact هنوز اثبات نشده است. وضعیت مراحل و شواهد فقط در [MVP.md](MVP.md) ثبت می‌شود.

## اصول امنیتی

- Workflow فقط مجوز `contents: read` دارد.
- checkout با `persist-credentials: false` انجام می‌شود.
- Actionها با SHA ثابت pin شده‌اند.
- فقط مخازن allowlist‌شده و پروفایل‌های ثابت اجرا می‌شوند.
- کد مخزن منبع روی Runner اجرا می‌شود؛ عمومی بودن مخزن به معنی قابل اعتماد بودن کد نیست.
- هیچ Token نوشتن به مخزن منبع در اختیار کد اجراشده قرار نمی‌گیرد.
- خروجی و خطاها محدود می‌شوند؛ با این حال نباید داده حساس در خروجی تست چاپ شود.

