# Job Done — سوابق کارهای تکمیل‌شده

این سند سابقه پیاده‌سازی و تغییرات دارای شاهد را نگه می‌دارد. وجود کد یا آزمون به معنی اجرای زنده، پذیرش عملی یا ادغام در شاخه پیش‌فرض نیست.

**مخزن:** `ehsramezani-creator/opencode-actions-runner`  
**آخرین بازبینی اسناد و کد:** 2026-12-18  
**مرجع یگانه محدوده و کارهای باقی‌مانده:** [MVP.md](MVP.md)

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

**مرز شواهد:** این موارد پیاده‌سازی موجود در `dev` را توصیف می‌کنند؛ اجرای زنده Workflow یا بازیابی Artifact واقعی را ثابت نمی‌کنند.

## 3. Generic GitHub Actions Workflow

- [x] ایجاد `.github/workflows/task-runner.yml` با رویداد `repository_dispatch` و event type برابر `task.requested`.
- [x] اتصال payload دریافتی به Runner و پروفایل‌های مجاز.
- [x] اجرای آزمون‌های داخلی Runner پیش از پردازش Task.
- [x] نام‌گذاری Workflow Run بر مبنای Task ID.
- [x] تعریف Result برای شکست آزمون‌های داخلی و خطاهای setup/اعتبارسنجی قابل مدیریت.
- [x] تعریف بارگذاری Artifact نتیجه با نام مبتنی بر Run ID.
- [x] بازبینی ایستای شرط‌های Workflow و مسیر ثبت خطای checkout/setup.

**مرز شواهد:** بازبینی فوق ایستا است؛ اجرای موفق Workflow و تولید Artifact واقعی را اثبات نمی‌کند.

## 4. اصلاحات PR #2 — ادغام‌شده در main

- [x] اصلاح اعتبارسنجی `source_repository` برای ردکردن شناسه‌های traversal مانند `../outside`.
- [x] افزودن آزمون‌های regression در `tests/test_runner.py`.
- [x] اجرای self-testهای Runner در Workflow شاخه پیش‌فرض پیش از پردازش Task.
- [x] ثبت run-name مبتنی بر Task ID و بهبود مسیر شکست self-test.
- [x] ادغام PR #2 با روش squash در 2026-12-18.

**Merge commit:** `cb5b4732b764129a83a9aa0d04ace0dc8dd48cdc`. این ادغام به معنی اجرای واقعی Workflow نیست.

## 5. آزمون‌های خودکار — شواهد اجرای محلی

- [x] افزودن `tests/test_runner.py` برای اعتبارسنجی Task، allowlist، ref/path traversal، timeout و محدودیت خروجی.
- [x] افزودن آزمون‌های regression برای شناسه Task، profile، payload نامعتبر، working directory و Result موفق/ناموفق.
- [x] افزودن آزمون جلوگیری از خروج مسیر کاری از checkout از طریق Symlink.

**اجرای محلی قبلی (تاریخی):**

- یک اجرای گزارش‌شده شامل 44 آزمون، 43 موفق، صفر شکست و 1 skipped (`OK (skipped=1)`) بود. این اجرا روی working tree شامل 20 آزمون Runner از `dev` و 24 آزمون Dispatcher محلی untracked انجام شد؛ بنابراین تعداد 44 آزمون، تعداد آزمون‌های tracked شاخه `dev` نیست.
- در آن اجرا آزمون Symlink به‌علت `WinError 1314` و نداشتن مجوز ساخت Symlink، skipped شد. اجرای قبلی در PowerShell با دسترسی Administrator شامل 43 آزمون بدون skip بود؛ این‌ها دو اجرای جداگانه‌اند.
- این اجرا محلی است و GitHub-hosted Actions یا Artifact واقعی را اثبات نمی‌کند.

**آخرین اجرای محلی گزارش‌شده روی نسخه به‌روز شاخه dev — 2026-12-18:**

- مسیر اجرا: مخزن محلی `opencode-actions-runner` پس از `git pull --ff-only origin dev` که fast-forward تا commit `4da02a72a5ef52b51f3f971240372584d5d3709d` را نشان داد.
- فرمان: `python -m unittest discover -s tests -v` با `PYTHONWARNINGS=default` و ذخیره خروجی در `test-report.txt`.
- نتیجه گزارش‌شده: 45 آزمون اجرا شد؛ `OK (skipped=1)` و Exit code برابر 0. یعنی 44 آزمون بدون skip موفق بودند، یک آزمون skipped و هیچ آزمون ناموفقی گزارش نشد.
- آزمون Symlink به‌علت `WinError 1314` در PowerShell عادی skipped شد؛ اجرای آن با مجوز لازم همچنان تأیید نشده است.
- `ResourceWarning` همچنان در `tests/test_dispatcher.py`، آزمون `test_run_matching_requires_exact_name_and_event` مشاهده شد: cleanup ضمنی یک `HTTPError 401` در `tempfile.py`. خود مجموعه آزمون موفق بود، اما علت هشدار هنوز بررسی و رفع نشده است.
- پیام‌های درون تست مانند `2 tests failed` و `Task finished with exit code 2` خروجی سناریوهای منفی/شبیه‌سازی‌شده بودند؛ نتیجه نهایی مجموعه `OK (skipped=1)` و Exit code صفر بود.
- گزارش `test-report.txt` در همان working tree محلی ذخیره شد؛ در این ثبت، commit یا انتشار جداگانه آن گزارش ادعا نمی‌شود.

## 6. Task Dispatcher و CLI

