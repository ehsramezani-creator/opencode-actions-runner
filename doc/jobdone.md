# Job Done — سوابق کارهای تکمیل‌شده

این سند سابقه پیاده‌سازی و تغییرات دارای شاهد را نگه می‌دارد. وجود کد یا آزمون به معنی اجرای زنده، پذیرش عملی یا ادغام در شاخه پیش‌فرض نیست.

**مخزن:** `ehsramezani-creator/opencode-actions-runner`  
**آخرین بازبینی اسناد و کد:** 2026-12-20  
**مرجع یگانه وضعیت پروژه، کارهای باز پذیرش و مسیر توسعه:** [ROADMAP.md](ROADMAP.md)

> سندهای پیشین `MVP.md` و `ROADMAP.md` در نسخه جاری در یک مرجع واحد ادغام شده‌اند. اشاره‌های `MVP.md` در شرح بخش‌های تاریخی، نام سندی را نشان می‌دهند که در زمان ثبت آن بخش وجود داشته است.

## وضعیت جاری و قاعده تقدم سوابق

- گروه‌های ۱، ۲ و ۳ تکمیل شده‌اند؛ شواهد گروه ۲ در بخش ۱۵ و شواهد تکمیل آزمون‌های عملی Dispatcher در بخش‌های ۱۶ تا ۲۹ ثبت شده‌اند. هیچ کار بازی در گروه ۳ باقی نمانده است.
- گروه‌های ۱، ۲، ۳ و D تکمیل شده‌اند. شواهد گروه D شامل اتصال و کشف ابزارهای MCP (بخش‌های ۳۰ و ۳۱) و اجرای واقعی موفق از نشست OpenCode، دریافت Result و Artifact معتبر (بخش ۳۳) است.
- زنجیره End-to-End در Issue #43 در سطح یکپارچه‌سازی واقعی موفق بود؛ بااین‌حال، Workflow اجراشده از شاخه پیش‌فرض `main` با head SHA برابر `eaa0e63a583050a09fa311869081d386339bd702` بود. اختلاف‌های اختصاصی Workflow و Schema در `dev` در `ROADMAP.md` به‌عنوان بررسی باقی‌مانده ثبت شده‌اند؛ بنابراین این Run به‌تنهایی پذیرش End-to-End شاخه `dev` را ثابت نمی‌کند.
- فهرست یگانه کارهای باز پذیرش و مسیر توسعه فقط در `ROADMAP.md` نگهداری می‌شود. بخش‌های قدیمی‌تر این سند گزارش وضعیت در زمان ثبت خود هستند؛ هرجا وضعیت تاریخی با شواهد جدیدتر تعارض دارد، آخرین بخش دارای شواهد مرجع وضعیت نهایی است.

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

**وضعیت در زمان ثبت این بخش:** دو `repository_dispatch` واقعی و دریافت Artifactهای متناظر انجام شده بود، اما هر دو پروفایل با نبود تست قابل‌کشف شکست خوردند. این وضعیت بعداً در بخش ۱۵ با اجرای موفق هر دو پروفایل و سناریوهای دیگر تکمیل شد.

## 7. پیکربندی GitHub

- [x] ایجاد Repository Variable با نام `ALLOWED_SOURCE_REPOSITORIES` در مخزن `ehsramezani-creator/opencode-actions-runner`.
- [x] تأیید تصویری نام متغیر و مقدار نمونه `ehsramezani-creator/opencode-actions-lab` در 2026-12-18.

**وضعیت شواهد:** خواندن API در 2026-12-18 تعداد یک مخزن مجاز را نشان داد. لاگ اجرای واقعی نیز checkout موفق مخزن `ehsramezani-creator/opencode-actions-lab` از شاخه `main` را تأیید کرد. جزئیات دو dispatch در بخش 14 آمده است.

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

**یادداشت تاریخی:** در زمان ثبت این بخش هنوز اجرای زنده انجام نشده بود. این وضعیت با شواهد جدید بخش 14 به‌روزرسانی شده است.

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

**محدودیت تاریخی آزمون (رفع‌شده):** در زمان ثبت این بخش، اجرای آزمون‌ها روی HEAD جدید هنوز انجام نشده بود. این محدودیت با اجرای 47 آزمون و آزمون مستقل Symlink که در بخش ۱۲ ثبت شده، برطرف شد. در همان مقطع اجرای زنده GitHub Actions و Artifact واقعی هنوز اثبات نشده بود؛ شواهد زنده بعدی در بخش ۱۵ ثبت شده‌اند.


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

## 14. اجرای واقعی GitHub Actions و بررسی Artifactها — 2026-12-18

- [x] خواندن مستقیم فایل‌های `MVP.md`، `jobdone.md`، Workflow، Schema، Runner و Dispatcher از شاخه `dev` برای آماده‌سازی آزمون زنده.
- [x] خواندن مقدار پیکربندی Allowlist از API در اجرای کاربر: یک مخزن مجاز گزارش شد. مقدار مخزن از لاگ checkout اجرای واقعی تأیید شد: `ehsramezani-creator/opencode-actions-lab`.
- [x] ارسال دو رویداد واقعی `repository_dispatch` با event type برابر `task.requested`:
  - پروفایل `python-unittest`: Run ID `50334622360`، Task ID `group2-python-unittest-7e825dea`.
  - پروفایل `python-pytest`: Run ID `50334712916`، Task ID `group2-python-pytest-cdfef987`.
- [x] بررسی مستقیم Jobها و لاگ‌ها از GitHub: self-testهای Runner، اعتبارسنجی Task و checkout مخزن مجاز در هر دو اجرا موفق بودند؛ نصب pytest نیز در اجرای pytest موفق بود.
- [x] دریافت Artifactهای متناظر از GitHub:
  - Run `50334622360`: Artifact ID `17242264414`، نام `task-result-50334622360`، SHA-256 برابر `10f5c62d2b378d70e0c85c8128079513004e6204dfe85f6664e5f37ad071ba07`.
  - Run `50334712916`: Artifact ID `17243052435`، نام `task-result-50334712916`، SHA-256 برابر `438ef40ce7711a5078dc13ee72440b4c291e4997776a67500f18003a3bbea7b0`.
- [x] بازکردن ZIP هر دو Artifact و بررسی محتوای `runner-result.json`: هر دو JSON معتبر بودند و Task ID، پروفایل و وضعیت متناظر را داشتند.
- [x] نتیجه unittest: `status=failed`، `exit_code=5`، خروجی `Ran 0 tests`؛ هیچ تستی در مخزن منبع کشف نشد.
- [x] نتیجه pytest: `status=failed`، `exit_code=5`، خروجی `no tests ran`؛ هیچ تستی در مخزن منبع کشف نشد.
- [x] بررسی درخت کامل مخزن منبع در GitHub: پوشه `tests/` فقط فایل‌های PowerShell با پسوند `.ps1` دارد و فایل Python قابل‌کشف برای دو پروفایل Runner در درخت مخزن دیده نشد.

