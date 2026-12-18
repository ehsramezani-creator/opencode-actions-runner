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
- [x] افزودن آزمون‌های Dispatcher در `tests/test_dispatcher.py` در شاخه تاریخی PR #1؛ این فایل در شاخه فعلی `dev` وجود ندارد و همراه کد Dispatcher باید بازیابی یا بازپیاده‌سازی شود.
- [x] طراحی سناریوهای Artifact مفقود یا خراب و جلوگیری از retry خودکار POST در وضعیت پاسخ نامشخص در همان مجموعه تاریخی Dispatcher؛ این آزمون‌ها در `dev` فعلی موجود نیستند.
- [x] افزودن 9 آزمون regression Runner در `tests/test_runner.py`؛ این فایل در `dev` فعلی موجود است.

**شواهد اجرای آزمون (تفکیک‌شده):**

- اجرای محلی تاریخی `python -m unittest discover -s tests -v`: تعداد 33 آزمون موفق؛ یک ResourceWarning مرتبط با cleanup پاسخ HTTP 401. این اجرا مربوط به ترکیب کد آن زمان و شامل فایل‌های تاریخی Dispatcher بوده است؛ شاهد پذیرش نسخه فعلی `dev` نیست.
- اجرای ایزوله اخیر روی فایل‌های `runner/execute.py` و `tests/test_runner.py` از commit کد `7cb2732ea06483645f211212edb9ef99f90d473f`: تعداد 9 آزمون موفق. این اجرا روی سیستم محلی کاربر یا GitHub-hosted runner انجام نشده است. هشدار HTTP 401 در این اجرا تکرار نشد، زیرا سناریوی مربوط در 9 آزمون فعلی وجود ندارد.
- هیچ اجرای زنده GitHub Actions یا Artifact واقعی با این آزمون‌ها اثبات نشده است.

## 6. Task Dispatcher و CLI — سابقه پیاده‌سازی در شاخه حذف‌شده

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

**وضعیت فعلی Git (بازبینی 2026-12-18):** این پیاده‌سازی در PR #1 با شاخه `mvp/dispatcher-retrieval` ارائه شده بود. PR #1 در 2026-12-18 بسته شد و هرگز Merge نشد؛ شاخه آن نیز بعداً حذف شد. بررسی فایل‌های `dispatcher/cli.py`، `dispatcher/client.py` و `dispatcher/dispatcher.py` در `dev` فعلی با پاسخ 404 مواجه شد. بنابراین موارد تیک‌خورده بالا فقط سابقه کدنویسی انجام‌شده در شاخه حذف‌شده‌اند و به معنی وجود کد در نسخه فعلی `dev`/`main` نیستند. آزمون‌های `tests/test_dispatcher.py` نیز جزو همین سابقه تاریخی هستند و در `dev` فعلی وجود ندارند. برای تکمیل MVP باید پیاده‌سازی و آزمون‌های آن از تاریخچه PR بازیابی یا در `dev` دوباره ایجاد و اجرا شوند. هیچ تماس واقعی API یا بازیابی Artifact واقعی اثبات نشده است.


> **توضیح دامنه سوابق:** تیک‌های این بخش نشان‌دهنده انجام تاریخی کار در شاخه/PR هستند؛ برای وضعیت موجود در شاخه فعلی و پذیرش MVP فقط به [MVP.md](MVP.md) رجوع شود.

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
