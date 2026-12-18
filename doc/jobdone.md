# Job Done — سوابق کارهای تکمیل‌شده

این سند فقط سابقه پیاده‌سازی و تغییرات مستندشده را نگه می‌دارد. وجود کد یا آزمون به معنی اجرای زنده، پذیرش عملی یا ادغام در شاخه پیش‌فرض نیست.

**مخزن:** `ehsramezani-creator/opencode-actions-runner`  
**تاریخ ثبت:** 2026-12-18  
**مرجع وضعیت پذیرش:** [MVP.md](MVP.md)

## 1. قرارداد Task و Result

- [x] تعریف قرارداد ماشینی Task و Result در `protocol/task-schema.json`.
- [x] تعریف فیلدهای اصلی Task شامل `task_id`، `source_repository`، `source_ref`، `profile` و `working_directory` اختیاری.
- [x] تعریف وضعیت‌های Result شامل `succeeded`، `failed` و `timed_out`.
- [x] تعریف ساختار اطلاعات خروجی، خطا و شناسه Task در Result.

## 2. Runner و کنترل‌های ایمنی

- [x] پیاده‌سازی Runner در `runner/execute.py` برای اجرای پروفایل‌های ثابت `python-unittest` و `python-pytest`.
- [x] ردکردن فیلدهای ناشناخته Task و اعتبارسنجی نوع و مقدار فیلدها.
- [x] اعتبارسنجی ref و working directory و جلوگیری از خروج مسیر کاری از checkout.
- [x] محدودکردن مخازن قابل checkout با `ALLOWED_SOURCE_REPOSITORIES` و fail-closed بودن در صورت نبود یا خالی بودن allowlist.
- [x] محدودکردن مدت اجرای تست و اندازه خروجی ذخیره‌شده.
- [x] ساخت Result ساختاریافته برای موفقیت، شکست، timeout و خطاهای قابل مدیریت.
- [x] حفظ task_id در Result خطا در صورت قابل استخراج بودن؛ در خطاهای پیش از استخراج Task مقدار آن می‌تواند null باشد.
- [x] محدودسازی مجوز Workflow به `contents: read`.
- [x] تنظیم checkout با `persist-credentials: false`.
- [x] pin کردن Actionهای استفاده‌شده به SHA مشخص.
- [x] تولید Artifact شامل `runner-result.json` برای نتیجه اجرا.

## 3. Generic GitHub Actions Workflow

- [x] ایجاد Workflow عمومی `.github/workflows/task-runner.yml` با رویداد `repository_dispatch` و event type برابر `task.requested`.
- [x] اتصال payload دریافتی به Runner و پروفایل‌های مجاز.
- [x] اجرای آزمون‌های داخلی Runner پیش از پردازش Task طبق تغییرات ادغام‌شده در PR #2.
- [x] نام‌گذاری Workflow Run بر مبنای Task ID برای امکان تطبیق دقیق Run و Task.
- [x] تولید Result ساختاریافته برای شکست آزمون‌های داخلی و خطاهای setup قابل مدیریت.
- [x] بارگذاری Artifact نتیجه با نام مبتنی بر Run ID.

**مرز شاخه:** مواردی که در PR #2 ادغام شده‌اند در `main` موجودند. قابلیت‌های Dispatcher و Result Retrieval که در PR #1 توسعه یافته‌اند هنوز در `main` نیستند.

## 4. اصلاحات PR #2 — ادغام‌شده در main

- [x] اصلاح اعتبارسنجی `source_repository` برای ردکردن شناسه‌های traversal مانند `../outside`.
- [x] افزودن آزمون‌های regression متمرکز در `tests/test_runner.py`.
- [x] اجرای self-test های Runner در Workflow شاخه پیش‌فرض پیش از پردازش Task.
- [x] ثبت run-name مبتنی بر Task ID و بهبود مسیر شکست self-test.
- [x] ادغام PR #2 با روش squash در 2026-12-18.

**Merge commit:** `cb5b4732b764129a83a9aa0d04ace0dc8dd48cdc`.

این ادغام به معنی اجرای واقعی Workflow نیست.

## 5. آزمون‌های خودکار — پیاده‌سازی

- [x] افزودن `tests/test_runner.py` برای اعتبارسنجی Task، allowlist، ref/path traversal، timeout و محدودیت خروجی.
- [x] افزودن `tests/test_dispatcher.py` برای اعتبارسنجی Task/Result، تولید شناسه، جلوگیری از dispatch تکراری، correlation، polling، خطاهای API و بازیابی Artifact.
- [x] افزودن سناریوهای Artifact مفقود یا خراب و جلوگیری از retry خودکار POST در وضعیت پاسخ نامشخص.
- [x] افزودن آزمون‌های regression Runner در PR #2.

