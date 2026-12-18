# راهنمای اتصال OpenCode به Actions Runner از طریق MCP

این راهنما وضعیت عملی تأییدشده در محیط Windows کاربر را ثبت می‌کند. نکته اصلی احراز هویت این است که **توکن را به محیط فرایند MCP می‌رسانیم، نه اینکه فرض کنیم سرویس پس‌زمینه OpenCode محیط PowerShell فعلی را به ارث می‌برد.**

## معماری احراز هویت تأییدشده

مسیر راه‌اندازی موفق:

`OpenCode (standalone) → MCP stdio → actions-runner-mcp.cmd → gh auth token → Python MCP server`

Wrapper محلی در این مسیر قرار دارد:

`%LOCALAPPDATA%\OpenCode\actions-runner-mcp.cmd`

رفتار تأییدشده Wrapper:

1. هنگام شروع فرایند MCP، دستور `gh auth token` را اجرا می‌کند.
2. توکن را برای فرایند Python که MCP server را اجرا می‌کند در محیط فرایند قرار می‌دهد.
3. توکن را در فایل تنظیمات OpenCode، مخزن یا State ذخیره نمی‌کند.
4. مقدار توکن را در خروجی یا log چاپ نمی‌کند.

**مهم:** این Wrapper خارج از مخزن Git قرار دارد و محتوای آن در این سند بازنویسی یا حدس زده نشده است. اگر لازم شد Wrapper را تغییر دهیم، ابتدا باید نسخه محلی واقعی آن بررسی شود. مسیر و رفتار بالا بر اساس اجرای موفق ثبت‌شده است.

## 1. پیش‌نیازها

- مخزن `ehsramezani-creator/opencode-actions-runner` در مسیر محلی موجود و روی شاخه `dev` باشد.
- Python و OpenCode CLI در محیط محلی قابل اجرا باشند.
- GitHub CLI نصب و احراز هویت شده باشد؛ `gh auth status` باید حساب موردنظر را تأیید کند.
- حساب/توکن GitHub مجوزهای لازم برای dispatch و خواندن Workflow Run و Artifact در مخزن Runner را داشته باشد.
- مخزن منبع در Repository Variable با نام `ALLOWED_SOURCE_REPOSITORIES` مجاز باشد.
- نسخه‌های ثبت‌شده در آزمون موفق: OpenCode CLI `2.5.1` و Python `3.14.7`.

برای دریافت نسخه به‌روز مخزن، در PowerShell:

```powershell
Set-Location "$HOME\Documents\GitHub\opencode-actions-runner"
git switch dev
git pull --ff-only origin dev
python --version
opencode --version
gh auth status
```

## 2. پیکربندی MCP در OpenCode

فایل تنظیمات استفاده‌شده:

`$HOME\.config\opencode\opencode.json`

پیش از ویرایش از فایل پشتیبان بگیرید. تنظیمات سرورهای دیگر مانند `browse` را حفظ کنید.

نمونه بخش `actions-runner`؛ مسیر واقعی Wrapper و مخزن محلی را جایگزین کنید:

```json
{
  "mcp": {
    "servers": {
      "actions-runner": {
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
    }
  }
}
```

نکات مهم:

- در این روش، `command` باید مستقیماً به Wrapper محلی اشاره کند، نه به `python -m dispatcher.mcp_server`.
- نگاشت `GITHUB_TOKEN: "{env:GITHUB_TOKEN}"` را در تنظیمات قرار ندهید؛ این همان مسیری است که مشکل انتقال Token را قابل اتکا حل نکرد.
- توکن واقعی را در JSON، فایل مخزن، State یا log قرار ندهید.
- `cwd` باید ریشه checkout محلی مخزن Runner باشد.
- اگر مسیر Wrapper یا Python تغییر کرده، ابتدا همان فایل محلی را بررسی کنید؛ مسیر اجرایی را حدس نزنید.

## 3. راه‌اندازی OpenCode

در محیط ثبت‌شده، اجرای مستقل OpenCode با `--standalone` برای راه‌اندازی MCP استفاده شد. پس از اطمینان از اینکه `gh` احراز هویت است، از PowerShell اجرا کنید:

```powershell
Set-Location "$HOME\Documents\GitHub\opencode-actions-runner"
gh auth status
opencode --standalone
```

در این روش Wrapper خودش هنگام شروع MCP توکن را از `gh auth token` می‌گیرد؛ لازم نیست توکن را در نشست PowerShell به `$env:GITHUB_TOKEN` کپی کنید.

اگر OpenCode از قبل در حال اجراست، تغییر تنظیمات یا وضعیت احراز هویت را به فرایند قدیمی نسبت ندهید. نشست OpenCode را ببندید و از مسیر بالا دوباره اجرا کنید تا MCP server از نو راه‌اندازی شود.

## 4. بررسی اتصال و دسترسی واقعی به Token

این بررسی‌ها را به‌ترتیب انجام دهید:

1. در PowerShell اجرا کنید:

   ```powershell
   opencode mcp list
   ```

   باید `actions-runner` را `connected` نشان دهد. این فقط اتصال MCP server را ثابت می‌کند؛ به‌تنهایی وجود Token را ثابت نمی‌کند.

2. در نشست تعاملی OpenCode دستور `/mcps` را اجرا کنید و اتصال `actions-runner` را بررسی کنید.

