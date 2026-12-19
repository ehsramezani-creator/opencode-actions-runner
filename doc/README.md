# OpenCode Actions Runner

زیرساختی مستقل و عمومی برای واگذاری وظایف قابل‌انتقال OpenCode به GitHub Actions و بازگرداندن نتیجه معتبر به OpenCode. برای هر پروژه یا درخواست Workflow اختصاصی ساخته نمی‌شود.

## هدف و معماری

زنجیره ورود درخواست در سامانه فعلی:

`ChatGPT → GitHub Issue → Windows Local Agent → OpenCode`

مسیر اجرای ابری:

`OpenCode → MCP stdio bridge → Task Dispatcher → GitHub API → Generic Workflow → Runner → Result Artifact → OpenCode`

OpenCode هماهنگ‌کننده اصلی است. GitHub Actions فقط محیط اجرای جایگزین برای وظایف قابل‌انتقال است. وظایف وابسته به فایل‌های محلی، سخت‌افزار، دسکتاپ یا نرم‌افزار نصب‌شده محلی باید در محیط محلی بمانند.

## اسناد پروژه

- [MVP.md](MVP.md) — مرجع یگانه محدوده، معیارهای پذیرش و کارهای باقی‌مانده MVP.
- [jobdone.md](jobdone.md) — سوابق پیاده‌سازی و تغییرات انجام‌شده؛ ثبت در این سند به معنی پذیرش عملی نیست.
- [opencode-mcp.md](opencode-mcp.md) — نصب، پیکربندی و روش استفاده از اتصال MCP در OpenCode.
- [ROADMAP.md](ROADMAP.md) — قابلیت‌های تکمیلی خارج از MVP.
- [test-report-2026-12-18.md](test-report-2026-12-18.md) — گزارش شواهد آزمون محلی و محدودیت‌های آن.

## ساختار اصلی

- `doc/README.md` — معرفی، معماری و راهنمای کلی.
- `doc/MVP.md` — محدوده و معیارهای پذیرش.
- `doc/jobdone.md` — سوابق پیاده‌سازی و شواهد.
- `doc/opencode-mcp.md` — راهنمای عملی MCP.
- `doc/ROADMAP.md` — توسعه‌های پس از MVP.
- `doc/test-report-2026-12-18.md` — گزارش آزمون‌های محلی ثبت‌شده.
- `protocol/task-schema.json` — قرارداد Task و Result.
- `runner/execute.py` — اعتبارسنجی Task و اجرای پروفایل‌های مجاز.
- `.github/workflows/task-runner.yml` — Workflow عمومی مبتنی بر `repository_dispatch` با event type برابر `task.requested`.
- `dispatcher/` — ماژول Dispatcher، CLI و MCP bridge؛ وضعیت آزمون و پذیرش عملی در [MVP.md](MVP.md) مشخص می‌شود.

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

## وضعیت و سوابق

کارهای باقی‌مانده و معیارهای پذیرش فقط در [MVP.md](MVP.md) نگهداری می‌شوند؛ سوابق پیاده‌سازی و commitها در [jobdone.md](jobdone.md) ثبت می‌شوند. ثبت کد به‌تنهایی به معنی اجرای زنده یا پذیرش MVP نیست.

## اصول امنیتی

- Workflow فقط مجوز `contents: read` دارد.
- checkout با `persist-credentials: false` انجام می‌شود.
- Actionها با SHA ثابت pin شده‌اند.
- فقط مخازن allowlist‌شده و پروفایل‌های ثابت اجرا می‌شوند.
- کد مخزن منبع روی Runner اجرا می‌شود؛ عمومی بودن مخزن به معنی قابل اعتماد بودن کد نیست.
- هیچ Token نوشتن به مخزن منبع در اختیار کد اجراشده قرار نمی‌گیرد.
- خروجی و خطاها محدود می‌شوند؛ داده حساس نباید در خروجی تست چاپ شود.
