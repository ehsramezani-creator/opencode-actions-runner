# Job Done — سوابق کارهای تکمیل‌شده

این سند فقط سابقه پیاده‌سازی و تغییرات دارای شاهد را نگه می‌دارد. وجود کد یا آزمون به معنی اجرای زنده، پذیرش عملی یا ادغام در شاخه پیش‌فرض نیست.

**مخزن:** `ehsramezani-creator/opencode-actions-runner`  
**آخرین بازبینی:** 2026-12-18  
**مرجع یگانه محدوده، معیارهای پذیرش و کارهای باقی‌مانده:** [MVP.md](MVP.md)

## 1. قرارداد Task و Result

- [x] تعریف قرارداد ماشینی Task و Result در `protocol/task-schema.json`.
- [x] تعریف فیلدهای اصلی Task شامل `task_id`، `source_repository`، `source_ref`، `profile` و `working_directory` اختیاری.
- [x] تعریف وضعیت‌های Result شامل `succeeded`، `failed` و `timed_out`.
- [x] تعریف ساختار اطلاعات خروجی، خطا و شناسه Task در Result.
- [x] افزودن آزمون تطبیق regex فیلد `source_repository` در Schema با الگوی اعتبارسنجی Runner؛ commit `115327ea9931f67cfb782068683bf74d065481d8` در شاخه `dev`.

## 2. Runner و کنترل‌های ایمنی

- [x] پیاده‌سازی Runner در `runner/execute.py` برای اجرای پروفایل‌های ثابت `python-unittest` و `python-pytest`.
- [x] ردکردن فیلدهای ناشناخته Task و اعتبارسنجی نوع و مقدار فیلدها.
- [x] اعتبارسنجی ref و working directory و جلوگیری از خروج مسیر resolve‌شده از checkout.
- [x] محدودکردن مخازن قابل checkout با `ALLOWED_SOURCE_REPOSITORIES` و fail-closed بودن در صورت نبود یا خالی بودن allowlist.
- [x] محدودکردن مدت اجرای تست و اندازه خروجی ذخیره‌شده.
- [x] ساخت Result ساختاریافته برای موفقیت، شکست، timeout و خطاهای قابل مدیریت.
- [x] محدودسازی مجوز Workflow به `contents: read`.
- [x] تنظیم checkout با `persist-credentials: false`.
- [x] pin کردن Actionهای استفاده‌شده به SHA مشخص.
- [x] تعریف Artifact شامل `runner-result.json` در Workflow.

**مرز شواهد:** موارد بالا پیاده‌سازی در شاخه `dev` را توصیف می‌کنند؛ به معنی اجرای زنده Workflow یا بازیابی Artifact واقعی نیستند.

## 3. Generic GitHub Actions Workflow

- [x] ایجاد `.github/workflows/task-runner.yml` با رویداد `repository_dispatch` و event type برابر `task.requested`.
- [x] اتصال payload دریافتی به Runner و پروفایل‌های مجاز.
- [x] اجرای آزمون‌های داخلی Runner پیش از پردازش Task.
- [x] نام‌گذاری Workflow Run بر مبنای Task ID برای کمک به تطبیق Run.
- [x] تعریف Result برای شکست آزمون‌های داخلی و خطاهای setup قابل مدیریت.
- [x] تعریف بارگذاری Artifact نتیجه با نام مبتنی بر Run ID.
- [x] بازبینی ایستای شرط‌های Workflow: با توجه به اعمال ضمنی `success()` برای شرط‌های `if` فاقد status-check function، مرحله Execute پس از شکست checkout یا نصب وابستگی اجرا نمی‌شود؛ مسیر ثبت خطای checkout/setup با `always()` تعریف شده است.

**مرز شواهد:** این بازبینی ایستا است و جایگزین اجرای واقعی GitHub Actions نیست. وجود Workflow و مراحل تعریف‌شده در فایل، اجرای موفق یا تولید Artifact واقعی را ثابت نمی‌کند.

## 4. اصلاحات PR #2 — ادغام‌شده در main

- [x] اصلاح اعتبارسنجی `source_repository` برای ردکردن شناسه‌های traversal مانند `../outside`.
- [x] افزودن آزمون‌های regression متمرکز در `tests/test_runner.py`.
- [x] اجرای self-test های Runner در Workflow شاخه پیش‌فرض پیش از پردازش Task.
- [x] ثبت run-name مبتنی بر Task ID و بهبود مسیر شکست self-test.
- [x] ادغام PR #2 با روش squash در 2026-12-18.

