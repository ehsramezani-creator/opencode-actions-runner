# Job Done — ثبت کارهای تکمیل‌شده

این سند سوابق کارهایی را نگه می‌دارد که پیاده‌سازی یا مستندسازی آن‌ها در مخزن انجام شده است. ثبت یک مورد در این سند به معنی موفقیت آزمون، اجرای واقعی GitHub Actions یا پذیرش نهایی MVP نیست؛ وضعیت اثبات عملی هر مورد صریحاً جدا شده است.

**مخزن:** `ehsramezani-creator/opencode-actions-runner`  
**شاخه ثبت تغییرات:** `mvp/dispatcher-retrieval`  
**Pull Request:** [#1 — Implement MVP dispatcher and result retrieval](https://github.com/ehsramezani-creator/opencode-actions-runner/pull/1)  
**مبنای ثبت:** تغییرات موجود در شاخه توسعه تا 2026-12-18.

## 1. قرارداد Task و Result

- [x] تعریف قرارداد ماشینی Task و Result در `protocol/task-schema.json`.
- [x] تعریف فیلدهای اصلی Task شامل `task_id`، `source_repository`، `source_ref`، `profile` و `working_directory` اختیاری.
- [x] تعریف وضعیت‌های Result شامل `succeeded`، `failed` و `timed_out`.
- [x] تعریف ساختار اطلاعات خروجی، خطا و شناسه Task در Result.

## 2. Runner و کنترل‌های ایمنی

- [x] پیاده‌سازی Runner در `runner/execute.py` برای اجرای پروفایل‌های ثابت `python-unittest` و `python-pytest`.
- [x] ردکردن فیلدهای ناشناخته Task.
- [x] اعتبارسنجی نوع و مقدار فیلدهای Task، از جمله ref و working directory.
- [x] اصلاح اعتبارسنجی `source_repository` در Dispatcher و Runner برای ردکردن شناسه‌های traversal مانند `../outside`؛ افزودن آزمون regression متناظر در `tests/test_runner.py`.
- [x] جلوگیری از خروج working directory از محدوده checkout.
- [x] محدودکردن مخازن قابل checkout با `ALLOWED_SOURCE_REPOSITORIES` و fail-closed بودن در صورت نبود یا خالی بودن allowlist.
- [x] محدودکردن مدت اجرای تست و اندازه خروجی ذخیره‌شده.
- [x] ساخت Result ساختاریافته برای موفقیت، شکست، timeout و خطاهای قابل مدیریت.
- [x] حفظ task_id در Result خطا در صورت قابل استخراج بودن؛ در خطاهای پیش از استخراج Task مقدار آن می‌تواند null باشد.
- [x] محدودکردن متن خطا.
- [x] محدودسازی مجوز Workflow به `contents: read`.
- [x] تنظیم checkout با `persist-credentials: false`.
- [x] pin کردن Actionهای استفاده‌شده به SHA مشخص.
- [x] تولید Artifact شامل `runner-result.json` برای نتیجه اجرا.

## 3. Generic GitHub Actions Workflow

- [x] ایجاد Workflow عمومی `.github/workflows/task-runner.yml` با رویداد `repository_dispatch` و event type برابر `task.requested`.
- [x] اتصال payload دریافتی به Runner و پروفایل‌های مجاز.
- [x] نام‌گذاری Workflow Run بر مبنای Task ID برای امکان تطبیق دقیق Run و Task.
- [x] اجرای آزمون‌های داخلی Runner و Dispatcher پیش از پردازش Task.
- [x] تولید Result ساختاریافته برای شکست آزمون‌های داخلی و خطاهای setup قابل مدیریت.
- [x] بارگذاری Artifact نتیجه با نام مبتنی بر Run ID.

## 4. آزمون‌های خودکار — کد آزمون‌ها نوشته شده است

- [x] افزودن `tests/test_runner.py` برای اعتبارسنجی Task، allowlist، ref/path traversal، timeout و محدودیت خروجی.
- [x] افزودن `tests/test_dispatcher.py` برای اعتبارسنجی Task/Result، تولید شناسه، جلوگیری از dispatch تکراری، correlation، polling، خطاهای API و بازیابی Artifact.
- [x] افزودن سناریوهای Artifact مفقود یا خراب و جلوگیری از retry خودکار POST در وضعیت پاسخ نامشخص.

**وضعیت اجرا:** آزمون‌ها نوشته شده‌اند، اما تا تاریخ این ثبت، اجرای موفق آن‌ها با خروجی واقعی ثبت نشده است. بنابراین این مورد فقط تکمیل کدنویسی آزمون‌ها را نشان می‌دهد.

## 5. Task Dispatcher و CLI — پیاده‌سازی اولیه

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

**وضعیت اثبات:** پیاده‌سازی اولیه کد شده است؛ تماس واقعی با GitHub API، dispatch واقعی و بازیابی Artifact واقعی هنوز اثبات نشده‌اند.

## 6. مستندات

- [x] ایجاد و نگهداری `doc/MVP.md` به‌عنوان مرجع محدوده و معیارهای پذیرش MVP.
- [x] ثبت قانون منع گسترش محدوده MVP در ابتدای سند MVP.
- [x] مستندسازی معماری، پیش‌نیازهای allowlist، مجوز Token و روش استفاده از CLI در `doc/README.md`.
- [x] تفکیک قابلیت‌های پس از MVP در `doc/ROADMAP.md`.
- [x] ثبت محدودیت شواهد و تفکیک «کدنویسی انجام‌شده» از «آزمون/اجرای اثبات‌شده».

## 7. پیکربندی GitHub — تکمیل‌شده

- [x] ایجاد Repository Variable با نام `ALLOWED_SOURCE_REPOSITORIES` در مخزن `ehsramezani-creator/opencode-actions-runner` و بخش `Settings → Secrets and variables → Actions → Variables`.
- [x] تأیید تصویری نام متغیر و مقدار `ehsramezani-creator/opencode-actions-lab` در 2026-12-18.

**محدودیت شواهد:** مقدار از تصویر ارائه‌شده توسط کاربر تأیید شده است؛ خواندن مستقیم مقدار از GitHub API انجام نشده و کارکرد متغیر هنوز با dispatch واقعی آزمایش نشده است. این مورد فقط پیکربندی‌شده محسوب می‌شود، نه اجرای تأییدشده.

## 8. مواردی که عمداً در این سند Done محسوب نمی‌شوند

موارد زیر هنوز تکمیل یا اثبات نشده‌اند و باید فقط در `doc/MVP.md` به‌عنوان کار باقی‌مانده و معیار پذیرش دنبال شوند:

- [ ] اجرای آزمون‌های خودکار و ثبت نتیجه موفق/ناموفق آن‌ها.
- [ ] اجرای واقعی Workflow برای سناریوهای موفق و ناموفق.
- [ ] اثبات تولید و دریافت Artifact واقعی.
- [ ] اثبات کامل correlation میان Task ID و Workflow Run ID با اجرای زنده.
- [ ] اتصال Dispatcher به‌عنوان ابزار قابل فراخوانی در OpenCode؛ نسخه و runtime هدف هنوز تأیید نشده است.
- [ ] اجرای End-to-End از OpenCode تا GitHub Actions و بازگشت نتیجه معتبر به OpenCode.

## 9. قاعده نگهداری وضعیت

- این سند مرجع سوابق پیاده‌سازی و مستندات تکمیل‌شده است؛ موارد بالا نباید دوباره به‌عنوان کار کدنویسیِ انجام‌نشده در چک‌لیست‌های دیگر تکرار شوند.
- `doc/MVP.md` فقط معیارهای پذیرش و کارهای واقعاً باقی‌مانده را نگه می‌دارد.
- شرح فنی لازم برای فهم و استفاده از سیستم می‌تواند در README باقی بماند؛ متن توضیحی README به‌خودی‌خود چک‌لیست کار باقی‌مانده نیست.
- هیچ موردی صرفاً به دلیل نوشته‌شدن کد، آزمون یا Workflow، «اجرا و تأییدشده» تلقی نمی‌شود.
