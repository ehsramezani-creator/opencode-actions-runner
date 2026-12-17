# OpenCode Actions Runner

A separate, GitHub-hosted execution service that OpenCode can call when a supported task is better suited to an isolated cloud runner.

## Initial scope

This first version intentionally supports only two fixed, non-configurable profiles:

- `python-unittest` — runs `python -m unittest discover -v`.
- `python-pytest` — installs pytest and runs `python -m pytest -q`.

It does **not** accept shell commands, scripts, or arbitrary executable strings from the dispatch payload. It checks out a public source repository and runs the selected test profile on GitHub-hosted Ubuntu.

## Dispatch contract

Send a `repository_dispatch` event to this repository with event type `task.requested` and a `client_payload` such as:

```json
{
  "event_type": "task.requested",
  "client_payload": {
    "task_id": "prime-tests-001",
    "source_repository": "OWNER/PUBLIC-REPOSITORY",
    "source_ref": "main",
    "profile": "python-unittest",
    "working_directory": "."
  }
}
```

The payload must follow `protocol/task-schema.json`. The workflow runs from the default branch. The caller needs a GitHub token authorized to dispatch an event to this repository (typically a fine-grained token with repository Actions write permission).

## Result retrieval

The workflow creates an artifact named `task-result-<run_id>` containing `runner-result.json`. The caller should:

1. Record the dispatch response/run correlation information.
2. Find the workflow run triggered by the dispatch.
3. Poll until the run completes.
4. Download the result artifact and read `runner-result.json`.

The artifact is retained for seven days. The result includes the task ID, status, exit code, duration, and captured output (bounded to the last 30,000 characters).

## Security boundaries

- The workflow grants only `contents: read` to its `GITHUB_TOKEN`.
- Checkout actions are pinned to commit SHAs and do not persist Git credentials.
- No repository secrets are passed to the task process.
- Source checkout is intended for public repositories only.
- Only allowlisted profiles are accepted; the payload cannot provide a command.
- Each job has a 15-minute limit; the test process has a 10-minute limit.
- The runner is ephemeral. It must not be treated as a trusted environment for secrets or private source code.

Tests execute code from the selected source repository. Therefore, dispatch only repositories and refs whose code is trusted for execution. A public runner repository is not itself an authorization boundary.

## Current limitations

- No OpenCode-side client or automatic fallback integration exists yet.
- Only Python unittest and pytest profiles are implemented.
- Private source repositories, arbitrary build commands, file uploads, and returning modified source files are not supported.
- The caller must correlate the dispatch with its workflow run and download the artifact.

These are deliberate first-version limits, not claims that every local execution failure can be transferred to GitHub Actions.


## هدف معماری و رفتار مورد انتظار

هدف این پروژه ساخت یک پل عمومی بین OpenCode و GitHub Actions است؛ نه ساخت Workflow جداگانه برای هر برنامه یا هر درخواست ناقص.

زنجیره اصلی ورود درخواست:

`ChatGPT → GitHub Issue → Local Agent → OpenCode`

پس از دریافت درخواست، **OpenCode هماهنگ‌کننده و تصمیم‌گیرنده اصلی اجرای کار باقی می‌ماند** و بین دو محیط انتخاب می‌کند:

- **Local Execution:** کارهایی که در محیط محلی مجاز و قابل اجرا هستند.
- **GitHub Actions:** بخش‌هایی که قابلیت انتقال به Runner ابری را دارند.

هنگام برخورد با محدودیت Shell، محدودیت محیط اجرا یا مانع دیگر، رفتار مورد انتظار OpenCode چنین است:

1. مانع یا محدودیت را تشخیص دهد.
2. بررسی کند آیا بخش متوقف‌شده در محیط GitHub Actions قابل اجراست.
3. اگر قابل انتقال بود، وظیفه را از طریق رابط عمومی Runner ارسال کند.
4. وضعیت و نتیجه اجرا را دریافت و اعتبارسنجی کند.
5. بر اساس نتیجه، اجرای درخواست اصلی را ادامه دهد.
6. نتیجه نهایی کل درخواست را ارائه کند.

همه محدودیت‌ها قابل انتقال نیستند. وظایفی که به فایل‌های محلی، سخت‌افزار، دسکتاپ یا نرم‌افزار نصب‌شده روی دستگاه کاربر وابسته‌اند، ممکن است در Runner ابری قابل انجام نباشند. در این موارد OpenCode باید محدودیت را تشخیص دهد و از واگذاری ناممکن خودداری کند.

**اصل طراحی:** OpenCode هماهنگ‌کننده باقی می‌ماند؛ GitHub Actions محیط اجرای جایگزین است. Runner نباید مالک جریان اصلی کار یا تصمیم‌گیرنده تکمیل درخواست باشد.

این معماری هنوز به‌طور کامل پیاده‌سازی نشده است. وجود Workflow و Runner اولیه به معنی وجود قابلیت تشخیص خودکار محدودیت، واگذاری خودکار، دریافت نتیجه و ادامه درخواست در OpenCode نیست.
