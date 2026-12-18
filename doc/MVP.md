# OpenCode Actions Runner — MVP

> **مرجع واحد:** این سند فقط محدوده، معیارهای پذیرش و کارهای واقعاً باقی‌مانده MVP را نگه می‌دارد. سابقه پیاده‌سازی، commitها و نتایج اجرا در [jobdone.md](jobdone.md) ثبت می‌شوند. قابلیت جدیدی به محدوده MVP اضافه نمی‌شود.

## 1. هدف و معماری

اثبات چرخه‌ای واقعی که در آن OpenCode یک وظیفه پشتیبانی‌شده را صریحاً به GitHub Actions واگذار کند، نتیجه همان اجرا را دریافت و اعتبارسنجی کند و درخواست اصلی را ادامه دهد.

`OpenCode → Task Dispatcher → GitHub API → Generic Workflow → Runner → Result Artifact → OpenCode`

سناریوی MVP اجرای آزمون‌های Python از checkout یک مخزن مجاز GitHub با یک Workflow عمومی است. تشخیص خودکار وظایف قابل‌انتقال و انتخاب خودکار Local/Cloud خارج از MVP است.

## 2. کارهای باقی‌مانده

### A. پذیرش محلی قرارداد، Runner و Dispatcher

- [x] بازبینی ایستای تطبیق Schema، Runner، Dispatcher و Workflow روی GitHub شاخه `dev`؛ اصلاح اعتبارسنجی Boolean برای Workflow Run ID و افزودن آزمون‌های regression.
- [x] ثبت گزارش پایدار نتایج اجرای قبلی و محدودیت شواهد در [test-report-2026-12-18.md](test-report-2026-12-18.md).
- [ ] اجرای مجدد مجموعه کامل آزمون‌ها روی HEAD فعلی `dev`، شامل دو آزمون regression تازه؛ ثبت نتیجه نهایی.

**پذیرش:** اجرای کامل روی HEAD فعلی بدون شکست باشد؛ آزمون Symlink با مجوز لازم موفق باشد؛ هشدار شناخته‌شده تعیین تکلیف شده باشد و گزارش، commit دقیق آزموده‌شده را مشخص کند. اجرای ثبت‌شده قبلی مربوط به commit `06e66f9d41b6d2d287e26d7af9a92fe465c80840` است و جای اجرای مجدد روی HEAD فعلی را نمی‌گیرد.

### B. اثبات مستقل GitHub Actions

- [ ] بررسی مقدار فعلی Repository Variable با نام `ALLOWED_SOURCE_REPOSITORIES` بدون افشای مقدار حساس.
- [ ] ارسال مستقیم یک `repository_dispatch` معتبر و ثبت Run ID.
- [ ] اثبات اجرای موفق پروفایل‌های `python-unittest` و `python-pytest`.
- [ ] آزمایش شکست تست، payload نامعتبر، خطای checkout و timeout.
- [ ] دریافت و بررسی `runner-result.json` برای Runهای آزمایشی و ثبت شواهد.

**پذیرش:** سناریوهای موفق و ناموفق واقعاً در GitHub Actions اجرا شوند و Result/Artifact هر Run قابل بررسی باشد.

### C. اثبات عملی Dispatcher و دریافت نتیجه

- [ ] اجرای یک dispatch واقعی از طریق CLI/Dispatcher.
- [ ] اثبات اتصال یکتای Task ID به Run ID متناظر.
- [ ] اثبات دریافت Artifact از همان Run و اعتبارسنجی Result و Task ID.
- [ ] آزمایش Artifact مفقود/خراب، نتیجه ناموفق، timeout و لغو اجرا.

**پذیرش:** Dispatcher یک Task را ارسال کند، Run دقیق آن را پیدا کند و فقط Artifact همان Run را بپذیرد؛ مسیرهای خطا نیز نتیجه صریح بدهند.

### D. اتصال صریح به OpenCode

- [ ] تعیین و ثبت نسخه و runtime هدف OpenCode.
- [ ] فراهم‌کردن و پیکربندی راه فراخوانی CLI/Dispatcher و دریافت نتیجه از OpenCode.
- [ ] واگذاری صریح یک Task پشتیبانی‌شده از OpenCode و دریافت نتیجه معتبر.
- [ ] ادامه همان درخواست OpenCode بر اساس نتیجه دریافتی.

**پذیرش:** OpenCode بدون دخالت دستی در dispatch و retrieval، Task را واگذار کند و نتیجه معتبر را برای ادامه همان درخواست دریافت کند.

### E. آزمون End-to-End

- [ ] اجرای زنجیره موجود ChatGPT → Issue → Local Agent → OpenCode.
- [ ] واگذاری صریح Task از OpenCode به Dispatcher و اجرای Workflow.
- [ ] بازیابی و اعتبارسنجی Artifact و بازگرداندن نتیجه به OpenCode.
- [ ] ثبت شناسه‌ها، commitها و شواهد اجرای کامل و مسیر خطا.

**پذیرش نهایی:** یک چرخه واقعی و قابل بازبینی از ورود درخواست تا بازگشت نتیجه و ادامه درخواست OpenCode اثبات شود. موفقیت مستقل Workflow یا وجود کد Dispatcher به‌تنهایی کافی نیست.

## 3. قراردادها و محدودیت‌های ثابت MVP

- Task شامل `task_id`، `source_repository`، `source_ref`، `profile` و `working_directory` اختیاری است؛ فیلد ناشناخته رد می‌شود.
- مخزن منبع باید در Repository Variable با نام `ALLOWED_SOURCE_REPOSITORIES` مجاز باشد؛ نبود یا خالی بودن آن باید به رد درخواست منجر شود.
- پروفایل‌ها فقط `python-unittest` و `python-pytest` هستند؛ فرمان دلخواه پذیرفته نمی‌شود.
- timeout اجرای تست 600 ثانیه و timeout کل Job برابر 15 دقیقه است.
- وضعیت Result یکی از `succeeded`، `failed` و `timed_out` است.
- خروجی ذخیره‌شده حداکثر 30,000 نویسه است.
- Artifact نتیجه شامل `runner-result.json` است.
- Token فقط مجوزهای لازم را دارد و نباید در log یا state ذخیره شود.

## 4. خارج از محدوده

- تشخیص خودکار قابلیت انتقال و انتخاب خودکار Local/Cloud.
- انتقال workspace یا فایل‌های محلی دلخواه.
- زبان‌ها و پروفایل‌های فراتر از دو پروفایل Python.
- اجرای فرمان دلخواه.
- صف پیچیده، اجرای هم‌زمان پیشرفته و retry پیشرفته.
- ساخت Pull Request یا تغییر مستقیم مخزن منبع توسط Runner.