**نتیجه دقیق:** مسیر واقعی dispatch، اجرای Workflow، checkout منبع، ساخت Artifact، دانلود و اعتبارسنجی JSON برای هر دو پروفایل اثبات شد. اما اجرای موفق هیچ‌یک از دو پروفایل اثبات نشد؛ هر دو به‌علت نبود تست قابل‌کشف در مخزن منبع با exit code 5 شکست خوردند.

**وضعیت در زمان ثبت این بخش (تاریخی):** اجرای موفق unittest و pytest با منبع دارای تست‌های واقعی و سناریوهای شکست، payload نامعتبر، checkout ناموفق و timeout هنوز اجرا یا اثبات نشده بودند. این وضعیت بعداً با اجرای واقعی هفت سناریو و بررسی Artifactها در بخش ۱۵ تکمیل شد؛ این یادداشت تاریخی، وضعیت جاری نیست.


## 15. گروه ۲ — اجرای واقعی GitHub Actions و آزمون سناریوهای پذیرش — 2026-12-18

این بخش جدیدترین شواهد واقعی Group 2 را ثبت می‌کند و وضعیت تاریخی بخش 14 را تکمیل می‌کند. در این دور، منبع آزمون شاخه `run` از مخزن `ehsramezani-creator/opencode-actions-lab` استفاده شد.

### پیکربندی و دو اجرای موفق

- [x] بررسی مستقیم مقدار `ALLOWED_SOURCE_REPOSITORIES`؛ مقدار شامل `ehsramezani-creator/opencode-actions-lab` بود.
- [x] ارسال واقعی `repository_dispatch` به Workflow شاخه پیش‌فرض مخزن Runner.
- [x] اجرای موفق `python-unittest`: Run ID `50338474017`، Job ID `155284435713`، Artifact ID `17244644865`؛ نتیجه Artifact برابر `succeeded` و exit code برابر 0، یک تست موفق.
- [x] اجرای موفق `python-pytest`: Run ID `50338484466`، Job ID `155284471378`، Artifact ID `17243789432`؛ نتیجه Artifact برابر `succeeded` و exit code برابر 0، یک تست موفق.
- [x] دریافت و بررسی محتوای `runner-result.json` در هر دو Artifact موفق.

### پنج اجرای واقعی ناموفق

تمام پنج Workflow با وضعیت نهایی `completed / failure` پایان یافتند:

| سناریو | Task ID | Run ID | Job ID | Artifact ID |
|---|---|---:|---:|---:|
| شکست تست — unittest | `group2-fail-unittest-20261218163228` | `50339126706` | `155286656492` | `17246715020` |
| شکست تست — pytest | `group2-fail-pytest-20261218163228` | `50339134252` | `155286681490` | `17246700667` |
| payload نامعتبر | `group2-invalid-payload-20261218163228` | `50339137682` | `155286692136` | `17245586621` |
| خطای checkout | `group2-checkout-failure-20261218163228` | `50339137336` | `155286691117` | `17246320632` |
| timeout | `group2-timeout-20261218163228` | `50339141240` | `155286705593` | `17246137269` |

- [x] شکست عمدی تست در unittest و pytest اجرا شد؛ هر دو مسیر اجرای Task و بارگذاری Artifact را طی کردند و در مرحله نهایی Mark failed execution به شکست Workflow منجر شدند.
- [x] payload نامعتبر پیش از checkout و اجرای Task در مرحله Validate رد شد؛ ثبت و بارگذاری Result انجام شد.
- [x] checkout ناموفق مخزن منبع ثبت شد؛ مسیر ثبت خطای setup و بارگذاری Result اجرا شد.
- [x] timeout واقعی Runner با پیام `Execution exceeded the 600-second task timeout` و exit code برابر 124 در لاگ Job تأیید شد.
- [x] Artifact timeout دانلود و JSON آن بررسی شد: `status=timed_out`، `duration_seconds=600.102`، `task_id` مطابق Task ارسالی و متن خطای timeout.

### بررسی نهایی چهار Artifact باقی‌مانده

هر چهار ZIP مستقیماً از GitHub Actions دریافت، باز و فایل `runner-result.json` داخل آن‌ها parse شد. هر ZIP دقیقاً شامل همین فایل بود و هر چهار JSON معتبر بودند:

- [x] unittest failure — Artifact ID `17246715020`، Task ID برابر `group2-fail-unittest-20261218163228`، وضعیت `failed`، exit code برابر 1، مدت 0.051 ثانیه؛ خروجی حاوی شکست عمدی `Intentional Group 2 failure test` و گزارش `Ran 1 test` بود.
- [x] pytest failure — Artifact ID `17246700667`، Task ID برابر `group2-fail-pytest-20261218163228`، وضعیت `failed`، exit code برابر 1، مدت 0.174 ثانیه؛ خروجی حاوی همان شکست عمدی و گزارش `1 failed` بود.
- [x] invalid payload — Artifact ID `17245586621`، `task_id=null`، وضعیت `failed`، مدت 0؛ خطا دقیقاً `TaskError: Unknown task field(s): unexpected_field` بود. این نتیجه با رد payload نامعتبر پیش از اجرای Task سازگار است.
- [x] checkout failure — Artifact ID `17246320632`، Task ID برابر `group2-checkout-failure-20261218163228`، وضعیت `failed`، مدت 0؛ خطا `Source checkout or dependency setup failed before task execution.` بود. این نتیجه با شکست checkout/setup پیش از اجرای Task سازگار است.

**نتیجه نهایی گروه ۲:** محتوای JSON هر چهار Artifact با سناریوی متناظر تطبیق داده شد. همراه با دو Artifact موفق و Artifact timeout که بالاتر ثبت شده‌اند، دریافت و بررسی تمام هفت Artifact این دور آزمون کامل است. تمام موارد گروه ۲ در MVP تکمیل شده‌اند.

## 16. گروه ۳ — آزمون عملی Dispatcher (بخش انجام‌شده) — 2026-12-18

- [x] اجرای آزمون‌های خودکار Dispatcher روی شاخه محلی `dev`: فرمان `python -m unittest discover -s tests -p "test_dispatcher.py" -v` با 27 آزمون موفق، صفر شکست و Exit code برابر 0 پایان یافت.
- [x] اجرای واقعی CLI با Task ID برابر `group3-unittest-dfcf26c45db1` و درخواست `repository_dispatch` به مخزن `ehsramezani-creator/opencode-actions-runner`.
- [x] تأیید مستقیم GitHub برای Run متناظر: Run ID `50346157483`، عنوان `Task group3-unittest-dfcf26c45db1`، رویداد `repository_dispatch`، وضعیت `completed` و نتیجه `success`. بنابراین Task ID به Run یکتا متصل شد.
- [x] تأیید وجود Artifact همان Run: نام `task-result-50346157483`، Artifact ID `17248771518`، وضعیت غیرمنقضی؛ اندازه 408 بایت و digest گزارش‌شده GitHub برابر `sha256:e34a1e9aa62195f2d0e170995471ff38050f684b8d778cb1cde5e66058192012`.

