# چک‌لیست عملیاتی OpenCode Actions Runner از طریق MCP

این سند برای **آماده‌سازی و استفاده روزمره** از ابزار است. در هر نوبت کاری، مراحل را به‌ترتیب انجام دهید و تا وقتی مرحله‌ای موفق نشده، به مرحله بعد نروید.

سوابق پیاده‌سازی، آزمون‌های تاریخی و شناسه اجرای آزمایشی در این سند نگهداری نمی‌شوند؛ مرجع آن‌ها [jobdone.md](jobdone.md) است. وضعیت تحویل، کارهای باز پذیرش و مسیر توسعه پروژه در [ROADMAP.md](ROADMAP.md) نگهداری می‌شود.

---

## چک‌لیست شروع کار

### 1. بررسی محیط محلی

در PowerShell 7 اجرا کنید. برای جلوگیری از ابهام در صورتی که فرمان `opencode` به یک Wrapper یا نصب دیگر اشاره کند، مسیر CLI موردنظر را صریحاً تعیین کنید:

```powershell
$ErrorActionPreference = "Stop"

Set-Location "$HOME\Documents\GitHub\opencode-actions-runner"
$OpenCodeCli = "$env:APPDATA\ai.opencode.desktop\cli\2.5.1-x64\opencode-cli.exe"

git status --short --branch
python --version
if (-not (Test-Path -LiteralPath $OpenCodeCli)) { throw "OpenCode CLI not found: $OpenCodeCli" }
& $OpenCodeCli --version
gh auth status
```

مسیر بالا نمونه‌ای است که در محیط Windows در 2026-12-20 با نسخه 2.5.1 آزموده شد؛ اگر نسخه یا محل نصب تغییر کرد، مقدار `$OpenCodeCli` را با مسیر واقعی CLI نصب‌شده جایگزین کنید. صرف اجرای `Get-Command opencode` ممکن است Wrapper را نشان دهد، نه فایل اجرایی موردنظر.

- [ ] مسیر، مخزن و شاخه موردنظر درست است.
- [ ] Python و OpenCode CLI اجرا می‌شوند.
- [ ] GitHub CLI حساب موردنظر را احراز هویت‌شده نشان می‌دهد.
- [ ] حساب GitHub دسترسی لازم به مخزن Runner و GitHub Actions را دارد.
- [ ] Token مورد استفاده توسط Wrapper روی مخزن Runner حداقل مجوزهای `Contents: write` و `Actions: read` دارد؛ `repository_dispatch` به مجوز Contents نوشتن نیاز دارد و polling/دریافت Artifact به خواندن Actions نیازمند است.

این Token متعلق به فرایند Dispatcher و مجوزهای آن با `permissions: contents: read` در Workflow فرق دارد. مقدار اولی نباید در فایل یا log ذخیره شود؛ مجوز Workflow فقط برای `GITHUB_TOKEN` داخل اجرای Workflow است.

اگر `gh auth status` شکست خورد، ادامه ندهید؛ ابتدا ورود GitHub CLI و مجوزهای Token را اصلاح کنید.

### 2. بررسی Wrapper و احراز هویت MCP

Wrapper محلی باید در این مسیر وجود داشته باشد:

`%LOCALAPPDATA%\OpenCode\actions-runner-mcp.cmd`

این فایل خارج از مخزن است. آن را به Git اضافه نکنید و Token را در آن ثابت یا hard-code نکنید.

رفتار مورد انتظار Wrapper:

- پیش از دریافت Token، مقدار به‌ارث‌رسیده `GITHUB_TOKEN` را پاک کند.
- Token را با `gh auth token` دریافت کند.
- در صورت خالی یا ناموفق بودن دریافت Token، با کد خطا متوقف شود.
- مخزن Runner را به‌عنوان working directory انتخاب کند.
- سرور را با `python -m dispatcher.mcp_server` اجرا کند.
- Token را چاپ نکند و در فایل تنظیمات، State یا log ننویسد.

