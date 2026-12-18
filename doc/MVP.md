# OpenCode Actions Runner — MVP

> **مرجع واحد:** این سند فقط محدوده، معیارهای پذیرش و کارهای واقعاً باقی‌مانده MVP را نگه می‌دارد؛ کارهای تکمیل‌شده در فهرست آن درج نمی‌شوند و سوابق و شواهدشان فقط در [jobdone.md](jobdone.md) ثبت می‌شود. قابلیت جدیدی به محدوده MVP اضافه نمی‌شود.

## 1. هدف و معماری

اثبات چرخه‌ای واقعی که در آن OpenCode یک وظیفه پشتیبانی‌شده را صریحاً به GitHub Actions واگذار کند، نتیجه همان اجرا را دریافت و اعتبارسنجی کند و درخواست اصلی را ادامه دهد.

`OpenCode → MCP stdio bridge → Task Dispatcher → GitHub API → Generic Workflow → Runner → Result Artifact → OpenCode`

سناریوی MVP اجرای آزمون‌های Python از checkout یک مخزن مجاز GitHub با یک Workflow عمومی است. تشخیص خودکار وظایف قابل‌انتقال و انتخاب خودکار Local/Cloud خارج از MVP است.

## 2. کارهای باقی‌مانده

### D. اتصال صریح به OpenCode

- [x] تعیین و ثبت نسخه و runtime هدف: OpenCode CLI `2.5.1` و Python `3.14.7` (نسخه‌های گزارش‌شده از محیط محلی کاربر؛ ثبت‌شده در 2026-12-18).
- [x] فراهم‌کردن و پیکربندی MCP stdio bridge در OpenCode محلی؛ در 2026-12-18 سرور `actions-runner` با `opencode mcp list` در وضعیت `connected` تأیید شد و سرور موجود `browse` نیز حفظ و متصل ماند.
- [ ] تأیید اینکه هر دو ابزار `dispatch_python_task` و `get_python_task_result` در نشست تعاملی OpenCode در دسترس مدل هستند؛ اتصال Server به‌تنهایی این موضوع را اثبات نمی‌کند.
- [ ] واگذاری صریح یک Task پشتیبانی‌شده از OpenCode، دریافت Result معتبر و ادامه همان درخواست؛ هنوز dispatch از ابزار MCP و ادامه درخواست در همان نشست انجام نشده است.
- [ ] ادامه همان درخواست OpenCode بر اساس نتیجه دریافتی؛ هنوز در نشست واقعی OpenCode اثبات نشده است.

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