- [x] ایجاد ماژول `dispatcher/` و GitHub API Client مبتنی بر کتابخانه استاندارد Python.
- [x] اعتبارسنجی Task و Result در سمت Dispatcher.
- [x] تولید Task ID یکتا در صورت نبود شناسه ورودی.
- [x] ارسال رویداد `repository_dispatch: task.requested`.
- [x] ذخیره وضعیت محلی Taskها در ledger JSON بدون ذخیره Token.
- [x] جلوگیری از استفاده مجدد از task_id ثبت‌شده در ledger.
- [x] ثبت وضعیت نامشخص dispatch در خطای مبهم شبکه و خودداری از retry خودکار POST.
- [x] retry محدود برای GET در خطاهای موقت و rate limit.
- [x] شناسایی Workflow Run از طریق تطبیق دقیق Task ID و event؛ توقف در صورت تطبیق مبهم.
- [x] polling تا پایان اجرا یا timeout.
- [x] دریافت Artifact متعلق به Run شناسایی‌شده.
- [x] استخراج و اعتبارسنجی `runner-result.json` و تطبیق Task ID.
- [x] ایجاد CLI برای زنجیره dispatch، انتظار، بازیابی Artifact و اعتبارسنجی Result.
- [x] دریافت Token از `GITHUB_TOKEN` یا `GH_TOKEN` و عدم نوشتن آن در state یا log.
- [x] ردکردن Boolean به‌عنوان Workflow Run ID.

**وضعیت ثبت:** فایل‌های `dispatcher/__init__.py`، `dispatcher/cli.py`، `dispatcher/client.py` و `tests/test_dispatcher.py` در شاخه `dev` ثبت شده‌اند. این ثبت، اجرای آزمون‌های پس از ثبت نهایی یا dispatch واقعی را اثبات نمی‌کند.

## 7. پیکربندی GitHub

- [x] ایجاد Repository Variable با نام `ALLOWED_SOURCE_REPOSITORIES` در مخزن `ehsramezani-creator/opencode-actions-runner`.
- [x] تأیید تصویری نام متغیر و مقدار نمونه `ehsramezani-creator/opencode-actions-lab` در 2026-12-18.

**محدودیت شواهد:** مقدار از تصویر ارائه‌شده توسط کاربر تأیید شده است؛ مقدار فعلی از API خوانده نشده و عملکرد آن با dispatch واقعی آزمایش نشده است.

## 8. اسناد و قواعد نگهداری

- [x] تعریف `doc/MVP.md` به‌عنوان مرجع محدوده، معیارهای پذیرش و کارهای باقی‌مانده.
- [x] تعریف این سند به‌عنوان سوابق پیاده‌سازی و تغییرات انجام‌شده.
- [x] تعریف `doc/README.md` برای معرفی و معماری.
- [x] تعریف `doc/ROADMAP.md` برای قابلیت‌های خارج از MVP.
- [x] تفکیک کدنویسی، آزمون محلی، پیکربندی و اجرای زنده به‌عنوان انواع شواهد مستقل.
- [x] حذف مورد تکراری اجرای آزمون Dispatcher از فهرست باقی‌مانده MVP؛ نتیجه آخرین اجرای کامل در بخش آزمون‌های محلی این سند ثبت شد.

## 9. بازگردانی Dispatcher و اصلاح Workflow در dev — 2026-12-18

- [x] بازیابی `dispatcher/__init__.py`، `dispatcher/cli.py` و `dispatcher/client.py` از محتوای ثبت‌شده در PR #1 بسته‌شده بدون Merge.
- [x] بازیابی `tests/test_dispatcher.py` و افزودن آزمون ردکردن مقدار Boolean به‌عنوان Run ID.
- [x] اصلاح اعتبارسنجی Dispatcher برای ردکردن `bool` به‌عنوان شناسه اجرای Workflow.
- [x] افزودن ثبت Result با وضعیت `failed` برای خطای اعتبارسنجی Task در Workflow، پیش از checkout.
- [x] ثبت فایل‌های Dispatcher و آزمون‌ها در شاخه `dev`:
  - `dispatcher/__init__.py`: commit `feb5451bced7a55a50a15a2fbcd2e0560df53253`
  - `dispatcher/cli.py`: commit `9e8a7705d10692fffd1fd6796eb56edbe1361b20`
  - `dispatcher/client.py`: commit `1ff97defdd003088af1a908b83618a59e6aabbde`
  - `tests/test_dispatcher.py`: commit `cf76faade26cfc302bd51faa36a8cabcaed069f4`
- [x] اصلاح Workflow؛ commit کد/Workflow گزارش‌شده: `6a0816c52c448a3583f09a8169c0668e66762a81`.

**محدودیت شواهد:** پس از ثبت این تغییرات، اجرای آزمون‌های Dispatcher و اجرای زنده Workflow گزارش نشده است. بررسی قبلی API تعداد صفر Run را نشان می‌داد؛ بنابراین dispatch واقعی و Artifact زنده اثبات نشده‌اند.

## 10. بازبینی مستندات

- [x] تعریف نقش مستقل MVP، Job Done، README و Roadmap.
- [x] حذف تکرار فهرست کارهای باقی‌مانده از اسناد غیر از MVP.
- [x] تفکیک سابقه پیاده‌سازی از شواهد اجرای آزمون و پذیرش عملی.
- [x] اصلاح فهرست MVP برای نگه‌داشتن فقط فعالیت‌های تأییدنشده و معیارهای پذیرش.

**دامنه بازبینی:** فایل‌های چهارگانه مستندات با Schema، Runner، Workflow و فایل‌های Dispatcher/آزمون در شاخه `dev` مقابله شدند. این بازبینی مستندی و ایستا است؛ آزمون نرم‌افزاری یا اجرای زنده GitHub Actions محسوب نمی‌شود.
