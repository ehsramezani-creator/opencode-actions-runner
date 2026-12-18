# OpenCode Actions Runner

زیرساختی مستقل و عمومی برای واگذاری وظایف قابل‌انتقال OpenCode به GitHub Actions و بازگرداندن نتیجه معتبر به OpenCode. این مخزن یک Workflow عمومی ارائه می‌کند؛ برای هر پروژه یا درخواست Workflow اختصاصی ساخته نمی‌شود.

## هدف و معماری

زنجیره ورود درخواست در سامانه فعلی:

`ChatGPT → GitHub Issue → Windows Local Agent → OpenCode`

مسیر اجرای ابری:

`OpenCode → Task Dispatcher → GitHub API → Generic Workflow → Runner → Result Artifact → OpenCode`

OpenCode هماهنگ‌کننده اصلی است. GitHub Actions فقط محیط اجرای جایگزین برای وظایف قابل‌انتقال است. وظایف وابسته به فایل‌های محلی، سخت‌افزار، دسکتاپ یا نرم‌افزار نصب‌شده محلی باید در محیط محلی بمانند.

## اسناد پروژه

- [MVP.md](MVP.md) — مرجع محدوده و فقط کارهای باقی‌مانده و معیارهای پذیرش MVP.
- [jobdone.md](jobdone.md) — سوابق پیاده‌سازی و مستندات تکمیل‌شده.
- [ROADMAP.md](ROADMAP.md) — قابلیت‌های تکمیلی پس از MVP.

تمام مستندات متنی پروژه در پوشه `doc/` نگهداری می‌شوند. قرارداد ماشینی در `protocol/task-schema.json` است و کد اجرایی در `runner/` و `.github/workflows/` قرار دارد.

## ساختار مخزن

- `doc/README.md` — معرفی پروژه و معماری.
- `doc/MVP.md` — محدوده و چک‌لیست کارهای باقی‌مانده و معیارهای پذیرش نسخه اولیه.
- `doc/jobdone.md` — سوابق پیاده‌سازی و مستندات تکمیل‌شده.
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

در بازبینی 2026-12-18، GitHub API مقدار `total_count: 0` را برای Workflow Runs برگرداند. Repository Variable با نام `ALLOWED_SOURCE_REPOSITORIES` نیز در تنظیمات مخزن ایجاد و از روی تصویر تأیید شده است؛ با این حال اجرای واقعی موفق/ناموفق و تولید Artifact هنوز اثبات نشده است. کارهای باقی‌مانده و معیارهای پذیرش در [MVP.md](MVP.md) و سوابق کارهای پیاده‌سازی‌شده در [jobdone.md](jobdone.md) ثبت می‌شود.

## اصول امنیتی

- Workflow فقط مجوز `contents: read` دارد.
- checkout با `persist-credentials: false` انجام می‌شود.
- Actionها با SHA ثابت pin شده‌اند.
- فقط مخازن allowlist‌شده و پروفایل‌های ثابت اجرا می‌شوند.
- کد مخزن منبع روی Runner اجرا می‌شود؛ عمومی بودن مخزن به معنی قابل اعتماد بودن کد نیست.
- هیچ Token نوشتن به مخزن منبع در اختیار کد اجراشده قرار نمی‌گیرد.
- خروجی و خطاها محدود می‌شوند؛ با این حال نباید داده حساس در خروجی تست چاپ شود.


## Dispatcher و بازیابی نتیجه

ماژول `dispatcher/` یک Client محدود مبتنی بر کتابخانه استاندارد Python فراهم می‌کند:

- ارسال Task با رویداد `repository_dispatch: task.requested`.
- تولید Task ID یکتا و ذخیره وضعیت محلی بدون ذخیره Token.
- تطبیق Run با `display_title` دقیق و Task ID؛ در صورت تطبیق چند Run، عملیات متوقف می‌شود.
- پیگیری وضعیت تا پایان یا timeout.
- دریافت Artifact همان Run و اعتبارسنجی ساختار Result و Task ID.
- عدم retry خودکار درخواست POST برای جلوگیری از dispatch تکراری در صورت نامشخص‌بودن پاسخ شبکه.

### اجرای CLI

یک فایل JSON با قرارداد Task بسازید؛ برای نمونه:

```json
{
  "source_repository": "owner/project",
  "source_ref": "main",
  "profile": "python-unittest",
  "working_directory": "."
}
```

`task_id` اختیاری است و در صورت نبودن، CLI آن را تولید می‌کند. سپس در محیط محلی:

```powershell
$env:GITHUB_TOKEN = "<token>"
python -m dispatcher.cli --repository ehsramezani-creator/opencode-actions-runner --task-file .\task.json
```

Token باید برای مخزن Runner مجوز `Contents: write` جهت ارسال `repository_dispatch` و `Actions: read` جهت خواندن Run و Artifact داشته باشد. Token در فایل state یا خروجی CLI نوشته نمی‌شود؛ آن را در فایل پروژه یا مخزن ثبت نکنید.

Workflow اکنون پیش از اعتبارسنجی Task، آزمون‌های داخلی Runner و Dispatcher را اجرا می‌کند. نتیجه آزمون‌های داخلی نیز در صورت شکست به‌صورت Result ساختاریافته ثبت می‌شود.

**وضعیت:** کد Dispatcher، CLI، آزمون‌ها و اتصال Task ID به Run name در شاخه توسعه اضافه شده‌اند. اجرای واقعی و قبولی آزمون‌ها هنوز باید با GitHub Actions اثبات شود. اتصال به‌عنوان Custom Tool در OpenCode نیز تا تأیید نسخه و محیط هدف نهایی نشده است.