برای بررسی عملی دریافت Token، بدون راه‌اندازی MCP و بدون Dispatch، این probe را اجرا کنید:

```powershell
$ErrorActionPreference = "Stop"

$wrapper = Join-Path $env:LOCALAPPDATA "OpenCode\actions-runner-mcp.cmd"
if (-not (Test-Path -LiteralPath $wrapper)) {
    throw "MCP wrapper not found: $wrapper"
}

$env:MCP_TOKEN_PROBE = "1"
try {
    & $wrapper
    $probeExitCode = $LASTEXITCODE
}
finally {
    Remove-Item Env:\MCP_TOKEN_PROBE -ErrorAction SilentlyContinue
}

if ($probeExitCode -ne 0) {
    throw "MCP token probe failed with exit code $probeExitCode"
}
```

- [ ] خروجی شامل `MCP token check: PASS` است.
- [ ] کد خروج صفر است.
- [ ] خود Token در خروجی، گزارش یا پیام به دیگران کپی نشده است.

اگر probe شکست خورد، Dispatch نکنید. ابتدا وضعیت `gh auth status`، مسیر Wrapper، مسیر Python و محتوای Wrapper را بررسی کنید. برای عیب‌یابی، Token را چاپ نکنید.

### 3. بررسی تنظیمات OpenCode

تنظیمات سراسری سرور MCP به‌تنهایی تضمین نمی‌کند که ابزار در هر پروژه یا Agent مجاز باشد. تنظیمات پروژه و مجوزهای Agent می‌توانند دسترسی را محدود کنند. اگر پروژه سیاست منع عمومی MCP دارد، باید فقط سرور `actions-runner` را مجاز کند؛ Agent مورد استفاده نیز باید فقط دو ابزار موردنیاز را با نام‌های دقیق قابل‌استفاده در همان نسخه OpenCode مجاز کند. منع ابزارهای دیگر، Shell، Git، شبکه و سایر محدودیت‌های امنیتی باید حفظ شوند. این تنظیمات متعلق به پروژه فراخواننده‌اند و نباید با تغییر تنظیمات سراسری دور زده شوند.



فایل تنظیمات:

`$HOME\.config\opencode\opencode.json`

در بخش `mcp.servers.actions-runner` باید موارد زیر برقرار باشند:

- [ ] `type` برابر `local` است.
- [ ] `command` مستقیماً به `%LOCALAPPDATA%\OpenCode\actions-runner-mcp.cmd` اشاره می‌کند.
- [ ] `cwd` ریشه checkout محلی `opencode-actions-runner` است.
- [ ] `OPENCODE_ACTIONS_RUNNER_REPOSITORY` برابر `ehsramezani-creator/opencode-actions-runner` است.
- [ ] `OPENCODE_ACTIONS_STATE_FILE` به فایل State محلی اشاره می‌کند؛ مقدار معمول `.opencode-actions-state.json` است.
- [ ] هیچ `GITHUB_TOKEN` یا Token واقعی در JSON قرار نگرفته است.
- [ ] تنظیمات MCPهای دیگر، از جمله `browse`، حفظ شده‌اند.

نمونه ساختار سرور (مسیرها را با مسیر واقعی همان رایانه تطبیق دهید):

```json
{
  "type": "local",
  "command": [
    "C:\\Users\\YOUR_USER\\AppData\\Local\\OpenCode\\actions-runner-mcp.cmd"
  ],
  "cwd": "C:\\Users\\YOUR_USER\\Documents\\GitHub\\opencode-actions-runner",
  "environment": {
    "OPENCODE_ACTIONS_RUNNER_REPOSITORY": "ehsramezani-creator/opencode-actions-runner",
    "OPENCODE_ACTIONS_STATE_FILE": ".opencode-actions-state.json"
  },
  "timeout": 30000
}
```

در صورت تغییر تنظیمات، پیش از ادامه فایل JSON را از نظر صحت ساختار بررسی کنید. مقادیر Token را در خروجی بررسی یا گزارش نمایش ندهید.

### 4. راه‌اندازی یا راه‌اندازی مجدد OpenCode