3. از OpenCode بخواهید نام ابزارهای قابل‌دسترسی سرور را **بدون فراخوانی آن‌ها** فهرست کند. دو ابزار مورد انتظار:
   - `dispatch_python_task`
   - `get_python_task_result`

4. در صورت نیاز به عیب‌یابی Token، probe احراز هویت را به‌صورت جداگانه اجرا کنید. نتیجه موفق ثبت‌شده:
   `MCP token check: PASS; token length: 40`

   طول Token صرفاً برای تأیید غیرمحرمانه ثبت شده است؛ خود Token را چاپ، کپی یا در گزارش وارد نکنید.

اگر اتصال برقرار نیست، به‌ترتیب مسیر Wrapper، مجوز اجرای فایل، `cwd`، در دسترس بودن `gh` برای همان حساب Windows و خروجی خطای راه‌اندازی را بررسی کنید. اگر اتصال برقرار است ولی probe شکست می‌خورد، مشکل را در مسیر دریافت Token از `gh` یا تزریق آن به فرایند Python بررسی کنید؛ صرفاً تغییر `environment` در فایل JSON را راه‌حل قطعی فرض نکنید.

## 5. ابزارها و حدود عملکرد

سرور `dispatcher/mcp_server.py` فقط دو ابزار محدود ارائه می‌دهد:

1. `dispatch_python_task`: ارسال Task صریح با یکی از پروفایل‌های ثابت `python-unittest` یا `python-pytest`. این ابزار یک عملیات واقعی GitHub Actions ایجاد می‌کند و `task_id` برمی‌گرداند.
2. `get_python_task_result`: پیگیری همان Task با `task_id`، دریافت Artifact متناظر پس از پایان Workflow و اعتبارسنجی Result.

این MCP ابزار اجرای Shell دلخواه، تغییر فایل مخزن یا لغو Workflow ارائه نمی‌کند. Dispatch فقط پس از درخواست و تأیید صریح کاربر انجام شود. برای polling، فقط همان `task_id` برگشتی را استفاده کنید؛ در وضعیت غیرنهایی بعداً دوباره نتیجه را بخوانید و Task جدید نسازید.

## 6. آزمون عملی تأییدشده

در 2026-12-18 مسیر زیر در نشست محلی OpenCode با موفقیت اجرا شد:

- Wrapper محلی از `gh auth token` استفاده کرد و probe دریافت Token موفق بود؛ Token در فایل تنظیمات یا log ذخیره نشد.
- OpenCode CLI نسخه `2.5.1` با `--standalone` اجرا شد.
- هر دو سرور MCP یعنی `actions-runner` و `browse` متصل بودند و دو ابزار بالا در نشست تعاملی قابل مشاهده بودند.
- `dispatch_python_task` دقیقاً یک‌بار فراخوانی شد؛ Task ID:
  `task-33a44bfce4c84177962882bdff8f7093`
- مشخصات درخواست: مخزن منبع `ehsramezani-creator/opencode-actions-lab`، شاخه `run` و profile برابر `python-unittest`.
- `get_python_task_result` با همان Task ID فراخوانی شد؛ Task جدیدی ایجاد نشد.
- Workflow Run برابر `50374211981` با وضعیت `completed/success` پایان یافت.
- Artifact ID برابر `17261950103` و نام آن `task-result-50374211981` بود.
- ZIP دانلودشده فقط شامل `runner-result.json` بود. SHA-256 فایل استخراج‌شده:
  `c71ace14416223ef5c34c8a62bee5e8b87112b4adf99532b9681376f2e409a9f`
- Result با همان Task ID و مشخصات درخواست تطبیق داشت؛ وضعیت `succeeded`، کد خروجی `0` و آزمون اجراشده موفق بود.

بنابراین مشکل انتقال Token در پیکربندی آزمایش‌شده با Wrapper محلی برطرف شد و مسیر عملی OpenCode → MCP → Dispatch → دریافت و اعتبارسنجی Result اثبات شده است. این نتیجه به معنی اثبات همه روش‌های اجرای OpenCode یا هر پیکربندی دیگری نیست؛ شواهد فقط به مسیر ثبت‌شده بالا مربوط است.

## 7. آزمون‌های کد

اجرای محلی گزارش‌شده:

```powershell
python -m unittest discover -s tests -v
```

نتیجه گزارش‌شده: 59 آزمون، صفر شکست و یک Skip. هفت آزمون MCP نیز موفق بودند. Skip مربوط به آزمون Symlink و محدودیت Windows با خطای `WinError 1314` بود؛ شکست آزمون محسوب نمی‌شود.

## 8. امنیت و نگهداری

- Wrapper در مسیر محلی خارج از مخزن نگهداری می‌شود؛ آن را به Git اضافه نکنید.
- Token باید فقط در محیط فرایند MCP قرار گیرد و هرگز در config، State، فایل مخزن یا log ذخیره/چاپ نشود.
- خروجی خطاها را پیش از اشتراک‌گذاری از نظر وجود Token یا داده حساس بررسی کنید.
- اگر `gh auth token` ناموفق یا خالی بود، Wrapper باید از اجرای MCP بدون احراز هویت معتبر جلوگیری کند؛ Token جایگزین یا fallback ناخواسته تعریف نکنید.
- پس از تغییر Wrapper یا مسیر راه‌اندازی، ابتدا فقط اتصال و probe را بررسی کنید. برای این بررسی‌ها نیازی به dispatch کردن Task یا ایجاد Workflow جدید نیست.