**Merge commit:** `cb5b4732b764129a83a9aa0d04ace0dc8dd48cdc`.

این ادغام به معنی اجرای واقعی Workflow نیست.

## 5. آزمون‌های خودکار — پیاده‌سازی و اجرای ثبت‌شده

- [x] افزودن `tests/test_runner.py` برای اعتبارسنجی Task، allowlist، ref/path traversal، timeout و محدودیت خروجی.
- [x] افزودن آزمون‌های regression بیشتر برای شناسه Task، profile، payload نامعتبر، working directory و Result موفق/ناموفق.
- [x] افزودن آزمون جلوگیری از خروج مسیر کاری از checkout از طریق Symlink؛ اجرای آن به مجوز ساخت Symlink در سیستم‌عامل وابسته است.

**شواهد آزمون محلی:**

- commit مبنای اصلاح قابلیت اجرای آزمون Symlink: `5fdb3a65bbaa1c5d9205e0455ea368f1308d4cb3` (`Make symlink escape test portable`)؛ این commit، HEAD فعلی `dev` نیست.
- فرمان: `python -m unittest discover -s tests -v`.
- اجرای محلی جدیدتر گزارش‌شده: 44 آزمون، 43 موفق، صفر شکست و 1 skipped (`OK (skipped=1)`). این اجرا روی working tree شامل 20 آزمون Runner از `dev` و 24 آزمون Dispatcher محلی untracked بود؛ بنابراین 44 آزمون را نباید تعداد آزمون‌های tracked شاخه `dev` دانست.
- آزمون Symlink در این اجرای جدید به‌علت `WinError 1314: A required privilege is not held by the client` skip شد. اجرای قبلی در PowerShell با دسترسی Administrator شامل 43 آزمون بدون skip بود و آزمون Symlink در آن موفق شد؛ این دو گزارش مربوط به دو اجرای متفاوت‌اند.
- در اجرای اخیر `ResourceWarning` مرتبط با cleanup پاسخ HTTP 401 در تست timeout گزارش شد؛ خود تست موفق بود. هشدار هنوز به‌عنوان مورد بررسی‌نشده ثبت می‌شود.
- پیام `2 tests failed` و پیام timeout که در خروجی چند تست دیده شدند، ورودی‌های ساختگی تست‌ها هستند؛ تست‌های مربوط با `ok` پایان یافتند.
- رشته‌های طولانی `x` خروجی عمدی آزمون سقف 30,000 نویسه هستند.
- این اجرا محلی است؛ اجرای GitHub-hosted Actions یا Artifact واقعی را اثبات نمی‌کند.

**اجرای تاریخی و غیرقابل تعمیم به نسخه فعلی:**

- اجرای قدیمی‌تر شامل 33 آزمون موفق و یک ResourceWarning مرتبط با cleanup پاسخ HTTP 401 بوده است. این نتیجه مربوط به ترکیب کد آن زمان است، نه commit فعلی `dev`.
- اجرای ایزوله قدیمی روی commit `7cb2732ea06483645f211212edb9ef99f90d473f` شامل 9 آزمون موفق بود؛ این نتیجه جایگزین اجرای محلی اخیر نیست.

## 6. Task Dispatcher و CLI — سابقه تاریخی PR #1

در شاخه تاریخی PR #1، پیاده‌سازی اولیه موارد زیر انجام شده بود:

- [x] ایجاد ماژول `dispatcher/` و GitHub API Client مبتنی بر کتابخانه استاندارد Python.
- [x] اعتبارسنجی Task و Result در سمت Dispatcher.
- [x] تولید Task ID یکتا در صورت نبود شناسه ورودی.
- [x] ارسال رویداد `repository_dispatch: task.requested`.
- [x] ذخیره وضعیت محلی Taskها در ledger JSON بدون ذخیره Token.
- [x] جلوگیری از استفاده مجدد از task_id ثبت‌شده در ledger.
- [x] ثبت وضعیت نامشخص dispatch در صورت خطای مبهم شبکه و خودداری از retry خودکار POST.
- [x] retry محدود برای GET در خطاهای موقت و rate limit.
- [x] شناسایی Workflow Run از طریق تطبیق دقیق Task ID و event؛ توقف در صورت تطبیق مبهم.
- [x] polling تا پایان اجرا یا timeout.
- [x] دریافت Artifact متعلق به Run شناسایی‌شده.
- [x] استخراج و اعتبارسنجی `runner-result.json` و تطبیق Task ID.
- [x] ایجاد CLI برای زنجیره dispatch، انتظار، بازیابی Artifact و اعتبارسنجی Result.
- [x] دریافت Token از `GITHUB_TOKEN` یا `GH_TOKEN` و عدم نوشتن آن در state یا log.