اگر OpenCode از قبل اجراست، برای بارگذاری مجدد Wrapper و تنظیمات، نشست را با `/exit` ببندید. سپس از PowerShell و همان فایل اجرایی تأییدشده اجرا کنید:

```powershell
Set-Location "$HOME\Documents\GitHub\opencode-actions-runner"
& $OpenCodeCli --standalone
```

در محیط Windows آزموده‌شده، فرمان `opencode` به `C:\Users\ehsra\AppData\Local\CommandWrappers\opencode.cmd` resolve می‌شد و `opencode mcp list` عبارت `No MCP servers configured` را نشان می‌داد؛ اجرای مستقیم CLI نسخه 2.5.1 با همان تنظیمات سراسری، `actions-runner connected` را برگرداند. بنابراین در صورت مشاهده اختلاف، ابتدا مسیر فرمان و نسخه CLI را مقایسه کنید و نتیجه Wrapper را به‌جای نتیجه فایل اجرایی واقعی تلقی نکنید.

- [ ] OpenCode بدون خطای راه‌اندازی باز شده است.

### 5. تأیید اتصال و کشف ابزارها

در PowerShell، در صورت نیاز:

```powershell
& $OpenCodeCli mcp list
```

در نشست تعاملی OpenCode:

```text
/mcps
```

- [ ] سرور `actions-runner` وضعیت `connected` دارد.
- [ ] سایر MCPهای موردنیاز، مانند `browse`، همچنان متصل‌اند.
- [ ] دو ابزار زیر در فهرست ابزارهای قابل‌دسترسی دیده می‌شوند:
  - نام MCP اصلی: `dispatch_python_task`
  - نام MCP اصلی: `get_python_task_result`
- [ ] در بعضی نمایش‌های OpenCode، نام ابزارها با پیشوند سرور نشان داده می‌شود؛ برای مثال `actions-runner_dispatch_python_task` و `actions-runner_get_python_task_result`. این پیشوند، نام نمایشی/namespace ابزار در OpenCode است؛ نام‌های اعلام‌شده توسط MCP Server همان دو نام بدون پیشوند هستند.

**توجه:** وضعیت `connected` فقط اتصال سرور را تأیید می‌کند؛ به‌تنهایی دسترسی GitHub یا موفقیت Dispatch را ثابت نمی‌کند. برای احراز هویت، مرحله ۲ را ملاک قرار دهید.

اگر هرکدام از موارد بالا برقرار نیست، Dispatch نکنید و مراحل ۲ تا ۴ را بررسی کنید.

---

## چک‌لیست اجرای یک Task

### 6. بازبینی درخواست پیش از Dispatch

ابزار فقط اجرای آزمون‌های Python را با پروفایل‌های ثابت پشتیبانی می‌کند. پیش از هر Dispatch، درخواست را با کاربر مرور و تأیید صریح بگیرید.

پارامترهای لازم:

- `source_repository`: مخزن منبع با قالب `owner/name`.
- `source_ref`: شاخه، tag یا commit موردنظر.
- `profile`: فقط یکی از `python-unittest` یا `python-pytest`.
- `working_directory`: اختیاری؛ مسیر نسبی POSIX داخل checkout.
- `task_id`: اختیاری؛ اگر فراخواننده آن را ندهد، سرور یک شناسه یکتا تولید می‌کند. در هر دو حالت فقط شناسه برگشتی از ابزار را مبنای polling قرار دهید.

کنترل‌ها:

- [ ] مخزن منبع در Repository Variable با نام `ALLOWED_SOURCE_REPOSITORIES` مجاز است.
- [ ] شاخه/ref و پروفایل دقیقاً با درخواست تطبیق دارند.
- [ ] کاربر از ایجاد یک GitHub Actions Workflow Run آگاه است و Dispatch را صریحاً تأیید کرده است.

بدون تأیید صریح کاربر، `dispatch_python_task` را فراخوانی نکنید.

### 7. ارسال و ثبت Task ID

