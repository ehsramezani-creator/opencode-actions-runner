# OpenCode Actions Runner — MVP

> **قانون محدوده:** این سند تنها مرجع محدوده و معیارهای پذیرش MVP است. قابلیت یا مرحله جدیدی به آن اضافه نمی‌شود. اصلاح خطا و ابهام در همین محدوده مجاز است. ایده‌های خارج از محدوده فقط پس از پذیرش MVP در Roadmap بررسی می‌شوند.

## 1. هدف

اثبات یک چرخه واقعی که در آن OpenCode یک وظیفه قابل‌انتقال را صریحاً به GitHub Actions واگذار کند، نتیجه را از اجرای متناظر دریافت و اعتبارسنجی کند و سپس درخواست اصلی را ادامه دهد.

تشخیص خودکار وظایف قابل‌انتقال و انتخاب خودکار Local/Cloud خارج از MVP است.

## 2. محدوده و معماری

`OpenCode → Task Dispatcher → GitHub API → Generic Workflow → Runner → Result Artifact → OpenCode`

سناریوی اولیه، اجرای آزمون‌های Python از checkout یک مخزن مجاز GitHub است. فقط یک Workflow عمومی استفاده می‌شود.

| جزء | مسئولیت |
|---|---|
| Task/Result Protocol | قرارداد ورودی و خروجی |
| Generic Workflow | دریافت Task و راه‌اندازی Runner |
| Runner | اعتبارسنجی و اجرای پروفایل ثابت |
| Dispatcher | ارسال Task و یافتن Run متناظر |
| Result Retrieval | پیگیری Run، دریافت Artifact و اعتبارسنجی نتیجه |
| OpenCode integration | فراخوانی صریح و تحویل نتیجه برای ادامه درخواست |

## 3. وضعیت فعلی و مرز شواهد — بازبینی 2026-12-18

آخرین commit کد و قرارداد در شاخه `dev` برابر `115327ea9931f67cfb782068683bf74d065481d8` است. این commit آزمون تطبیق الگوی `source_repository` در Schema با اعتبارسنجی Runner را اضافه می‌کند.

| مورد | وضعیت و شاهد |
|---|---|
| Task/Result protocol | فایل `protocol/task-schema.json` در `dev` موجود است؛ وجود قرارداد به‌تنهایی اجرای end-to-end را ثابت نمی‌کند. |
| Runner | فایل `runner/execute.py` در `dev` موجود است و دو پروفایل ثابت را پیاده‌سازی می‌کند. |
| Runner و Dispatcher unit tests | آخرین اجرای محلی گزارش‌شده: `python -m unittest discover -s tests -v`؛ 44 آزمون، 43 موفق، صفر شکست و 1 skipped. این اجرا روی working tree محلی شامل 20 آزمون Runner از `dev` و 24 آزمون Dispatcher محلیِ untracked بوده است؛ آزمون Symlink به‌علت `WinError 1314` در آن اجرا skip شد. |
| خروجی حجیم آزمون | رشته‌های طولانی `x` خروجی عمدی آزمون سقف 30,000 نویسه هستند، نه خطای مجموعه آزمون. پیام‌های `2 tests failed` و timeout در خروجی بعضی تست‌ها، داده‌های شبیه‌سازی‌شده داخل تست‌های موفق‌اند؛ خود تست‌ها با `ok` پایان یافته‌اند. |
| Generic Workflow | فایل `.github/workflows/task-runner.yml` در `dev` موجود است؛ وجود فایل، اجرای موفق Workflow را اثبات نمی‌کند. |
| GitHub Actions runs | در بررسی API در 2026-12-18، برای شاخه `dev` تعداد Run برابر صفر گزارش شد. بنابراین اجرای واقعی و Artifact زنده تأیید نشده است. |
| Dispatcher و Result Retrieval | چهار فایل Dispatcher و `tests/test_dispatcher.py` در working tree محلی untracked هستند؛ 24 آزمون آن‌ها در اجرای محلی 44تایی وجود داشته است. در نسخه tracked شاخه `dev` نیستند و dispatch زنده/بازیابی Artifact اثبات نشده است. |
| Repository Variable | وجود نام و مقدار نمونه `ALLOWED_SOURCE_REPOSITORIES` قبلاً از تصویر کاربر تأیید شده؛ مقدار فعلی با API خوانده نشده و کارکرد آن در dispatch واقعی آزمایش نشده است. |
| OpenCode integration و E2E | اثبات نشده‌اند. |

**تفسیر شواهد:** «وجود کد»، «اجرای آزمون محلی»، «تنظیم متغیر»، «اجرای GitHub Actions» و «پذیرش E2E» مراحل متفاوت‌اند و جایگزین یکدیگر نیستند.

## 4. کارهای باقی‌مانده و معیارهای پذیرش

### مرحله ۱ — پذیرش قرارداد و Runner

