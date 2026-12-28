# COBOL Cover Letter Generator (VS Code)

## First-time setup (Windows 11)
1. Extract this ZIP to a folder and open that **folder** in VS Code.
2. Copy `cover_letter_template.docx` from your previously downloaded cover letter into the project folder. The template is not bundled in this ZIP.
3. In the VS Code terminal, run `py -m venv .venv`.
4. Select the interpreter: Ctrl+Shift+P > **Python: Select Interpreter** > `.venv\Scripts\python.exe`.
5. Run **Terminal > Run Task > Install dependencies**.
6. Edit `job_config.json` with employer and job details.
7. Press **F5** to generate/debug the letter, or choose **Terminal > Run Build Task** (Ctrl+Shift+B).

The generated `.docx` filename is controlled by `files.output` in `job_config.json`. The original template is never overwritten.

## Config tips
- `application.date`: `today` or an ISO date such as `2026-12-28`.
- `hiring.recipient`: `Hiring Team` or the hiring manager's name.
- `work_arrangement.mode`: `remote`, `on-site`, or `hybrid`.
- For `on-site` or `hybrid`, set `within_accepted_counties` to true only after confirming the job is in Metropolis County or Smallville County, SomeState, USA. The script checks this flag, not geographic coordinates.
- Remote readiness language is optional; no disability or transportation details are inserted.

## Troubleshooting
- **Template not found:** ensure the Word file is in the project folder and `files.template` matches its exact filename.
- **ModuleNotFoundError: docx:** select the `.venv` interpreter and run the Install dependencies task.
- **Output file is open:** close it in Word before generating again.