**وضعیت تاریخی این اجرا:** CLI در آن زمان با Exit code برابر 2 و خطای HTTP 401 از سرویس ذخیره‌سازی Artifact متوقف شد (`InvalidAuthenticationInfo`). این مشکل بعداً با اصلاح Redirect و اجرای موفق CLI و دریافت Result در بخش ۱۹ برطرف و تأیید شد؛ سپس ثبت State نیز در بخش ۲۱ تأیید شد. جزئیات این بند صرفاً سابقه عیب‌یابی است.

**پوشش آزمون خودکار موجود، نه پذیرش عملی زنده:**
- آزمون‌های unit برای Artifact مفقود و ZIP خراب موجود و در اجرای 27 آزمونی بالا موفق بودند.
- آزمون‌های unit برای timeout انتظار Run و timeout انتظار تکمیل نیز موفق بودند.
- این آزمون‌ها اجرای زنده سناریوهای Artifact مفقود/خراب یا timeout را ثابت نمی‌کنند.
- در زمان ثبت این بخش، اجرای زنده Result ناموفق و لغو Workflow از طریق Dispatcher انجام نشده بود و مسیر لغو نیز وجود نداشت. افزودن مسیر لغو در بخش ۱۸ ثبت شده؛ وضعیت نهایی آزمون زنده لغو در بخش ۲۱ و MVP مشخص شده است.

**نتیجه در زمان ثبت بخش ۱۶:** dispatch زنده و تطبیق Task ID/Run ID اثبات شده بود؛ دریافت Artifact و سایر سناریوها آن زمان باز بودند. این وضعیت با بخش‌های ۱۷ تا ۲۱ به‌روزرسانی شده است.

## 17. بازیابی و اعتبارسنجی Artifact اجرای زنده Dispatcher — 2026-12-18

- [x] بازیابی Artifact متعلق به Run موجود بدون ارسال مجدد `repository_dispatch`: Run ID `50346157483`، Artifact ID `17248771518`، نام `task-result-50346157483`.
- [x] دریافت ZIP از endpoint دانلود Artifact گیت‌هاب؛ اندازه فایل 408 بایت و SHA-256 برابر `e34a1e9aa62195f2d0e170995471ff38050f684b8d778cb1cde5e66058192012` که با digest اعلام‌شده GitHub مطابقت داشت.
- [x] بازکردن ZIP؛ تنها فایل موجود `runner-result.json` بود.
- [x] parse موفق JSON و اعتبارسنجی مقادیر کلیدی: Task ID برابر `group3-unittest-dfcf26c45db1`، مخزن منبع `ehsramezani-creator/opencode-actions-lab`، ref برابر `run`، profile برابر `python-unittest`، وضعیت `succeeded` و exit code برابر 0.

**محدودیت در زمان ثبت بخش ۱۷:** بازیابی این Artifact از مسیر دانلود GitHub انجام شد، نه CLI محلی. خطای 401 بعداً با اجرای موفق CLI در بخش ۱۹ رفع و تأیید شد. این بازیابی هیچ dispatch جدیدی ایجاد نکرد.

**وضعیت در زمان ثبت بخش ۱۷:** آزمون زنده failure، timeout، Artifact مفقود/خراب و لغو که مستقیماً از CLI/Dispatcher آغاز شوند هنوز اثبات نشده بودند. مسیر cancel در بخش ۱۸ اضافه شد و مسیر موفق Dispatcher و ثبت State در بخش‌های ۱۹ تا ۲۱ تکمیل شد. پس از اجرای زنده Failure در بخش ۲۲، فقط timeout، Artifact مفقود/خراب و لغو واقعی Run از سناریوهای خطای Dispatcher باز مانده‌اند.

## 18. اصلاح مسیر Redirect و افزودن فرمان لغو Dispatcher — 2026-12-18

- [x] اصلاح `dispatcher/client.py`: Redirect بین‌مبدأیی از GitHub API به محل ذخیره‌سازی Artifact دیگر نباید هدرهای `Authorization` یا `Proxy-Authorization` را منتقل کند؛ Redirect هم‌مبدأ رفتار عادی خود را حفظ می‌کند.
- [x] افزودن آزمون واحد برای اطمینان از حذف Authorization در Redirect بین‌مبدأیی.
- [x] افزودن `cancel_run(run_id)` با اعتبارسنجی شناسه و فراخوانی endpoint لغو GitHub Actions.
- [x] افزودن گزینه CLI برابر `--cancel-run-id`؛ این مسیر لغو را درخواست می‌کند و Task جدید dispatch نمی‌کند.
- [x] افزودن آزمون واحد برای endpoint لغو و رد شناسه Boolean.
- [x] بازخوانی مستقیم هر سه فایل تغییرکرده از GitHub شاخه `dev` پس از ثبت commitها.

**Commitها:**
- `dispatcher/client.py`: `0c4e962882899c9c596208bd39feda4cbda80e1b`
- `dispatcher/cli.py`: `1116b85208732f451e2351ad551371aad3d795aa`
- `tests/test_dispatcher.py`: `c9e2869a3d0a371f72a71e86df1f641961e4569e`

**محدودیت شواهد در زمان ثبت بخش ۱۸:** کد و آزمون‌ها ثبت و readback شده بودند، اما اجرای آزمون‌های جدید و اجرای زنده CLI هنوز انجام نشده بود. اجرای موفق CLI بعداً در بخش ۱۹ و آزمون‌های محلی و تأیید State در بخش ۲۱ ثبت شدند. لغو واقعی و دیگر سناریوهای خطای زنده همچنان بازند.


## 19. اجرای CLI پس از اصلاح Redirect و دریافت Result — 2026-12-18

- [x] دریافت به‌روزرسانی شاخه `dev` در محیط محلی با `git pull --ff-only origin dev`؛ HEAD محلی به `fc08b00` fast-forward شد.
- [x] اجرای آزمون‌های Dispatcher پس از اصلاح Redirect و افزودن لغو: 29 آزمون، صفر شکست، Exit code برابر 0. این اجرا شامل آزمون حذف Authorization در Redirect بین‌مبدأیی و آزمون واحد endpoint لغو نیز بود.
- [x] اجرای واقعی CLI با Task ID برابر `group3-cli-redirect-fix-20261218` و رویداد `repository_dispatch`؛ CLI اجرای کامل خود را بدون خطا به پایان رساند.
- [x] تطبیق Run: ID برابر `50349596776`، عنوان `Task group3-cli-redirect-fix-20261218`، رویداد `repository_dispatch`، وضعیت `completed` و نتیجه `success`.
- [x] تأیید Artifact همان Run: ID برابر `17250855430`، نام `task-result-50349596776`، اندازه 412 بایت، غیرمنقضی؛ digest برابر `sha256:f58873fc131a5701156a8213acb96a109fc5f32e7836976bdcb5b7d4e99b86cb`.
- [x] خروجی CLI حاوی Result معتبر بود: Task ID مطابق، وضعیت `succeeded`، exit code برابر 0 و یک تست موفق در خروجی Runner.

