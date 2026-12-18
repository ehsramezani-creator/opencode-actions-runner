# راهنمای اتصال OpenCode به Actions Runner از طریق MCP

## چک‌لیست راه‌اندازی و فعال‌سازی

این چک‌لیست ترتیب استاندارد شروع کار را مشخص می‌کند. مراحل را به‌ترتیب انجام دهید و وضعیت هر مرحله را جداگانه ثبت کنید؛ «اتصال سرور» به معنی «پذیرش کامل ابزار» نیست.

### مرحله ۱ ـ آماده‌سازی محیط

- [ ] مخزن در مسیر محلی موجود و روی شاخه توسعه dev باشد.
- [ ] نسخه OpenCode و Python بررسی شود؛ نسخه‌های ثبت‌شده در محیط فعلی کاربر OpenCode CLI 2.5.1 و Python 3.14.7 هستند.
- [ ] از مسیر مخزن، آزمون‌های محلی اجرا شوند: python -m unittest discover -s tests -v.
- [ ] پیش‌نیاز GitHub CLI یا Token محیطی و دسترسی لازم به مخزن Runner تأیید شود.
- [ ] مخزن منبع موردنظر در ALLOWED_SOURCE_REPOSITORIES مجاز باشد.

### مرحله ۲ ـ پیکربندی MCP

1. فایل تنظیمات $HOME\.config\opencode\opencode.json را پیش از تغییر backup بگیرید.
2. سرور actions-runner را زیر mcp.servers اضافه کنید؛ تنظیمات سرورهای دیگر مانند browse را حذف یا بازنویسی نکنید.
3. مقدار cwd باید مسیر واقعی مخزن محلی باشد.
4. command باید Python قابل‌دسترسی در همان محیط OpenCode را اجرا کند: -m dispatcher.mcp_server.
5. Token واقعی را داخل JSON، مخزن یا فایل State قرار ندهید؛ فقط از {env:GITHUB_TOKEN} استفاده کنید.
6. مسیر State را مشخص کنید؛ مسیر پیش‌فرض پیشنهادی در این راهنما .opencode-actions-state.json در ریشه مخزن است.

### مرحله ۳ ـ شروع OpenCode با احراز هویت

OpenCode باید از همان نشست PowerShellای شروع شود که Token در محیط آن تنظیم شده است:

```powershell
Set-Location "$HOME\Documents\GitHub\opencode-actions-runner"
$env:GITHUB_TOKEN = (gh auth token).Trim()
opencode
```

تا وقتی OpenCode از این نشست اجرا می‌شود، متغیر محیطی در اختیار فرایند آن خواهد بود. پس از خروج از OpenCode، Token را از نشست پاک کنید:

```powershell
Remove-Item Env:GITHUB_TOKEN -ErrorAction SilentlyContinue
```

اگر OpenCode را از قبل در یک نشست دیگر اجرا کرده‌اید، آن فرایند متغیر جدید را به ارث نمی‌برد؛ OpenCode را از نشست احراز هویت‌شده دوباره شروع کنید.

### مرحله ۴ ـ بررسی اتصال و ابزارها

در PowerShell جداگانه، opencode mcp list را اجرا کنید. باید actions-runner با وضعیت connected دیده شود. این بررسی فقط راه‌اندازی MCP Server را اثبات می‌کند.

سپس در نشست تعاملی OpenCode، بدون فراخوانی ابزار، بخواهید نام ابزارهای قابل‌دسترسی از actions-runner را فهرست کند. باید دقیقاً این دو ابزار دیده شوند:

- dispatch_python_task
- get_python_task_result

اگر سرور connected است اما ابزارها دیده نمی‌شوند، هنوز به مرحله Dispatch نروید؛ ابتدا خروجی خطا و پیکربندی ابزارها را بررسی کنید.

### مرحله ۵ ـ آزمون عملی کنترل‌شده

این مرحله فقط پس از تأیید صریح کاربر برای ایجاد GitHub Actions Run انجام می‌شود:

1. یک Task کوچک و مستقل با منبع و ref مجاز و یکی از دو profile ثابت انتخاب کنید.
2. OpenCode باید dispatch_python_task را یک‌بار فراخوانی و task_id برگشتی را نگهداری کند.
3. برای پیگیری فقط get_python_task_result را با همان task_id فراخوانی کنید؛ در وضعیت غیرنهایی بعداً poll کنید.
4. پس از دریافت نتیجه، تطبیق task_id، workflow_run_id و وضعیت Result را بررسی کنید.
5. از OpenCode بخواهید بر مبنای همان Result درخواست اصلی را ادامه دهد.
6. شناسه Task، Run، وضعیت نهایی و شواهد نتیجه را در اسناد ثبت کنید.