**وضعیت فعلی:** PR #1 در 2026-12-18 بسته و بدون Merge شد و شاخه آن حذف شده است. چهار فایل `dispatcher/__init__.py`، `dispatcher/cli.py`، `dispatcher/client.py` و `tests/test_dispatcher.py` از commit تاریخی PR #1 به محیط محلی بازیابی شدند. 24 آزمون Dispatcher در اجرای کامل 44تایی اخیر حضور داشتند؛ نتیجه مستقل آن‌ها در این اجرا جداگانه ثبت نشده است. فایل‌ها در Git هنوز untracked هستند و به شاخه tracked `dev` commit نشده‌اند. هیچ dispatch واقعی یا بازیابی Artifact واقعی اثبات نشده است.

> این تیک‌ها سابقه پیاده‌سازی تاریخی PR #1 را نشان می‌دهند؛ فایل‌ها اکنون در محیط محلی بازیابی شده‌اند، اما تا زمان commit در `dev` جزو نسخه tracked مخزن نیستند.

## 7. پیکربندی GitHub

- [x] ایجاد Repository Variable با نام `ALLOWED_SOURCE_REPOSITORIES` در مخزن `ehsramezani-creator/opencode-actions-runner`.
- [x] تأیید تصویری نام متغیر و مقدار نمونه `ehsramezani-creator/opencode-actions-lab` در 2026-12-18.

**محدودیت شواهد:** مقدار از تصویر ارائه‌شده توسط کاربر تأیید شده است؛ مقدار فعلی با API خوانده نشده و کارکرد آن با dispatch واقعی آزمایش نشده است.

## 8. اسناد و قواعد نگهداری

- [x] تعریف `doc/MVP.md` به‌عنوان مرجع محدوده، معیارهای پذیرش و کارهای باقی‌مانده.
- [x] تعریف این سند به‌عنوان سوابق پیاده‌سازی و تغییرات انجام‌شده.
- [x] تعریف `doc/README.md` برای معرفی، معماری و راهنمای کلی.
- [x] تعریف `doc/ROADMAP.md` برای قابلیت‌های خارج از MVP.
- [x] تفکیک کدنویسی، آزمون محلی، پیکربندی و اجرای زنده به‌عنوان انواع شواهد مستقل.
- [x] پاک‌سازی `doc/MVP.md` از گزارش وضعیت، تیک‌های کارهای انجام‌شده، سوابق commit و گزارش اجرای آزمون؛ انتقال مرجع سوابق به این سند.


## 9. بازگردانی Dispatcher به شاخه توسعه

- [x] بازیابی ماژول‌های `dispatcher/__init__.py`، `dispatcher/cli.py` و `dispatcher/client.py` از محتوای ثبت‌شده در PR #1 بسته‌شده بدون Merge.
- [x] بازیابی `tests/test_dispatcher.py` و افزودن آزمون ردکردن مقدار Boolean به‌عنوان Run ID.
- [x] اصلاح اعتبارسنجی Dispatcher برای ردکردن `bool` به‌عنوان شناسه اجرای Workflow؛ در Python مقدارهای Boolean زیرنوع عدد صحیح هستند.
- [x] افزودن ثبت Result با وضعیت `failed` برای خطای اعتبارسنجی Task در Workflow، تا این مسیر پیش از checkout نیز Artifact نتیجه بسازد.

**محدودیت شواهد:** فایل‌ها اکنون در شاخه `dev` ثبت شده‌اند؛ آزمون‌های Dispatcher و اجرای Workflow پس از این تغییرات هنوز اجرا نشده‌اند. این تغییرات به‌تنهایی اجرای زنده یا بازیابی Artifact واقعی را اثبات نمی‌کنند.