**ناهماهنگی کشف‌شده در زمان ثبت بخش ۱۹ (رفع‌شده):** در JSON چاپ‌شده CLI، شیء `task.status` همچنان `in_progress` بود، درحالی‌که Workflow و Result موفق بودند. اصلاح ثبت State در بخش ۲۰ انجام شد و اجرای محلی و بررسی Run موجود در بخش ۲۱ آن را تأیید کرد.

**موارد باز در زمان ثبت بخش ۱۹:** اجرای failure و timeout از خود Dispatcher، آزمون زنده Artifact مفقود/خراب و لغو واقعی Run فعال. آزمون‌های واحد جایگزین آزمون زنده نیستند. مسیر موفق CLI در بخش ۲۱ تکمیل شده، اما در آن زمان این سناریوها باز بودند؛ اجرای زنده Failure بعداً در بخش ۲۲ تکمیل شد و موارد باز جاری فقط در `ROADMAP.md` فهرست شده‌اند.
## 20. اصلاح ثبت وضعیت نهایی Task در Dispatcher — 2026-12-18

- [x] اصلاح `dispatcher/client.py`: پس از مشاهده وضعیت `completed` در GitHub Actions، وضعیت Task محلی به `completed` تغییر می‌کند و `workflow_conclusion` و `completed_at` نیز در فایل State ذخیره می‌شوند.
- [x] افزودن `record_result` برای ثبت `result_status` پس از دریافت و اعتبارسنجی Result؛ تطبیق Task ID بین State و Result پیش از ذخیره کنترل می‌شود.
- [x] اصلاح `dispatcher/cli.py` برای ارسال State به مرحله انتظار تکمیل و ثبت وضعیت Result پس از بازیابی Artifact.
- [x] افزودن دو آزمون Regression برای ذخیره وضعیت نهایی Workflow و Result و رد Task ID نامنطبق.
- [x] بازخوانی مستقیم فایل‌های تغییرکرده از GitHub شاخه `dev`.

**Commitها:**
- `dispatcher/client.py`: `13307411fbb17b1aab509d57d303e6d6a683029c`
- `dispatcher/cli.py`: `de34f8415eeaa8b4a858f0c94eb729e00ca9162a`
- `tests/test_dispatcher.py`: `c0f5a289ba52be78a67a0086a5e3b8643fc6ffaf`

**محدودیت شواهد در زمان ثبت بخش ۲۰:** آزمون‌های Regression هنوز در محیط محلی اجرا نشده بودند و هیچ Workflow یا Task زنده جدیدی ارسال نشده بود. این محدودیت با اجرای 31 آزمون Dispatcher و بررسی Run موجود که در بخش ۲۱ ثبت شده، برطرف شد.

## 21. تکمیل آزمون محلی و تأیید ثبت وضعیت Dispatcher — 2026-12-18

- [x] دریافت تغییرات شاخه `dev` در محیط محلی با `git pull --ff-only origin dev`؛ به‌روزرسانی با Fast-forward تا commit `0121b9e`.
- [x] اجرای `python -m unittest discover -s tests -p "test_dispatcher.py" -v`: تعداد 31 آزمون، صفر شکست و نتیجه `OK`.
- [x] دو آزمون Regression جدید نیز در همین اجرا موفق شدند:
  - `test_wait_for_completion_persists_final_workflow_state`
  - `test_record_result_persists_result_status_and_checks_task_id`
- [x] بررسی مجدد اجرای موجود با Task ID برابر `group3-cli-redirect-fix-20261218` و Run ID ذخیره‌شده؛ اجرای جدیدی از Workflow یا `repository_dispatch` ارسال نشد.
- [x] دریافت وضعیت نهایی همان Run از GitHub و بازیابی/اعتبارسنجی Result؛ خروجی واقعی:
  - `workflow_status=completed`
  - `workflow_conclusion=success`
  - `result_status=succeeded`
- [x] تأیید شد که اصلاح ثبت وضعیت نهایی Task و Result در State در اجرای واقعی روی Run قبلی کار می‌کند و ناهماهنگی ثبت‌شده در بخش 19 رفع شده است.

**مبنای شواهد:** خروجی کامل PowerShell در پیام کاربر ارائه شد. آزمون‌ها روی کد pull‌شده از شاخه `dev` اجرا شدند. بررسی زنده صرفاً Run موجود را خواند و هیچ Dispatch یا Workflow جدیدی ایجاد نکرد.

**وضعیت گروه ۳ پس از این تأیید:** مسیر موفق CLI/Dispatcher، تطبیق Task ID و Run ID، دریافت Artifact همان Run، اعتبارسنجی Result و ثبت State نهایی تکمیل شده‌اند. در آن زمان سناریوهای زنده Result ناموفق، timeout، Artifact مفقود/خراب و لغو واقعی Run باز بودند؛ Result ناموفق بعداً در بخش ۲۲ با اجرای واقعی CLI تأیید شد. موارد باز جاری فقط در `doc/ROADMAP.md` باقی مانده‌اند. آزمون‌های واحد این مسیرها جایگزین پذیرش زنده نیستند.


## 22. آزمون زنده Result ناموفق از CLI/Dispatcher — 2026-12-18

- [x] اجرای واقعی CLI با Task ID برابر `group3-failure-20261218211057`؛ منبع مجاز `ehsramezani-creator/opencode-actions-lab`، ref برابر `main`، پروفایل `python-unittest` و مسیر کاری عمداً ناموجود.
- [x] تطبیق Task با Run همان اجرا: Run ID برابر `50352067009`، عنوان `Task group3-failure-20261218211057`، رویداد `repository_dispatch`، وضعیت `completed` و conclusion برابر `failure`.
- [x] CLI نتیجه را دریافت و parse کرد؛ Task state برابر `completed` و `result_status=failed` بود. Result شامل `status=failed`، `duration_seconds=0.0` و خطای `FileNotFoundError` برای working directory ناموجود بود.
- [x] بررسی مستقل Artifactهای همان Run از GitHub: Artifact ID برابر `17250989858`، نام `task-result-50352067009`، اندازه 405 بایت، `expired=false` و digest برابر `sha256:20b8c3b4d400f09534f085301267cf7cd931adb4f88b30040c9d6be34c729d79`.
- [x] تأیید Job همان Run: Job با نام `run-task` به conclusion برابر `failure` رسید؛ مرحله `Upload execution result` موفق بود و مرحله `Mark failed execution` شکست مورد انتظار را ثبت کرد.
- [x] هیچ Artifact یا Run قبلی دستکاری نشد؛ این آزمون یک Task و Run مستقل ایجاد کرد.

**نکته تاریخی:** در State چاپ‌شده، فیلد `completed_at` مقدار `null` داشت. منشأ این مقدار و اصلاح کد در بخش ۲۳ بررسی شده است؛ تأیید اجرای زنده اصلاح در بخش ۲۵ ثبت شده است.