Runner و آزمون‌های آن در نسخه tracked شاخه `dev` هستند. آزمون `test_source_repository_schema_matches_runner` نیز در commit `115327e` به `dev` اضافه شده است. Dispatcher و 24 آزمون آن در working tree محلی untracked هستند. آخرین اجرای محلی گزارش‌شده روی این working tree شامل 44 آزمون بود: 43 موفق، صفر شکست و 1 skipped؛ این عدد را نباید به‌عنوان اجرای صرفاً کد tracked شاخه `dev` تفسیر کرد.

- [x] اجرای کامل محلی `python -m unittest discover -s tests -v`: 44 آزمون، 43 موفق، صفر شکست و 1 skipped. آزمون Symlink به‌علت نبود مجوز ساخت Symlink (`WinError 1314`) در این اجرا skip شد؛ اجرای پیشین در PowerShell با دسترسی Administrator آن آزمون را با موفقیت گذرانده بود.
- [x] تطبیق الگوی `source_repository` در Schema با regex اعتبارسنجی Runner و آزمون مقادیر معتبر/نامعتبر (commit `115327e`).
- [ ] تکمیل بازبینی پوشش قرارداد، allowlist، ref، working directory، traversal، timeout، سقف خروجی و تمام حالت‌های Result.
- [ ] ثبت گزارش پایدار اجرای آزمون و هشدارها در مخزن/Artifact قابل ارجاع.

**معیار پذیرش:** مجموعه آزمون روی کد دقیقاً مورد پذیرش اجرا شود؛ هیچ آزمون ناموفق نباشد، موارد skipped توجیه و در محیط مناسب پوشش داده شوند و گزارش اجرا ثبت شود.

**بازبینی شرط‌های Workflow:** در فایل فعلی، مراحل اجرای Task دارای شرط `if` هستند و در GitHub Actions در نبود status-check function، شرط ضمنی `success()` نیز اعمال می‌شود. بنابراین پس از شکست checkout یا نصب وابستگی، مرحله Execute اجرا نمی‌شود؛ مرحله ثبت خطای checkout/setup با `always()` برای همین وضعیت تعریف شده است. در بازبینی ایستا، ایراد ادعاشده قبلی تأیید نشد و فعلاً اصلاح شرط Workflow لازم نیست. این نتیجه هنوز با اجرای واقعی Actions آزمایش نشده است.

### مرحله ۲ — اثبات مستقل GitHub Actions

- [ ] بررسی مقدار واقعی `ALLOWED_SOURCE_REPOSITORIES` در تنظیمات مخزن، بدون افشای اطلاعات حساس.
- [ ] ارسال یک `repository_dispatch` واقعی با Task معتبر به Workflow موجود در شاخه پیش‌فرض.
- [ ] اجرای موفق پروفایل `python-unittest`.
- [ ] اجرای موفق پروفایل `python-pytest`.
- [ ] آزمایش شکست تست، ورودی نامعتبر، خطای checkout و timeout.
- [ ] بررسی Result و Artifact واقعی؛ ثبت Run ID، Task ID و شواهد هر سناریو.

**معیار پذیرش:** سناریوهای موفق و ناموفق واقعاً اجرا شوند و Result/Artifact هر Run قابل بررسی باشد.

### مرحله ۳ — پذیرش Task Dispatcher

پیاده‌سازی اولیه در PR #1 قرار داشت؛ PR در 2026-12-18 بسته و بدون Merge شد و شاخه آن حذف شده است. چهار فایل Dispatcher در محیط محلی بازیابی شده‌اند، اما در نسخه tracked شاخه `dev` موجود نیستند و هنوز untracked هستند.

- [x] بازیابی چهار فایل محلی از commit تاریخی PR #1 و مقایسه/شناسایی آن‌ها؛ فایل‌ها همچنان untracked هستند.
- [ ] افزودن و ثبت Dispatcher بازیابی‌شده در شاخه `dev` پس از تکمیل بازبینی و تأیید.
- [x] بازیابی `tests/test_dispatcher.py`؛ 24 آزمون Dispatcher در مجموعه 44تایی محلی اجرا شدند. نتیجه کل مجموعه 43 موفق و 1 skipped بود؛ نتیجه مستقل 24 آزمون Dispatcher در این اجرای اخیر جداگانه ثبت نشده است.
- [ ] اثبات dispatch واقعی و ثبت Task ID یکتا.
- [ ] اثبات اتصال قطعی Task ID به Run ID متناظر، بدون تطبیق حدسی یا مبهم.

**معیار پذیرش:** Dispatcher یک Task را ارسال کند و Run دقیق متناظر با شواهد زنده شناسایی شود.

### مرحله ۴ — دریافت و اعتبارسنجی نتیجه

- [ ] پیگیری Run واقعی تا پایان یا timeout.
- [ ] دریافت Artifact متعلق به همان Run.
- [ ] اعتبارسنجی ساختار Result و تطبیق Task ID و Run ID.
- [ ] آزمودن نتیجه شکست، Artifact مفقود/خراب و لغو اجرا.