**شاهد اجرای محلی:** در خروجی ثبت‌شده `python -m unittest discover -s tests -v` تعداد 33 آزمون اجرا شد و همگی موفق بودند. یک ResourceWarning مرتبط با cleanup پاسخ HTTP 401 گزارش شد. این شاهد مربوط به اجرای محلی آن زمان است؛ اجرای مجدد مجموعه آزمون روی ترکیب نهایی کد پس از ادغام PR #2 در شواهد موجود ثبت نشده است.

## 6. Task Dispatcher و CLI — پیاده‌سازی اولیه در شاخه توسعه

- [x] ایجاد ماژول `dispatcher/` و GitHub API Client مبتنی بر کتابخانه استاندارد Python.
- [x] اعتبارسنجی Task و Result در سمت Dispatcher.
- [x] تولید Task ID یکتا در صورت نبود شناسه ورودی.
- [x] ارسال رویداد `repository_dispatch: task.requested`.
- [x] ذخیره وضعیت محلی Taskها در ledger JSON بدون ذخیره Token.
- [x] جلوگیری از استفاده مجدد از task_id ثبت‌شده در ledger.
- [x] ثبت وضعیت نامشخص dispatch در صورت خطای مبهم شبکه و خودداری از retry خودکار POST برای جلوگیری از dispatch تکراری.
- [x] retry محدود برای GET در خطاهای موقت و rate limit.
- [x] شناسایی Workflow Run از طریق تطبیق دقیق `display_title` و Task ID، همراه با بررسی event.
- [x] توقف در صورت وجود چند Run مطابق، به‌جای انتخاب مبهم.
- [x] polling تا پایان اجرا یا timeout.
- [x] دریافت Artifact متعلق به همان Run.
- [x] استخراج و اعتبارسنجی `runner-result.json` و تطبیق Task ID.
- [x] ایجاد CLI در `dispatcher/cli.py` برای اجرای زنجیره dispatch، انتظار، بازیابی Artifact و اعتبارسنجی Result.
- [x] دریافت Token از متغیر محیطی `GITHUB_TOKEN` یا `GH_TOKEN` و عدم نوشتن آن در state یا log.

**وضعیت Git:** این پیاده‌سازی در شاخه `mvp/dispatcher-retrieval` قرار دارد و در PR #1 پیشنهاد شده است. PR #1 در 2026-12-18 باز و Draft بود؛ تا ادغام PR، این کد جزو `main` محسوب نمی‌شود. وجود پیاده‌سازی به معنی اثبات تماس واقعی API یا بازیابی Artifact واقعی نیست.

## 7. پیکربندی GitHub

- [x] ایجاد Repository Variable با نام `ALLOWED_SOURCE_REPOSITORIES` در مخزن `ehsramezani-creator/opencode-actions-runner`.
- [x] تأیید تصویری نام متغیر و مقدار `ehsramezani-creator/opencode-actions-lab` در 2026-12-18.

**محدودیت شواهد:** مقدار از تصویر ارائه‌شده توسط کاربر تأیید شده است؛ خواندن مستقیم مقدار از GitHub API و آزمایش کارکرد آن با dispatch واقعی انجام نشده است.

## 8. مستندات

- [x] تعریف `doc/MVP.md` به‌عنوان مرجع محدوده و معیارهای پذیرش.
- [x] تعریف این سند به‌عنوان سوابق پیاده‌سازی.
- [x] مستندسازی معماری و پیش‌نیازهای اجرا در `doc/README.md`.
- [x] تفکیک قابلیت‌های خارج از MVP در `doc/ROADMAP.md`.
- [x] تفکیک کدنویسی، آزمون محلی، پیکربندی و اجرای زنده به‌عنوان انواع شواهد مستقل.

## 9. قاعده نگهداری اسناد

- این سند سوابق کارهای انجام‌شده را نگه می‌دارد و چک‌لیست کارهای باقی‌مانده نیست.
- `doc/MVP.md` فقط محدوده، معیارهای پذیرش و کارهای واقعاً باقی‌مانده را نگه می‌دارد.
- `doc/README.md` فقط معرفی، معماری، استفاده و وضعیت کلی را توضیح می‌دهد.
- `doc/ROADMAP.md` فقط قابلیت‌های خارج از MVP را نگه می‌دارد.
- هیچ موردی صرفاً به دلیل نوشته‌شدن کد، آزمون یا Workflow، «اجرا و تأییدشده» تلقی نمی‌شود.


