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

**اجرای محلی پس از اصلاح ResourceWarning — 2026-12-18:**

- پس از `git pull --ff-only origin dev`، شاخه محلی با fast-forward تا commit کوتاه‌شده `06e66f9` به‌روزرسانی شد.
- فرمان Dispatcher: `python -m unittest discover -s tests -p "test_dispatcher.py" -v`.
- نتیجه Dispatcher: 25 آزمون، همگی موفق؛ Exit code برابر 0 و هیچ `ResourceWarning` در خروجی مشاهده نشد.
- فرمان کل مجموعه: `python -m unittest discover -s tests -v`.
- نتیجه کل مجموعه: 45 آزمون، صفر شکست، یک skipped و Exit code برابر 0؛ `OK (skipped=1)`. هشدار `ResourceWarning` در این اجرا نیز مشاهده نشد.
- آزمون Symlink به‌صورت جداگانه با فرمان `python -m unittest discover -s tests -p "test_runner.py" -k symlink -v` اجرا شد؛ 1 آزمون موفق، صفر شکست و صفر skipped. خروجی آزمون نشان داد مسیر خارج از checkout رد شده است.
- بنابراین Skip موجود در اجرای کامل مربوط به محدودیت مجوز ساخت Symlink در اجرای عادی بود؛ آزمون مستقل Symlink بعداً با دسترسی لازم موفق شد.
- پیام‌های درون تست مانند `2 tests failed`، `Task finished with exit code 2` و رشته‌های x خروجی سناریوهای منفی/شبیه‌سازی‌شده بودند؛ نتیجه نهایی آزمون‌ها موفق بود.
- این شواهد اجرای محلی‌اند؛ اجرای GitHub-hosted Actions یا تولید و بازیابی Artifact واقعی را اثبات نمی‌کنند. گزارش خروجی در این مرحله به‌صورت فایل پایدار در مخزن ثبت نشده است.

## 6. Task Dispatcher و CLI

- [x] ایجاد ماژول `dispatcher/` و GitHub API Client مبتنی بر کتابخانه استاندارد Python.
- [x] اعتبارسنجی Task و Result در سمت Dispatcher.
- [x] تولید Task ID یکتا در صورت نبود شناسه ورودی.
- [x] ارسال رویداد `repository_dispatch: task.requested`.
- [x] ذخیره وضعیت محلی Taskها در ledger JSON بدون ذخیره Token.
- [x] جلوگیری از استفاده مجدد از task_id ثبت‌شده در ledger.
- [x] ثبت وضعیت نامشخص dispatch در خطای مبهم شبکه و خودداری از retry خودکار POST.
- [x] retry محدود برای GET در خطاهای موقت و rate limit.
- [x] بستن پاسخ `HTTPError` پس از خواندن بدنه خطا، از جمله در مسیر retry، برای جلوگیری از cleanup ضمنی منبع HTTP.
- [x] افزودن آزمون بررسی بسته‌شدن `HTTPError`.
- [x] شناسایی Workflow Run از طریق تطبیق دقیق Task ID و event؛ توقف در صورت تطبیق مبهم.
- [x] polling تا پایان اجرا یا timeout.
- [x] دریافت Artifact متعلق به Run شناسایی‌شده.
- [x] استخراج و اعتبارسنجی `runner-result.json` و تطبیق Task ID.
- [x] ایجاد CLI برای زنجیره dispatch، انتظار، بازیابی Artifact و اعتبارسنجی Result.
- [x] دریافت Token از `GITHUB_TOKEN` یا `GH_TOKEN` و عدم نوشتن آن در state یا log.
- [x] ردکردن Boolean به‌عنوان Workflow Run ID.

**تغییرات ثبت‌شده در شاخه dev:** اصلاح بستن HTTPError و آزمون مرتبط در commitهای کوتاه‌شده `c91bf09` و `06e66f9` (طبق تاریخچه pull محلی). نتیجه آزمون‌های پس از pull در بخش 5 ثبت شده است.

**محدودیت شواهد:** dispatch واقعی و بازیابی Artifact زنده هنوز اثبات نشده‌اند.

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
- [x] حذف مورد تکراری اجرای آزمون Dispatcher از فهرست باقی‌مانده MVP؛ نتایج اجرای بعدی در بخش 5 ثبت شدند.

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
- [x] اصلاح Workflow؛ commit گزارش‌شده: `6a0816c52c448a3583f09a8169c0668e66762a81`.

**محدودیت شواهد:** این ثبت‌ها اجرای زنده Workflow را اثبات نمی‌کنند. بررسی قبلی API تعداد صفر Run را نشان می‌داد؛ بنابراین dispatch واقعی و Artifact زنده اثبات نشده‌اند.

## 10. بازبینی مستندات

