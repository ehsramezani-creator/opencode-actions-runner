# راهنمای اتصال OpenCode به Actions Runner از طریق MCP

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

کد MCP و آزمون‌های واحد اولیه در شاخه `dev` ثبت شده‌اند. هنوز اتصال از OpenCode نصب‌شده روی Windows، dispatch واقعی از ابزار MCP، دریافت Result در همان نشست و ادامه درخواست اصلی توسط OpenCode تأیید نشده است. این موارد در بخش D و سپس E از [MVP.md](MVP.md) پذیرش می‌شوند؛ وجود این فایل یا کد به معنی تکمیل آن مراحل نیست.
