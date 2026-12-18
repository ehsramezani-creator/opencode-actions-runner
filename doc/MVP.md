# OpenCode Actions Runner — MVP

> **مرجع واحد:** این سند فقط محدوده، معیارهای پذیرش و کارهای واقعاً باقی‌مانده MVP را نگه می‌دارد؛ کارهای تکمیل‌شده در فهرست آن درج نمی‌شوند و سوابق و شواهدشان فقط در [jobdone.md](jobdone.md) ثبت می‌شود. قابلیت جدیدی به محدوده MVP اضافه نمی‌شود.

## 1. هدف و معماری

اثبات چرخه‌ای واقعی که در آن OpenCode یک وظیفه پشتیبانی‌شده را صریحاً به GitHub Actions واگذار کند، نتیجه همان اجرا را دریافت و اعتبارسنجی کند و درخواست اصلی را ادامه دهد.

`OpenCode → MCP stdio bridge → Task Dispatcher → GitHub API → Generic Workflow → Runner → Result Artifact → OpenCode`

سناریوی MVP اجرای آزمون‌های Python از checkout یک مخزن مجاز GitHub با یک Workflow عمومی است. تشخیص خودکار وظایف قابل‌انتقال و انتخاب خودکار Local/Cloud خارج از MVP است.

## 2. کارهای باقی‌مانده

### D. اتصال صریح به OpenCode

- [x] از نشست تعاملی OpenCode، یک Task کوچک با profile ثابت `python-unittest` از مخزن مجاز `ehsramezani-creator/opencode-actions-lab` و شاخه `run` dispatch شد؛ همان Task با `get_python_task_result` پیگیری و Result و Artifact متناظر دریافت و اعتبارسنجی شدند. شواهد کامل در بخش 33 سند `jobdone.md` ثبت شده‌اند.
- [x] OpenCode پس از دریافت شناسه Task، در ادامه همان جریان کاری ابزار دریافت نتیجه را فراخوانی کرد؛ تطبیق `task_id`، `workflow_run_id` و وضعیت Result تأیید شد.

**پذیرش:** فراخوانی واقعی هر دو ابزار MCP از نشست OpenCode، دریافت Result معتبر و ادامه جریان کاری همان Task اثبات شد.

### E. آزمون End-to-End

- [ ] اجرای زنجیره موجود ChatGPT → Issue → Local Agent → OpenCode.
- [ ] اثبات اتصال اجرای محلی OpenCode به Dispatcher و اجرای Workflow ابری در همان زنجیره.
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