**وضعیت تاریخی در زمان ثبت بخش ۲۲:** مسیر موفق و مسیر زنده Result ناموفق از CLI اثبات شده بودند؛ آزمون زنده timeout، Artifact مفقود/خراب و لغو واقعی Run در آن مقطع باز بودند. این موارد بعداً به‌ترتیب در بخش‌های ۲۶ و ۲۷ تکمیل شدند؛ وضعیت جاری فقط در ابتدای این سند و `ROADMAP.md` آمده است.


## 23. بررسی ناهماهنگی completed_at — 2026-12-18

- [x] دریافت مستقیم شیء Workflow Run شماره `50352067009` از GitHub REST API.
- [x] تأیید وضعیت همان Run: `status=completed`، `conclusion=failure` و `updated_at=2026-12-18T17:41:38Z`.
- [x] مشخص شد پاسخ API خود Workflow Run فیلد `completed_at` را نداشت؛ بنابراین نسخه قبلی `wait_for_completion` مقدار `None` را در State ذخیره کرده بود.
- [x] بررسی endpoint مربوط به Jobs نشان داد Job با ID `155331658841` مقدار `completed_at=2026-12-18T17:41:37Z` دارد.
- [x] در commit `7717aa386c5c3ca6532ba343060a5bd3c9e85b3d` کد اصلاح شد تا در نبود timestamp در Run، زمان تکمیل آخرین Job تکمیل‌شده را از endpoint Jobs استخراج کند.
- [x] در commit `741dc131f03ebe723f309fa641e4cc3e7d90ccd3` آزمون regression برای fallback و ذخیره timestamp اضافه شد.
- [x] کاربر کد `dev` را pull کرد و اجرای محلی `python -m unittest discover -s tests -p "test_dispatcher.py" -v` را با 32 آزمون موفق، صفر شکست و `OK` گزارش کرد؛ آزمون `test_wait_for_completion_uses_latest_job_timestamp_when_run_omits_it` نیز موفق بود.

**نتیجه بررسی در زمان ثبت این بخش:** علت `null` مشخص و مسیر اصلاح‌شده با آزمون واحد پوشش داده شد؛ readback زنده در آن زمان هنوز انجام نشده بود. این readback بعداً در بخش ۲۵ با موفقیت ثبت شد. `updated_at` به‌عنوان جایگزین timestamp استفاده نمی‌شود.


## 24. آزمون محلی اصلاح completed_at — 2026-12-18

- [x] کاربر شاخه محلی `dev` را با `git pull --ff-only origin dev` تا commit `741dc13` fast-forward کرد.
- [x] اجرای `python -m unittest discover -s tests -p "test_dispatcher.py" -v`: تعداد 32 آزمون، صفر شکست و نتیجه `OK`.
- [x] آزمون `test_wait_for_completion_uses_latest_job_timestamp_when_run_omits_it` موفق شد؛ زمان آخرین Job تکمیل‌شده در پاسخ متد و State ذخیره‌شده بررسی شد.

**وضعیت نهایی این اصلاح:** علت ناهماهنگی مشخص شد؛ اصلاح کد با آزمون واحد و سپس readback زنده همان Run تأیید شد. جزئیات تأیید زنده در بخش ۲۵ ثبت شده است. این مورد تکمیل‌شده است و در فهرست MVP قرار ندارد.

## 25. تأیید زنده اصلاح completed_at — 2026-12-18

- [x] اجرای نسخه به‌روزشده Dispatcher روی همان Run موجود `50352067009` با State موقت در یک پوشه موقت؛ فایل State اصلی تغییر داده نشد.
- [x] احراز هویت با Token نشست GitHub CLI از طریق متغیر محیطی `GITHUB_TOKEN`؛ Token چاپ یا در State/log ذخیره نشد و متغیر پس از اجرا پاک شد.
- [x] متد `wait_for_completion` مقدار `Run completed_at` را از Jobهای تکمیل‌شده بازیابی کرد: `2026-12-18T17:41:37Z`.
- [x] مقدار ذخیره‌شده در State موقت نیز دقیقاً برابر `2026-12-18T17:41:37Z` بود.
- [x] اجرای جدید یا `repository_dispatch` ارسال نشد؛ Run موجود صرفاً خوانده شد.

**نتیجه:** اصلاح `completed_at` در سطح کد، آزمون واحد 32تایی و readback زنده روی Run واقعی تأیید شده است. این مورد تکمیل‌شده است و در فهرست کارهای باز `ROADMAP.md` باقی نمی‌ماند.


## 26. آزمون زنده Timeout از CLI/Dispatcher — 2026-12-18

- [x] اجرای واقعی CLI با Task ID برابر `group2-timeout-group3-dispatcher-20261218-01`، مخزن منبع `ehsramezani-creator/opencode-actions-lab`، ref برابر `run` و پروفایل `python-unittest`.
- [x] تطبیق Task با Workflow Run دقیق: Run ID برابر `50354093812`، رویداد `repository_dispatch`، عنوان Task مطابق شناسه درخواست، وضعیت `completed` و conclusion برابر `failure`.
- [x] خروجی CLI نشان داد Task به وضعیت `completed` رسید و `result_status=timed_out` ثبت شد؛ زمان پایان `2026-12-18T18:02:20Z` بود.
- [x] Result همان Run دریافت شد: `status=timed_out`، `duration_seconds=600.05` و خطای `Execution exceeded the 600-second task timeout`.
- [x] Artifact همان Run در GitHub پیدا شد: Artifact ID برابر `17253226742`، نام `task-result-50354093812`، اندازه 410 بایت، `expired=false` و digest برابر `sha256:da312a39b61d1478c7bc8eff0619978eee460834f2cb047a37af5e970815f2a4`.
- [x] Artifact دانلود شد و ZIP آن بررسی شد؛ دقیقاً فایل `runner-result.json` موجود بود و محتوای آن با Result چاپ‌شده توسط CLI تطبیق داشت.
- [x] Job همان Run بررسی شد: `run-task` با conclusion برابر `failure`؛ مرحله `Execute task` completed، مرحله `Upload execution result` موفق و مرحله `Mark failed execution` شکست مورد انتظار داشت.
- [x] CLI با exit code برابر 1 پایان یافت که برای Result ناموفق `timed_out` مورد انتظار است.
- [x] هیچ Run یا Artifact قبلی تغییر یا حذف نشد.

**نتیجه:** آزمون زنده Timeout از CLI/Dispatcher با اجرای واقعی 600 ثانیه‌ای، Result صحیح و Artifact متناظر همان Run تأیید شد. این مورد از کارهای باقی‌مانده حذف و فقط در این سند ثبت می‌شود.

## 27. آزمون زنده Artifact مفقود از CLI/Dispatcher — 2026-12-18