## 10. Group 2 — اثبات واقعی GitHub Actions (2026-12-18)

این بخش فقط مواردی را ثبت می‌کند که اجرای واقعی آن‌ها مشاهده شده است. ایجاد Artifact به‌تنهایی به معنی بررسی محتوای آن نیست.

### پیکربندی و اجراهای موفق

- [x] بررسی مستقیم مقدار `ALLOWED_SOURCE_REPOSITORIES`؛ مقدار شامل `ehsramezani-creator/opencode-actions-lab` بود.
- [x] ارسال واقعی رویدادهای `repository_dispatch` به Workflow مخزن Runner.
- [x] اجرای موفق پروفایل `python-unittest`: Run ID `50338474017`، Job ID `155284435713`، Artifact `task-result-50338474017` (ID `17244644865`). نتیجه بررسی‌شده: `succeeded`، exit code برابر 0؛ یک تست موفق.
- [x] اجرای موفق پروفایل `python-pytest`: Run ID `50338484466`، Job ID `155284471378`، Artifact `task-result-50338484466` (ID `17243789432`). نتیجه بررسی‌شده: `succeeded`، exit code برابر 0؛ یک تست موفق.
- [x] دریافت و بررسی Artifactهای دو اجرای موفق؛ محتوای `runner-result.json` با پروفایل و نتیجه اجرا تطبیق داشت.

### اجرای واقعی مسیرهای شکست

پنج رویداد واقعی ارسال شدند و هر پنج Workflow با وضعیت `completed / failure` پایان یافتند:

| سناریو | Task ID | Run ID | Job ID | Artifact |
|---|---|---:|---:|---|
| شکست تست — unittest | `group2-fail-unittest-20261218163228` | `50339126706` | `155286656492` | `task-result-50339126706` — 548 bytes |
| شکست تست — pytest | `group2-fail-pytest-20261218163228` | `50339134252` | `155286681490` | `task-result-50339134252` — 597 bytes |
| payload نامعتبر | `group2-invalid-payload-20261218163228` | `50339137682` | `155286692136` | `task-result-50339137682` — 260 bytes |
| خطای checkout | `group2-checkout-failure-20261218163228` | `50339137336` | `155286691117` | `task-result-50339137336` — 361 bytes |
| timeout | `group2-timeout-20261218163228` | `50339141240` | `155286705593` | `task-result-50339141240` — 403 bytes |

مشاهدات مراحل:
- در payload نامعتبر، مرحله Validate شکست خورد و checkout و اجرای Task اجرا نشدند.
- در checkout failure، اعتبارسنجی موفق و checkout مخزن منبع ناموفق شد؛ مرحله ثبت خطای setup موفق بود.
- در دو سناریوی شکست تست، مراحل اجرای Task و بارگذاری Artifact اجرا شدند و Workflow در مرحله نهایی Mark failed execution ناموفق شد.
- در سناریوی timeout، لاگ Job صریحاً پیام `Execution exceeded the 600-second task timeout` و exit code برابر 124 را نشان می‌دهد. Artifact با ID `17246137269` دانلود و `runner-result.json` آن مستقیماً بررسی شد: `task_id` با Task ارسالی تطبیق دارد، `status` برابر `timed_out`، `duration_seconds` برابر `600.102` و `error` برابر `Execution exceeded the 600-second task timeout` است. بنابراین timeout واقعی در سطح Runner و Result تأیید شد. موفق بودن step با نام Execute task در خلاصه GitHub به معنی موفق بودن اجرای Task نیست؛ مرحله بعدی `Mark failed execution` عمداً Job را failure کرده است.

### مرز تکمیل

- [x] اجرای واقعی دو پروفایل موفق و بررسی Result/Artifact آن‌ها.
- [x] اجرای واقعی چهار مسیر شکست و یک اجرای timeout تا پایان Workflow؛ مشاهده وضعیت نهایی و وجود Artifact.
- [ ] بررسی محتوای `runner-result.json` در چهار Artifact ناموفق دیگر: unittest failure، pytest failure، invalid payload و checkout failure.
- [x] بررسی Artifact timeout و تأیید `status: timed_out`، مدت 600.102 ثانیه و exit code 124 در لاگ Job.

**تذکر:** این سوابق اثبات اجرای مستقل GitHub Actions هستند؛ آن‌ها به‌تنهایی تکمیل Dispatcher، Result Retrieval در کد محصول، اتصال OpenCode یا End-to-End را اثبات نمی‌کنند.
