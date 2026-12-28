"""End-to-end tests for tailor_cover_letter.py using synthetic data only."""
import json
import subprocess
import sys
from pathlib import Path

import pytest  # pyright: ignore[reportMissingImports]

Document = pytest.importorskip("docx").Document

SCRIPT = Path(__file__).resolve().parents[1] / "tailor_cover_letter.py"


def make_project(tmp_path, mode="remote", accepted=False):
    template = tmp_path / "template.docx"
    doc = Document()
    for text in (
        "[Date]",
        "Hiring Manager",
        "[Organization]",
        "[Location or Remote]",
        "Re: [Exact Job Title]",
        "Dear [Hiring Manager Name or Hiring Team],",
        "Your need for [specific COBOL support, maintenance, or modernization requirement from the posting] matches my background.",
        "I would welcome the opportunity to help [Organization] maintain its [specific application or platform] and address [specific business or technical priority].",
        "Sincerely,",
        "Test Applicant",
        "QUICK CUSTOMIZATION CHECKLIST - REMOVE BEFORE SENDING",
        "This checklist must not be in the final letter.",
    ):
        doc.add_paragraph(text)
    doc.save(template)
    config = {
        "application": {"date": "2026-12-28"},
        "organization": {"name": "Example Systems", "location": "Metropolis, SomeState"},
        "job": {
            "exact_title": "COBOL Support Developer",
            "key_requirement": "maintaining COBOL batch applications",
            "application_or_platform": "inventory system",
            "business_priority": "production reliability",
        },
        "hiring": {"recipient": "Hiring Team"},
        "work_arrangement": {
            "mode": mode,
            "within_accepted_counties": accepted,
            "mention_remote_readiness": True,
        },
        "files": {"template": template.name, "output": "generated.docx"},
    }
    config_file = tmp_path / "job_config.json"
    config_file.write_text(json.dumps(config, indent=2), encoding="utf-8")
    return config, config_file, template, tmp_path / "generated.docx"


def run_app(config_file):
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--config", str(config_file)],
        capture_output=True, text=True, check=False,
    )


def letter_text(path):
    return "\n".join(p.text for p in Document(path).paragraphs)


def test_generates_customized_letter_and_preserves_template(tmp_path):
    config, config_file, template, output = make_project(tmp_path)
    original_bytes = template.read_bytes()
    result = run_app(config_file)
    assert result.returncode == 0, result.stderr
    assert output.is_file()
    text = letter_text(output)
    for expected in (
        "December 28, 2026", "Example Systems", "COBOL Support Developer",
        "Hiring Team", "maintaining COBOL batch applications",
        "inventory system", "production reliability", "collaborate remotely",
    ):
        assert expected in text
    assert "QUICK CUSTOMIZATION CHECKLIST" not in text
    assert "This checklist must not" not in text
    assert "[" not in text
    assert template.read_bytes() == original_bytes


def test_onsite_requires_county_confirmation(tmp_path):
    _, config_file, _, output = make_project(tmp_path, mode="on-site", accepted=False)
    result = run_app(config_file)
    assert result.returncode != 0
    assert "within accepted counties" in result.stderr
    assert not output.exists()


def test_onsite_with_confirmation_does_not_add_remote_sentence(tmp_path):
    _, config_file, _, output = make_project(tmp_path, mode="on-site", accepted=True)
    result = run_app(config_file)
    assert result.returncode == 0, result.stderr
    assert "collaborate remotely" not in letter_text(output)


def test_rejects_invalid_date(tmp_path):
    config, config_file, _, output = make_project(tmp_path)
    config["application"]["date"] = "12/28/2026"
    config_file.write_text(json.dumps(config), encoding="utf-8")
    result = run_app(config_file)
    assert result.returncode != 0
    assert "YYYY-MM-DD" in result.stderr
    assert not output.exists()


def test_rejects_missing_required_job_title(tmp_path):
    config, config_file, _, output = make_project(tmp_path)
    config["job"]["exact_title"] = ""
    config_file.write_text(json.dumps(config), encoding="utf-8")
    result = run_app(config_file)
    assert result.returncode != 0
    assert "job.exact_title" in result.stderr
    assert not output.exists()


def test_refuses_to_overwrite_template(tmp_path):
    config, config_file, template, _ = make_project(tmp_path)
    config["files"]["output"] = template.name
    config_file.write_text(json.dumps(config), encoding="utf-8")
    original_bytes = template.read_bytes()
    result = run_app(config_file)
    assert result.returncode != 0
    assert "refusing to overwrite" in result.stderr
    assert template.read_bytes() == original_bytes


def test_missing_template_reports_error(tmp_path):
    _, config_file, template, output = make_project(tmp_path)
    template.unlink()
    result = run_app(config_file)
    assert result.returncode != 0
    assert "template not found" in result.stderr.lower()
    assert not output.exists()


def test_included_acme_example_and_template(tmp_path):
    root = SCRIPT.parent
    config = json.loads((root / "job_config.example.json").read_text(encoding="utf-8"))
    template = root / config["files"]["template"]
    (tmp_path / template.name).write_bytes(template.read_bytes())
    config_file = tmp_path / "job_config.example.json"
    config_file.write_text(json.dumps(config), encoding="utf-8")

    result = run_app(config_file)

    assert result.returncode == 0, result.stderr
    text = letter_text(tmp_path / config["files"]["output"])
    for expected in (
        "Acme Inc.",
        "Customer Support Specialist",
        "responding to customer inquiries and resolving issues",
        "customer support program",
        "timely and helpful customer service",
        "collaborate remotely",
    ):
        assert expected in text
    assert "[" not in text
    assert "COBOL" not in text