- [x] اجرای مستقل از CLI/Dispatcher با Task ID برابر `group3-missing-artifact-60dd86d37b28`؛ مخزن منبع `ehsramezani-creator/opencode-actions-lab`، ref برابر `run` و پروفایل `python-unittest`.
- [x] تطبیق Task با Workflow Run دقیق: Run ID برابر `50357707041`، وضعیت `completed` و conclusion برابر `success`.
- [x] شناسایی دقیق Artifact متعلق به همان Run: Artifact ID برابر `17254246343` و نام `task-result-50357707041`.
- [x] حذف فقط Artifact همین Run آزمایشی از طریق GitHub API؛ درخواست GET بعدی برای Artifact ID مذکور پاسخ `404` داد و حذف تأیید شد.
- [x] اجرای `retrieve_result` در Dispatcher پس از حذف؛ Dispatcher با خطای مورد انتظار `Expected exactly one non-expired artifact named task-result-50357707041` نبودن Artifact را تشخیص داد.
- [x] هیچ Run یا Artifact دیگری حذف یا تغییر داده نشد.

**نتیجه:** سناریوی زنده Artifact مفقود از مسیر CLI/Dispatcher اثبات شد. در زمان ثبت این بخش، آزمون زنده Artifact خراب و لغو واقعی Run باقی بودند؛ لغو واقعی بعداً در بخش ۲۸ تکمیل شد و تنها آزمون زنده Artifact خراب از گروه ۳ باقی است.


## 28. آزمون زنده لغو Run از CLI/Dispatcher — 2026-12-18

- [x] اجرای Task مستقل با شناسه `group3-cancel-454162c6fb2b4494b1b8c5e80e5b2437` از محیط محلی روی شاخه `dev`؛ منبع مجاز `ehsramezani-creator/opencode-actions-lab`، ref برابر `run` و profile برابر `python-unittest`.
- [x] Dispatcher شناسه Run متناظر را دریافت کرد: `50359349583`. شناسه در PowerShell به نوع `[long]` تبدیل شد تا محدودیت Int32 رخ ندهد.
- [x] پیش از لغو، وضعیت همان Run بررسی شد و در وضعیت فعال قرار داشت؛ سپس فرمان واقعی `python -m dispatcher.cli --cancel-run-id 50359349583` اجرا شد.
- [x] خروجی CLI تأیید کرد درخواست لغو برای همان Run ارسال شده است: `status=cancel_requested`.
- [x] readback مستقیم GitHub REST API نتیجه نهایی را تأیید کرد: Run شماره `50359349583` با `status=completed` و `conclusion=cancelled`؛ Job `run-task` با ID `155357013192` نیز `completed/cancelled` شد.
- [x] خروجی PowerShell نیز نتیجه `SUCCESS` و `Conclusion: cancelled` را گزارش کرد. State آزمایش در مسیر موقت محلی نگه داشته شد؛ Token در پایان از محیط حذف شد.
- [x] Run قبلی `50358200025` و سایر Runها هدف لغو قرار نگرفتند؛ فقط Run جدید و متعلق به همین Task لغو شد.

**نتیجه:** لغو واقعی Run از مسیر CLI/Dispatcher، همراه با کنترل شناسه دقیق و تأیید نهایی GitHub، اثبات شد. این مورد از فهرست کارهای باقی‌مانده MVP حذف شده است.


## 29. آزمون زنده تشخیص Artifact خراب در مسیر دریافت CLI/Dispatcher — 2026-12-18

- [x] اجرای مستقل CLI/Dispatcher با Task ID برابر `group3-corrupt-300d63c8102e4c7a8fd7a6d5c2aaa0e6`.
- [x] Workflow متناظر با Run ID برابر `50360208053` اجرا شد و GitHub نتیجه `completed/success` را گزارش کرد.
- [x] Artifact همان Run در مسیر عادی دریافت CLI درخواست شد؛ لایه تزریق آزمایش محلی، پاسخ ZIP دریافتی را پیش از تحویل به Dispatcher عمداً ناقص کرد. نشانگر `corruption-applied.txt` ایجاد شد و تزریق خرابی تأیید گردید.
- [x] Dispatcher محتوای دریافتی را به‌عنوان ZIP نامعتبر تشخیص داد؛ stderr واقعی CLI برابر بود با: `{"error": "Artifact ZIP or runner-result.json is invalid: File is not a zip file"}`.
- [x] CLI با Exit Code برابر 2 خارج شد؛ این نتیجه با خطای اعتبارسنجی/بازیابی Artifact مورد انتظار مطابقت داشت.
- [x] شواهد محلی در مسیر `C:\Users\ehsra\AppData\Local\Temp\opencode-corrupt-artifact-3b9aacd7e9464800961f51aedf65c2de` نگهداری شد.

**محدوده دقیق اثبات:** این آزمون، اجرای واقعی Workflow و مسیر واقعی درخواست/دریافت Artifact از CLI را پوشش داد؛ اما خرابی در پاسخ ZIP در محیط محلی و با monkey-patch کنترل‌شده `GitHubActionsClient._request` تزریق شد. بایت‌های Artifact ذخیره‌شده در GitHub تغییر نکردند و ادعایی مبنی بر خراب‌شدن Artifact در مخزن GitHub وجود ندارد. این روش محدودیت تغییرناپذیری Artifactهای آپلودشده را دور نمی‌زند.

**نتیجه:** تشخیص Artifact خراب در مسیر دریافت CLI/Dispatcher با یک Run مستقل اثبات شد. آزمون زنده مسیرهای خطای Dispatcher در محدوده گروه ۳ تکمیل است؛ موارد بعدی در بخش‌های اتصال صریح OpenCode و End-to-End دنبال می‌شوند.


## 30. آماده‌سازی اتصال محلی OpenCode و راهنمای فعال‌سازی MCP — 2026-12-18

**وضعیت تاریخی:** موارد این بخش صرفاً آماده‌سازی و اتصال MCP را ثبت می‌کنند. عبارت‌های این بخش درباره باقی‌ماندن آزمون عملی در MVP مربوط به زمان ثبت بوده و با تکمیل گروه D در بخش 33 منسوخ شده‌اند؛ وضعیت جاری فقط در ابتدای سند آمده است.

- [x] کاربر خروجی اجرای محلی python -m unittest discover -s tests -v را ارائه کرد: 59 آزمون اجراشده، صفر شکست و یک Skip؛ نتیجه OK (skipped=1).
- [x] هفت آزمون MCP نیز در همان اجرا موفق شدند. Skip مربوط به آزمون Symlink و محدودیت Windows با خطای WinError 1314 در اجرای عادی بود؛ این Skip شکست آزمون محسوب نمی‌شود.
- [x] تنظیمات واقعی $HOME\.config\opencode\opencode.json از محیط کاربر خوانده شد. سرور موجود browse حفظ شد و تنظیمات actions-runner به mcp.servers افزوده شد.
- [x] کاربر خروجی opencode mcp list را ارائه کرد که هر دو سرور actions-runner و browse را connected گزارش می‌کرد.
- [x] راهنمای doc/opencode-mcp.md با چک‌لیست مرحله‌ای آماده‌سازی محیط، پیکربندی، شروع احراز هویت‌شده OpenCode، بررسی اتصال، کشف ابزارها و آزمون عملی کنترل‌شده تکمیل شد.