- [x] تعریف نقش مستقل MVP، Job Done، README و Roadmap.
- [x] حذف تکرار فهرست کارهای باقی‌مانده از اسناد غیر از MVP.
- [x] تفکیک سابقه پیاده‌سازی از شواهد اجرای آزمون و پذیرش عملی.
- [x] اصلاح فهرست MVP برای نگه‌داشتن فقط فعالیت‌های تأییدنشده و معیارهای پذیرش.

## 11. بازبینی نهایی قرارداد و گزارش آزمون — 2026-12-18

- [x] دریافت مستقیم نسخه‌های فعلی Schema، Runner، Dispatcher، CLI، Workflow و آزمون‌های مرتبط از GitHub شاخه `dev` و بازبینی تطبیقی آن‌ها.
- [x] شناسایی شکاف اعتبارسنجی: مقدار Boolean می‌توانست به‌دلیل زیرکلاس بودن `bool` از `int` به‌عنوان Workflow Run ID پذیرفته شود.
- [x] اصلاح `wait_for_completion` و `retrieve_result` برای ردکردن Boolean، شناسه غیرصحیح و شناسه غیرمثبت پیش از درخواست API؛ commit کامل `a9397338f5d9adf312f796db2db54ff131cc945b`.
- [x] افزودن دو آزمون regression برای مسیر polling و دریافت Artifact؛ commit کامل `e0a7f78c25f6f5111f0517fabda7482b8b8492f2`.
- [x] ثبت گزارش پایدار `doc/test-report-2026-12-18.md`؛ commit کامل `850ab712194381738ccad1fa86e24f1886f69142`.

**محدودیت تاریخی آزمون (رفع‌شده):** در زمان ثبت این بخش، اجرای آزمون‌ها روی HEAD جدید هنوز انجام نشده بود. این محدودیت با اجرای 47 آزمون و آزمون مستقل Symlink که در بخش 12 ثبت شده، برطرف شد. اجرای زنده GitHub Actions و Artifact واقعی همچنان اثبات نشده‌اند.


## 12. تکمیل پذیرش محلی روی dev — 2026-12-18

- [x] کاربر با `git pull --ff-only origin dev` شاخه محلی را از `06e66f9` تا `d55d415` fast-forward کرد.
- [x] اجرای `python -m unittest discover -s tests -v` روی کد به‌روزشده: 47 آزمون، صفر شکست، یک Skip، نتیجه نهایی `OK (skipped=1)`.
- [x] علت Skip: آزمون Symlink در اجرای عادی ویندوز به‌دلیل `WinError 1314` و نبود privilege لازم قابل اجرا نبود.
- [x] اجرای جداگانه `python -m unittest discover -s tests -p "test_runner.py" -k symlink -v` در PowerShell با دسترسی Administrator: یک آزمون موفق، صفر شکست و صفر Skip.
- [x] در خروجی ارسالی هیچ `ResourceWarning` دیده نشد.
- [x] گزارش پایدار با نتایج و محدودیت‌ها در `doc/test-report-2026-12-18.md` به‌روزرسانی شد.
- [x] بخش A سند MVP تکمیل شد.

**مبنای شواهد:** خروجی کامل دستورات در پیام کاربر ارائه شده است. این نتایج آزمون محلی‌اند و اجرای GitHub Actions، dispatch واقعی یا دریافت Artifact واقعی را ثابت نمی‌کنند.

## 13. گروه ۱ — پذیرش محلی قرارداد، Runner و Dispatcher — 2026-12-18

- [x] بازبینی نهایی Schema، Runner، Dispatcher و Workflow از روی GitHub شاخه `dev`؛ اصلاح اعتبارسنجی Workflow Run ID و افزودن آزمون‌های regression.
- [x] اجرای کامل آزمون‌ها روی HEAD به‌روزشده: 47 آزمون، صفر شکست و یک Skip ناشی از محدودیت مجوز Symlink در اجرای عادی Windows.
- [x] تعیین تکلیف `ResourceWarning`: اصلاح بستن پاسخ `HTTPError` در مسیر retry و آزمون مرتبط؛ در خروجی اجرای نهایی هیچ `ResourceWarning` مشاهده نشد.
- [x] اجرای مستقل آزمون Symlink با دسترسی Administrator: یک آزمون موفق، بدون شکست و بدون Skip؛ مسیر خارج از checkout رد شد.
- [x] ثبت گزارش پایدار نتایج و محدودیت شواهد در `doc/test-report-2026-12-18.md`.

**نتیجه:** گروه ۱ تکمیل شد. شواهد آن محلی هستند و اجرای زنده GitHub Actions، dispatch واقعی یا بازیابی Artifact را اثبات نمی‌کنند. جزئیات اجرای آزمون و تاریخچه اصلاحات در بخش‌های 5، 6، 11 و 12 همین سند ثبت شده‌اند.