**هشدار:** فراخوانی dispatch_python_task یک عملیات واقعی GitHub Actions است و می‌تواند زمان Runner مصرف کند. صرف اتصال MCP یا درخواست «فهرست ابزارها» نباید هیچ Task یا Workflow ایجاد کند. ابزار لغو یا اجرای Shell دلخواه در این MCP ارائه نشده است.

### وضعیت راه‌اندازی فعلی در محیط ثبت‌شده

در 2026-12-18 شواهد زیر از محیط کاربر ارائه شد:

- `opencode mcp list`: هر دو سرور `actions-runner` و `browse` در وضعیت `connected`.
- نشست تعاملی OpenCode: هر دو ابزار `dispatch_python_task` و `get_python_task_result` در فهرست ابزارهای در دسترس مدل شناسایی شدند.
- کاربر صریحاً درخواست کرده بود هیچ ابزاری فراخوانی نشود؛ خروجی نیز تأیید کرد هیچ ابزار، Task یا Workflow اجرا نشده است.

بنابراین مراحل اتصال Server و کشف ابزارها تکمیل شده‌اند. کاربر در 2026-12-18 اجرای یک Task آزمایشی کوچک را تأیید کرد، اما هنوز فراخوانی واقعی ابزارها انجام نشده است. این نشست ChatGPT به MCP Server محلی OpenCode دسترسی اجرایی ندارد؛ بنابراین هیچ Workflow Run یا Artifact جدیدی ایجاد نشده است. آزمون عملی باید از نشست OpenCode محلی آغاز شود و نتیجه همان Task با `get_python_task_result` بازیابی گردد.

---

## وضعیت و محدوده

اتصال به‌صورت یک MCP Server محلی با انتقال stdio پیاده‌سازی شده است: `dispatcher/mcp_server.py`. این Server از Dispatcher موجود استفاده می‌کند و دو ابزار محدود ارائه می‌دهد:

1. `dispatch_python_task`: ارسال صریح Task با یکی از پروفایل‌های ثابت `python-unittest` یا `python-pytest`. این ابزار فقط پس از فراخوانی OpenCode، dispatch را انجام می‌دهد و `task_id` را سریع برمی‌گرداند.
2. `get_python_task_result`: وضعیت همان Task را بررسی می‌کند؛ در صورت پایان Workflow، Artifact متناظر را دریافت و Result را اعتبارسنجی می‌کند.

این طراحی polling را از dispatch جدا می‌کند تا یک فراخوانی MCP برای کل مدت اجرای Workflow باز نماند.

**نسخه‌های هدف ثبت‌شده از محیط محلی:** OpenCode CLI `2.5.1` و Python `3.14.7`. کد MCP از کتابخانه استاندارد Python استفاده می‌کند و dependency جدیدی لازم ندارد.

## پیش‌نیازها

- شاخه `dev` مخزن `ehsramezani-creator/opencode-actions-runner` در مسیر محلی موجود باشد.
- Python در PATH قابل دسترسی باشد؛ در غیر این صورت در تنظیمات OpenCode مسیر کامل `python.exe` را بنویسید.
- `gh` احراز هویت شده باشد یا متغیر محیطی `GITHUB_TOKEN` / `GH_TOKEN` در محیطی که OpenCode از آن شروع می‌شود تنظیم شده باشد.
- Token باید دسترسی لازم برای dispatch و خواندن Workflow Run و Artifact در مخزن Runner را داشته باشد. Token در فایل پیکربندی یا State ذخیره نشود.
- مخزن منبع در `ALLOWED_SOURCE_REPOSITORIES` مخزن Runner مجاز باشد.

## دریافت نسخه

در PowerShell 7، از مسیر مخزن:

```powershell
Set-Location "$HOME\Documents\GitHub\opencode-actions-runner"
git switch dev
git pull --ff-only origin dev
python --version
opencode --version
```

## پیکربندی OpenCode

فایل تنظیمات سراسری فعلی در محیط مورد بررسی:
`$HOME\.config\opencode\opencode.json`

کلید سرور را زیر `mcp.servers` قرار دهید. نمونه زیر را با مسیر واقعی مخزن خود جایگزین کنید؛ JSON نباید شامل Token واقعی باشد:

```json
{
  "mcp": {
    "servers": {
      "actions-runner": {
        "type": "local",
        "command": ["python", "-m", "dispatcher.mcp_server"],
        "cwd": "C:\\Users\\YOUR_USER\\Documents\\GitHub\\opencode-actions-runner",
        "environment": {
          "GITHUB_TOKEN": "{env:GITHUB_TOKEN}",
          "OPENCODE_ACTIONS_RUNNER_REPOSITORY": "ehsramezani-creator/opencode-actions-runner",
          "OPENCODE_ACTIONS_STATE_FILE": ".opencode-actions-state.json"
        },
        "timeout": 30000
      }
    }
  }
}
```