**مرز شواهد:** اتصال MCP Server در CLI تأیید شده است؛ اما این نتیجه به‌تنهایی اثبات نمی‌کند که ابزارها در نشست تعاملی مدل قابل فراخوانی‌اند. تا زمان این ثبت، هیچ Dispatch جدیدی از MCP انجام نشده و اجرای Workflow ناشی از این مرحله گزارش نشده است. آزمون عملی و ادامه همان درخواست در سند وضعیت پروژه ثبت شده بود؛ وضعیت جاری در `ROADMAP.md` نگهداری می‌شود.


## 31. تأیید شناسایی ابزارهای MCP در نشست تعاملی OpenCode — 2026-12-18

**وضعیت تاریخی:** این بخش فقط کشف ابزارها را در زمان ثبت اثبات می‌کند. عبارت آن درباره باقی‌ماندن فراخوانی عملی در MVP یک وضعیت تاریخی است و با شواهد تکمیل گروه D در بخش 33 جایگزین شده است.

- [x] کاربر در نشست تعاملی OpenCode درخواست فهرست‌کردن ابزارهای سرور `actions-runner` را بدون فراخوانی ابزار اجرا کرد.
- [x] خروجی OpenCode وجود دو ابزار را در فهرست ابزارهای در دسترس مدل تأیید کرد: `dispatch_python_task` برای ارسال Task با profile ثابت و `get_python_task_result` برای دریافت نتیجه با `task_id`.
- [x] خروجی صریحاً اعلام کرد هیچ ابزاری فراخوانی یا اجرا نشده است؛ در این مرحله هیچ Task یا Workflow جدیدی dispatch نشد.
- [x] محدودیت‌های گزارش‌شده نیز با طراحی MCP سازگارند: اجرای Shell دلخواه و لغو Task از طریق این سرور ارائه نمی‌شود.

**نتیجه:** دو ابزار MCP نه‌فقط در وضعیت Server متصل‌اند، بلکه در نشست تعاملی OpenCode نیز برای مدل قابل مشاهده‌اند. این مرحله، کشف ابزارها را تکمیل می‌کند؛ اما قابلیت فراخوانی موفق، Dispatch واقعی، دریافت Artifact/Result و ادامه درخواست اصلی هنوز اثبات نشده و در `ROADMAP.md` ثبت شده است.


## 32. تأیید کاربر برای نخستین آزمون عملی MCP — 2026-12-18

**وضعیت تاریخی:** چک‌باکس باز و توضیحات این بخش وضعیت پیش از اجرای آزمایش را نشان می‌دهند، نه وضعیت جاری. آزمون عملی بعداً در بخش 33 با موفقیت انجام و ثبت شد؛ بنابراین این بخش فقط سابقه تأیید اولیه است و نباید به‌عنوان کار باقی‌مانده تفسیر شود.

- [x] کاربر اجرای یک Task آزمایشی کوچک را برای آزمون عملی اتصال OpenCode به Actions Runner صریحاً تأیید کرد.
- [x] محدوده مجاز این تأیید، اجرای یک Task مستقل و کوچک از طریق ابزار `dispatch_python_task` در نشست محلی OpenCode و سپس پیگیری همان شناسه با `get_python_task_result` است.
- [x] در زمان ثبت این بخش، فراخوانی واقعی هنوز انجام نشده بود؛ این گزاره فقط وضعیت تاریخی پیش از اجرای بخش 33 را ثبت می‌کند و کار باز جاری نیست.

**محدودیت اجرا:** ابزارهای این نشست ChatGPT امکان فراخوانی مستقیم MCP Server محلیِ پیکربندی‌شده در OpenCode کاربر را نمی‌دهند. بنابراین از اینجا Dispatch انجام نشده و هیچ Run ID، Artifact یا Result جدیدی وجود ندارد. اجرای واقعی باید در نشست OpenCode محلی انجام و خروجی آن برای ثبت شواهد ارائه شود.


## 33. آزمون عملی موفق اتصال OpenCode به Dispatcher و دریافت Result Artifact — 2026-12-18

- [x] پس از رفع مشکل انتقال Token به فرایند MCP با Wrapper محلی `%LOCALAPPDATA%\\OpenCode\\actions-runner-mcp.cmd`، آزمون دریافت Token با `GitHubActionsClient` موفق شد. Token از `gh auth token` هنگام شروع Wrapper گرفته می‌شود؛ مقدار Token در فایل تنظیمات یا log ثبت نشد.
- [x] در نشست تعاملی OpenCode نسخه `2.5.1`، هر دو سرور MCP یعنی `actions-runner` و `browse` وضعیت Connected داشتند.
- [x] ابزار `dispatch_python_task` دقیقاً یک‌بار فراخوانی شد؛ هیچ retry انجام نشد و Task ID برابر `task-33a44bfce4c84177962882bdff8f7093` برگشت.
- [x] پارامترهای Dispatch: مخزن منبع `ehsramezani-creator/opencode-actions-lab`، شاخه `run` و profile برابر `python-unittest`. هیچ فایل یا شاخه‌ای در مخزن منبع تغییر نکرد.
- [x] ابزار `get_python_task_result` برای همان Task ID فراخوانی شد؛ Task جدیدی dispatch نشد.
- [x] Workflow در مخزن Runner با Run ID برابر `50374211981`، وضعیت `completed` و conclusion برابر `success` پایان یافت. Job با نام `run-task` نیز `completed/success` بود.
- [x] Artifact متناظر در GitHub پیدا شد: Artifact ID برابر `17261950103`، نام `task-result-50374211981`، اندازه 422 بایت، `expired=false` و digest اعلام‌شده GitHub برابر `sha256:e9373781d5e5f7b0ecea0a9a7b997a9879858d3a73ce448522630d6bbc21b3e9`.
- [x] Artifact از GitHub دانلود و ZIP آن مستقلاً بررسی شد؛ تنها فایل `runner-result.json` در آن وجود داشت. SHA-256 محتوای فایل استخراج‌شده برابر `c71ace14416223ef5c34c8a62bee5e8b87112b4adf99532b9681376f2e409a9f` بود.
- [x] محتوای Result با درخواست تطبیق داشت: همان `task_id`، همان source repository/ref/profile، وضعیت `succeeded`، `exit_code=0` و `duration_seconds=0.048`.
- [x] خروجی آزمون داخل Result: `Ran 1 test` و `OK`.
- [x] تطبیق مستقل GitHub API نیز Run، conclusion، Job و Artifact را تأیید کرد؛ هیچ Task دیگری ایجاد نشد.

**نتیجه در زمان ثبت این بخش (2026-12-18):** Dispatch واقعی از OpenCode، دریافت نتیجه همان Task و بازیابی و اعتبارسنجی Artifact متناظر موفق بود. گروه D تکمیل شد. گروه E در آن تاریخ هنوز باز بود؛ پذیرش یکپارچه‌سازی بعدی در بخش 35 ثبت شده و محدودیت مربوط به اختلاف‌های شاخه `dev` در `ROADMAP.md` آمده است.


## 34. آزمون مشاهده ابزارهای MCP در نشست فرزند OpenCode مستقل — 2026-12-20

