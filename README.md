# Job Application Automator

Currently includes a cover-letter generator for VS Code that can be customized for different jobs.

## Prerequisites
- Install Python 3 for your platform from [python.org/downloads](https://www.python.org/downloads/). On Linux, Python may already be installed or available through your distribution's package manager; see [Python's Unix installation guide](https://docs.python.org/3/using/unix.html).
- Check the installation with `py --version` on Windows or `python3 --version` on macOS and Linux.
- The project also needs `python-docx`, which the **Install dependencies** task installs. Test dependencies are covered below.

The setup and command examples below are for Windows.

## First-time setup (Windows 11)
1. Extract this ZIP to a folder and open that **folder** in VS Code.
2. Make a copy of the included generic `cover_letter_template.docx`, for example `my_cover_letter.docx`. In your copy, replace the fictional name `John Doe` with your name and customize the wording to accurately reflect your experience.
3. In the VS Code terminal, run `py -m venv .venv`.
4. Select the interpreter: Ctrl+Shift+P > **Python: Select Interpreter** > `.venv\Scripts\python.exe`.
5. Run **Terminal > Run Task > Install dependencies**.
6. In `job_config.json`, set `files.template` to the exact name of your copy, then edit the employer and job details.
7. Press **F5** to generate/debug the letter, or choose **Terminal > Run Build Task** (Ctrl+Shift+B).

The generated `.docx` filename is controlled by `files.output` in `job_config.json`. The original template is never overwritten.
Git ignores other `.docx` files, including your personal copy and generated letters; keep the included template generic.

## Acme example and template placeholders
To try the included example without changing your own `job_config.json`, run:

```powershell
.\.venv\Scripts\python.exe tailor_cover_letter.py --config job_config.example.json
```

This creates `Acme_Cover_Letter.docx` in the project folder for the fictional applicant John Doe and employer Acme Inc. Running it again overwrites that output file. Customize the template and configuration before sending any letter.

The generator replaces these exact markers in the template's body paragraphs:

| Template marker | Configuration field |
| --- | --- |
| `[Date]` | `application.date` |
| `[Organization]` | `organization.name` |
| `[Location or Remote]` | `organization.location` and `work_arrangement.mode` |
| `[Exact Job Title]` | `job.exact_title` |
| `[Hiring Manager Name or Hiring Team]` | `hiring.recipient` |
| `[specific job requirement from the posting]` | `job.key_requirement` |
| `[specific application or platform]` | `job.application_or_platform` |
| `[specific business or technical priority]` | `job.business_priority` |

`John Doe` is ordinary template text, not an automatically replaced marker; edit it in your copy of the Word template. The optional remote-readiness sentence is added to the paragraph beginning `I would welcome the opportunity` when enabled for a remote job.

Older templates using `[specific COBOL support, maintenance, or modernization requirement from the posting]` remain supported. For non-technical jobs, `job.application_or_platform` can describe a program or area of work.

### Example: Python developer
For a Python developer role, replace the `job` object in your configuration with details from the posting, for example:

```json
"job": {
  "exact_title": "Python Developer",
  "key_requirement": "developing and testing Python applications",
  "application_or_platform": "data processing platform",
  "business_priority": "reliable and timely data delivery"
}
```

Keep the other configuration sections and review the template wording before generating the letter.

## Running tests
1. In VS Code, select the `.venv` interpreter.
2. Run **Terminal > Run Task > Install test dependencies** once.
3. Run **Terminal > Run Task > Run tests**.

Alternatively, from the project folder run `.venv\Scripts\python.exe -m pytest`.

## Config tips
- `application.date`: `today` or an ISO date such as `2026-12-28`.
- `hiring.recipient`: `Hiring Team` or the hiring manager's name.
- `work_arrangement.mode`: `remote`, `on-site`, or `hybrid`.
- For `on-site` or `hybrid`, set `within_accepted_counties` to true only after confirming the job is in a location acceptable to you. The sample `accepted_on_site_counties` lists fictional locations; replace them with your preferences. This list is informational: the script checks the confirmation flag, not the location or the list.
- Remote readiness language is optional; no disability or transportation details are inserted.

## Troubleshooting
- **Template not found:** ensure the Word file is in the project folder and `files.template` matches its exact filename.
- **ModuleNotFoundError: docx:** select the `.venv` interpreter and run the Install dependencies task.
- **Output file is open:** close it in Word before generating again.