اگر `python` در PATH پردازش OpenCode نیست، مقدار اول `command` را با مسیر کامل Python 3.14 جایگزین کنید. مقدار `cwd` باید مسیر واقعی مخزن محلی باشد.

برای اینکه متغیر Token در محیط OpenCode موجود باشد، OpenCode را از PowerShell با نشست احراز هویت GitHub شروع کنید:

```powershell
$env:GITHUB_TOKEN = gh auth token
opencode
```

این متغیر را در فایل JSON یا مخزن ذخیره نکنید. اگر OpenCode از قبل باز است، برای دریافت متغیر محیطی باید آن را از همان نشست احراز هویت‌شده دوباره اجرا کنید.

## بررسی اتصال

پس از ذخیره تنظیمات، OpenCode را باز/راه‌اندازی مجدد کنید و در ترمینال جداگانه اجرا کنید:

```powershell
opencode mcp list
```

باید سرور `actions-runner` را در وضعیت متصل نشان دهد. در صورت خطا، ابتدا مسیر `cwd`، دستور Python، دسترسی Token و خروجی stderr سرور را بررسی کنید. سرور فقط پیام‌های JSON-RPC را روی stdout می‌نویسد؛ log تشخیصی نباید به stdout اضافه شود.

## استفاده در یک درخواست OpenCode

برای واگذاری، صریحاً از OpenCode بخواهید ابزار `dispatch_python_task` را با این پارامترها فراخوانی کند:

- `source_repository`: مخزن مجاز به شکل `owner/repository`
- `source_ref`: شاخه/تگ/commit
- `profile`: فقط `python-unittest` یا `python-pytest`
- `working_directory`: اختیاری، مسیر نسبی POSIX داخل checkout
- `task_id`: اختیاری؛ در صورت حذف، شناسه یکتا تولید می‌شود.

ابزار `task_id` را برمی‌گرداند. سپس OpenCode باید `get_python_task_result` را با همان شناسه فراخوانی کند؛ اگر وضعیت `waiting_for_workflow_run` یا وضعیت غیرنهایی برگشت، بعداً دوباره poll کند. وقتی Result برگشت، OpenCode باید status، task_id، workflow_run_id و محتوای Result را بررسی کند و سپس همان درخواست اصلی را ادامه دهد.

## State و رفتار خطا

- State پیش‌فرض در `.opencode-actions-state.json` در `cwd` مخزن ذخیره می‌شود. می‌توان مسیر دیگری را با `OPENCODE_ACTIONS_STATE_FILE` تعیین کرد.
- از Task ID تکراری استفاده نکنید. اگر نتیجه dispatch نامشخص شد، همان Task ID را دوباره ارسال نکنید؛ ابتدا GitHub Actions را بررسی کنید.
- Result فقط پس از تکمیل Workflow و دریافت Artifact غیرمنقضی با نام دقیق مبتنی بر Run ID بازگردانده می‌شود.
- وضعیت‌های معتبر Result عبارت‌اند از `succeeded`، `failed` و `timed_out`.
- برای هر Task مستقل، Task ID را نگه دارید تا polling به همان اجرا متصل بماند.

## مرزهای امنیتی

- فقط دو ابزار بالا ارائه می‌شوند؛ ابزار اجرای Shell دلخواه، تغییر فایل مخزن، لغو Workflow یا انتشار نتیجه وجود ندارد.
- Server فقط دو profile ثابت را می‌پذیرد؛ اعتبارسنجی Dispatcher و allowlist سمت GitHub همچنان اعمال می‌شوند.
- Token از محیط پردازش گرفته می‌شود و در State یا log ذخیره نمی‌شود.
- Dispatch یک عملیات واقعی GitHub Actions است و می‌تواند مصرف runner ایجاد کند؛ فقط هنگام واگذاری صریح آن را فراخوانی کنید.
- وظایف وابسته به فایل محلی، دسکتاپ یا سخت‌افزار را به این Runner واگذار نکنید.

## وضعیت آزمون

آزمون محلی شامل 59 آزمون با صفر شکست و یک Skip گزارش شده است. اتصال سرور از طریق `opencode mcp list` و شناسایی هر دو ابزار در نشست تعاملی OpenCode تأیید شده‌اند. کاربر اجرای یک Task آزمایشی کوچک را تأیید کرده است، اما فراخوانی واقعی ابزار MCP، Dispatch، دریافت Result در همان نشست و ادامه درخواست اصلی توسط OpenCode هنوز تأیید نشده است. این موارد در بخش D و سپس E از [MVP.md](MVP.md) پذیرش می‌شوند؛ وجود این فایل یا کد به معنی تکمیل آن مراحل نیست.