پس از تأیید، فقط یک بار `dispatch_python_task` را با پارامترهای بازبینی‌شده فراخوانی کنید.

- [ ] مقدار برگشتی `task_id` را دقیقاً ثبت کنید.
- [ ] مخزن منبع، ref، profile و مخزن Runner برگشتی را بررسی کنید.
- [ ] برای پیگیری از همان `task_id` استفاده کنید؛ Task جدید نسازید.

اگر نتیجه Dispatch مبهم یا خطای ارتباطی بود، آن را کورکورانه تکرار نکنید. ممکن است درخواست در GitHub ثبت شده باشد. وضعیت GitHub Actions و State محلی را بررسی کنید؛ برای `dispatch_unknown` خود ابزار نیز صریحاً از ارسال مجدد همان Task جلوگیری می‌کند.

### 8. پیگیری همان Task و دریافت Result

ابزار `get_python_task_result` را با همان `task_id` فراخوانی کنید.

- اگر وضعیت `waiting_for_workflow_run` برگشت، مدتی بعد همان ابزار را دوباره با همان شناسه فراخوانی کنید.
- پس از شناسایی Run، پاسخ می‌تواند وضعیت‌های GitHub مانند `queued`، `in_progress` یا `completed` را گزارش کند؛ تا وقتی Result معتبر برنگشته، کار را تمام‌شده تلقی نکنید.
- تا پایان Workflow، Task جدیدی برای جایگزینی آن نسازید.
- پس از پایان Workflow، ابزار Artifact متناظر همان Run را دریافت و Result را اعتبارسنجی می‌کند.

مواردی که باید در Result نهایی بررسی شوند:

- [ ] `task_id` با شناسه ارسال‌شده یکسان است.
- [ ] `source_repository`، `source_ref` و `profile` با درخواست تطبیق دارند.
- [ ] وضعیت نهایی یکی از `succeeded`، `failed` یا `timed_out` است.
- [ ] نتیجه مربوط به همان Workflow Run است و Artifact معتبر دریافت شده است.
- [ ] خروجی و خطا به‌درستی به درخواست اصلی گزارش شده‌اند.

اگر Artifact مفقود، منقضی یا خراب باشد، یا اعتبارسنجی Result شکست بخورد، نتیجه را موفق اعلام نکنید. خطا را گزارش و برای بررسی بیشتر شواهد همان Task را حفظ کنید.

---

## محدودیت‌ها و قواعد ایمنی

- فقط دو پروفایل `python-unittest` و `python-pytest` پشتیبانی می‌شوند.
- این MCP ابزار اجرای Shell دلخواه، تغییر فایل مخزن یا لغو Workflow ارائه نمی‌کند.
- برای لغو Run از این MCP استفاده نکنید؛ چنین ابزاری در سرور ارائه نشده است.
- Token فقط باید در محیط فرایند MCP باشد؛ آن را در config، State، فایل مخزن، خروجی یا log ذخیره/چاپ نکنید.
- فایل State محلی برای تطبیق Task ID و پیگیری همان درخواست استفاده می‌شود؛ آن را هنگام وجود Task فعال یا نتیجه موردنیاز حذف نکنید.
- هیچ‌گاه به‌دلیل تأخیر در ظاهرشدن Run یا Result، Dispatch را بی‌بررسی تکرار نکنید.
- موفقیت اتصال MCP را با موفقیت اجرای Workflow یا اعتبارسنجی Artifact یکی ندانید.

## پایان نشست

- [ ] نتیجه نهایی Task و هر خطای احتمالی به درخواست‌دهنده گزارش شده است.
- [ ] هیچ Task ناخواسته یا تکراری ایجاد نشده است.
- [ ] Token در خروجی یا گزارش افشا نشده است.
- [ ] سوابق کار تکمیل‌شده و شواهد جدید، در صورت نیاز، در `jobdone.md` ثبت شده‌اند.
- [ ] فقط اگر محدوده یا کارهای باقی‌مانده MVP تغییر کرده‌اند، `MVP.md` به‌روزرسانی شده است.