- [x] در محیط Windows / PowerShell 7.7.1، فایل اجرایی مستقیم OpenCode CLI نسخه 2.5.1 شناسایی و نسخه آن تأیید شد.
- [x] از checkout محلی شاخه `run` در مخزن `opencode-actions-lab`، فرمان فرزند با همان الگوی اجرایی Local Agent اجرا شد: `run --standalone --agent build --model opencode/deepseek-v4.1-flash-free`.
- [x] نشست فرزند، هر دو ابزار سرور `actions-runner` را با نام‌های MCP اصلی `dispatch_python_task` و `get_python_task_result` و شرح/پارامترهایشان گزارش کرد.
- [x] دستور تشخیصی صریحاً فراخوانی ابزارها، Dispatch، Shell و تغییر فایل را ممنوع کرده بود؛ خروجی نیز اعلام کرد هیچ ابزاری فراخوانی نشده است.
- [x] در همین محیط، فرمان PowerShell با نام `opencode` به `C:\Users\ehsra\AppData\Local\CommandWrappers\opencode.cmd` resolve شد و `opencode mcp list` عبارت `No MCP servers configured` را برگرداند؛ اجرای مستقیم `%APPDATA%\ai.opencode.desktop\cli\2.5.1-x64\opencode-cli.exe mcp list` در مقابل `actions-runner connected` را گزارش کرد.
- [x] در نشست تعاملی OpenCode نیز سرور Connected و دو ابزار قابل مشاهده بودند. در رابط OpenCode نام‌ها با پیشوند سرور نمایش داده شدند: `actions-runner_dispatch_python_task` و `actions-runner_get_python_task_result`.

**مرز شواهد:** این آزمون، اتصال و قابل‌مشاهده‌بودن ابزارها در یک نشست تعاملی و یک اجرای تشخیصی فرزند `--standalone` را ثابت می‌کند. خود اسکریپت Local Agent برای Issue اجرا نشد؛ هیچ Dispatch یا Workflow Run جدیدی ایجاد نشد؛ دریافت Artifact در این آزمون انجام نشد. این توصیف فقط وضعیت زمان ثبت بخش ۳۴ است. با اجرای واقعی Issue #43 و شواهد بخش ۳۵، گروه E بعداً تکمیل شد و چک‌لیست آن از `MVP.md` خارج شد.
## 35. پذیرش واقعی End-to-End از ChatGPT تا GitHub Actions و انتشار نتیجه — 2026-12-20

- [x] درخواست از طریق GitHub Issue شماره `43` در مخزن `ehsramezani-creator/opencode-actions-lab` و شاخه `run` وارد زنجیره شد.
- [x] اجرای Security Preflight در محیط Windows با اسکریپت `local-agent/Test-OpenCodeSecurity.ps1` و پارامترهای صریح `-RepoPath` و `-OpenCodeCli` با نتیجه `SECURITY_PREFLIGHT=PASS` پایان یافت.
- [x] پس از تأیید صریح `SEND`، Local Agent درخواست را دوباره اعتبارسنجی و OpenCode CLI نسخه 2.5.1 را با مدل رایگان پیکربندی‌شده `opencode/deepseek-v4.1-flash-free` اجرا کرد.
- [x] OpenCode ابزار MCP مربوط به Dispatch را دقیقاً یک‌بار فراخوانی کرد. Task ID: `d3908d31-64ea-4f6f-a74c-8c6bdd8266e2`.
- [x] پارامترهای Task: منبع `ehsramezani-creator/opencode-actions-lab`، ref برابر `run`، profile برابر `python-unittest` و working directory برابر `.`.
- [x] OpenCode نتیجه را با ابزار MCP دریافت کرد؛ هفت فراخوانی polling با همان Task ID انجام شد و Task دیگری dispatch نشد.
- [x] GitHub Actions Run متناظر با شناسه `50543864595` با نتیجه `success` پایان یافت؛ API readback نشان داد Workflow از شاخه Runner `main` و head SHA برابر `eaa0e63a583050a09fa311869081d386339bd702` اجرا شده است. Job با نام `run-task` و مراحل checkout، setup، self-test، اعتبارسنجی Task، checkout مخزن مجاز، اجرای Task و بارگذاری Artifact موفق بودند.
- [x] خروجی آزمون واقعی: `test_runner_acceptance ... ok`، یک آزمون اجراشده و نتیجه `OK`، با exit code برابر 0.
- [x] Artifact همان Run مستقلاً از GitHub تأیید شد: ID برابر `17332131619`، نام `task-result-50543864595`، اندازه 421 بایت، `expired=false` و SHA-256 برابر `41f7b705469565add4b981bc7a874654e1f688b0b3e282e46c13ec8ed41398e8`.
- [x] اجرای مدل، Dispatch، polling و دریافت نتیجه با تأیید `SEND` انجام شد؛ در این مرحله هیچ نتیجه‌ای به Issue منتشر نشد.
- [x] پس از تأیید جداگانه کاربر برای انتشار و ورود دقیق `PUBLISH`، اسکریپت `local-agent/Publish-ExecutionResult.ps1` نتیجه را در همان Issue منتشر کرد.
- [x] کامنت انتشار با ID برابر `7875328477` و marker شامل همان Issue و Attempt ID ایجاد شد؛ اسکریپت readback آن را تأیید کرد و محتوای کامنت نیز مستقلاً از GitHub خوانده شد.
- [x] هیچ تغییر کد یا انتشار مستقیم در مخزن منبع به‌عنوان بخشی از این آزمایش انجام نشد؛ مجوزهای `SEND` و `PUBLISH` جدا باقی ماندند.

**نتیجه پذیرش:** مسیر واقعی از Issue تا Local Agent، OpenCode، MCP، GitHub Actions، اجرای تست، دریافت و اعتبارسنجی نتیجه و انتشار جداگانه آن در همان Issue موفق بود. شناسه‌های اصلی این آزمایش عبارت‌اند از Issue `#43`، Task `d3908d31-64ea-4f6f-a74c-8c6bdd8266e2`، Workflow Run `50543864595` و کامنت `7875328477`.

**مرز ادعا:** این آزمایش یک سناریوی واقعی `python-unittest` را در زنجیره کامل اثبات می‌کند؛ به‌تنهایی پشتیبانی از زبان‌ها/پروفایل‌های دیگر، همه انواع پروژه، یا قابلیت‌های خارج از محدوده MVP را اثبات نمی‌کند. هیچ‌یک از تست‌های قبلاً تأییدشده برای این مستندسازی دوباره اجرا نشدند.

**محدودیت شاخه‌ای:** این اجرا، یکپارچگی MCP/Dispatcher محلی با Workflow مستقر روی `main` را ثابت می‌کند. در زمان بازبینی، فایل Workflow و Schema در `dev` با `main` یکسان نبودند؛ بنابراین این شاهد به‌تنهایی تغییرات اختصاصی `dev` را تأیید نمی‌کند. موارد دقیق در `ROADMAP.md` ثبت شده‌اند.