**معیار پذیرش:** نتیجه موفق، ناموفق و timeout به‌شکل قطعی برگردد و Artifact متعلق به Task دیگر پذیرفته نشود.

### مرحله ۵ — اتصال صریح به OpenCode

- [ ] تأیید نسخه و runtime هدف OpenCode.
- [ ] فراهم‌کردن ابزار/ماژول قابل فراخوانی برای Dispatcher و Result Retrieval.
- [ ] واگذاری صریح Task پشتیبانی‌شده از OpenCode و دریافت نتیجه معتبر.
- [ ] ادامه درخواست اصلی بر اساس نتیجه دریافتی.

**معیار پذیرش:** OpenCode بتواند Task را واگذار کند، نتیجه معتبر را دریافت کند و همان درخواست را ادامه دهد.

### مرحله ۶ — آزمون End-to-End

سناریوی نهایی: اجرای آزمون‌های برنامه اعداد اول از زنجیره موجود ChatGPT → Issue → Local Agent → OpenCode و سپس GitHub Actions.

1. OpenCode درخواست را دریافت و کد/آزمون لازم را آماده کند.
2. OpenCode صریحاً Task اجرای آزمون را به Dispatcher بدهد.
3. Dispatcher Workflow عمومی را فعال کند.
4. GitHub Actions آزمون را اجرا و Artifact تولید کند.
5. Dispatcher Run متناظر را پیگیری، Artifact را بازیابی و Result را اعتبارسنجی کند.
6. نتیجه به OpenCode بازگردد و درخواست اصلی ادامه یابد.

**معیار پذیرش نهایی:** کل چرخه در یک اجرای واقعی با شناسه‌ها و Artifact قابل بررسی اثبات شود. موفقیت مستقل Workflow کافی نیست.

## 5. قراردادها و محدودیت‌های ثابت MVP

- Task شامل `task_id`، `source_repository`، `source_ref`، `profile` و `working_directory` اختیاری است؛ فیلد ناشناخته رد می‌شود.
- مخزن منبع باید در Repository Variable با نام `ALLOWED_SOURCE_REPOSITORIES` مجاز شده باشد؛ نبود allowlist باید به رد درخواست منجر شود.
- پروفایل‌ها فقط `python-unittest` و `python-pytest` هستند؛ فرمان دلخواه از payload پذیرفته نمی‌شود.
- timeout اجرای تست 600 ثانیه؛ timeout کل Job برابر 15 دقیقه.
- وضعیت Result یکی از `succeeded`، `failed` یا `timed_out` است.
- خروجی ذخیره‌شده حداکثر 30,000 نویسه است.
- Artifact فعلی شامل `runner-result.json` است؛ شکست زیرساختی پیش از شروع Job یا قطع اجباری Runner ممکن است مانع تولید Artifact شود.
- برای Dispatcher، Token باید فقط مجوزهای لازم را داشته باشد؛ هیچ Token نباید در log یا state ذخیره شود.

## 6. خارج از محدوده

- تشخیص خودکار همه محدودیت‌های OpenCode و انتخاب خودکار Local/Cloud.
- انتقال workspace یا فایل‌های محلی دلخواه.
- زبان‌ها و پروفایل‌های فراتر از دو پروفایل Python تعریف‌شده.
- اجرای فرمان دلخواه.
- صف و اجرای هم‌زمان پیچیده و retry پیشرفته.
- ساخت Pull Request یا تغییر مستقیم مخزن منبع توسط Runner.

## 7. ثبت تغییرات وضعیت پذیرش

| تاریخ | شاهد / تغییر |
|---|---|
| 2026-12-18 | PR #2 با squash در `main` ادغام شد؛ merge commit: `cb5b4732b764129a83a9aa0d04ace0dc8dd48cdc`. |
| 2026-12-18 | PR #2 شامل اصلاح اعتبارسنجی traversal در Runner، آزمون‌های regression Runner و self-test های Runner در Workflow شاخه پیش‌فرض است. این ادغام به‌تنهایی اجرای Workflow را ثابت نمی‌کند. |
| 2026-12-18 | اجرای محلی جدیدتر روی working tree شامل کد tracked `dev` و Dispatcher untracked: 44 آزمون، 43 موفق، صفر شکست و 1 skipped؛ Symlink به‌علت `WinError 1314` در این اجرا skip شد. اجرای پیشین Admin با 43/43 موفقیت و Symlink موفق، شاهد تاریخی جداگانه باقی می‌ماند. |
| 2026-12-18 | بررسی GitHub Actions برای شاخه `dev`: تعداد Run برابر صفر بود. |
| 2026-12-18 | چهار فایل Dispatcher و آزمون آن از commit تاریخی PR #1 در محیط محلی untracked بازیابی شده‌اند؛ در اجرای محلی 44تایی حضور داشتند، اما نتیجه مستقل 24 آزمون آن‌ها در اجرای اخیر جداگانه ثبت نشده است. |
