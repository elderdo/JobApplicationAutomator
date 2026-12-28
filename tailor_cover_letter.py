#!/usr/bin/env python3
"""Customize a Word cover letter from a structured JSON job configuration.

Install: pip install python-docx
Run: python tailor_cover_letter.py --config job_config.json
"""
import argparse
import json
import re
from datetime import date, datetime
from importlib import import_module
from pathlib import Path

try:
    Document = import_module('docx').Document
except ImportError as exc:
    raise SystemExit(
        'Missing dependency: install python-docx with '
        '`python -m pip install python-docx`.'
    ) from exc


def required(obj, key, context):
    value = obj.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{context}.{key} must be a nonempty string")
    return value.strip()


def job_date(value):
    if value == 'today':
        return date.today().strftime('%B %d, %Y')
    try:
        return datetime.strptime(value, '%Y-%m-%d').strftime('%B %d, %Y')
    except ValueError as exc:
        raise ValueError('application.date must be today or YYYY-MM-DD') from exc


def replace_text(paragraph, substitutions):
    # Preserve paragraph styling. The supplied template uses plain paragraphs.
    original = paragraph.text
    changed = original
    for old, new in substitutions.items():
        changed = changed.replace(old, new)
    if changed != original:
        if paragraph.runs:
            paragraph.runs[0].text = changed
            for run in paragraph.runs[1:]:
                run.text = ''
        else:
            paragraph.add_run(changed)


def main():
    parser = argparse.ArgumentParser(description='Customize a DOCX cover letter for one job.')
    parser.add_argument('--config', required=True, type=Path, help='Path to JSON job configuration')
    args = parser.parse_args()
    config_path = args.config.resolve()
    cfg = json.loads(config_path.read_text(encoding='utf-8'))
    application = cfg['application']; organization = cfg['organization']; job = cfg['job']
    hiring = cfg['hiring']; work = cfg['work_arrangement']; files = cfg['files']
    org = required(organization, 'name', 'organization')
    title = required(job, 'exact_title', 'job')
    manager = required(hiring, 'recipient', 'hiring')
    requirement = required(job, 'key_requirement', 'job')
    platform = required(job, 'application_or_platform', 'job')
    priority = required(job, 'business_priority', 'job')
    mode = required(work, 'mode', 'work_arrangement').lower()
    if mode not in ('remote', 'on-site', 'hybrid'):
        raise ValueError('work_arrangement.mode must be remote, on-site or hybrid')
    location = required(organization, 'location', 'organization')
    if mode in ('on-site', 'hybrid') and not work.get('within_accepted_counties', False):
        raise ValueError('On-site or hybrid work must be confirmed within accepted counties.')
    template = (config_path.parent / required(files, 'template', 'files')).resolve()
    output = (config_path.parent / required(files, 'output', 'files')).resolve()
    if template == output:
        raise ValueError('Output must differ from the template; refusing to overwrite it.')
    if not template.is_file():
        raise FileNotFoundError(f'Cover letter template not found: {template}')
    date_text = job_date(required(application, 'date', 'application'))
    greeting = f'Dear {manager},' if manager.lower() not in ('hiring team', 'hiring manager') else f'Dear {manager},'
    subs = {
        '[Date]': date_text,
        '[Organization]': org,
        '[Location or Remote]': f'{location} ({mode})',
        '[Exact Job Title]': title,
        '[Hiring Manager Name or Hiring Team]': manager,
        '[specific job requirement from the posting]': requirement,
        '[specific COBOL support, maintenance, or modernization requirement from the posting]': requirement,
        '[specific application or platform]': platform,
        '[specific business or technical priority]': priority,
        'Dear [Hiring Manager Name or Hiring Team],': greeting,
    }
    doc = Document(template)
    for paragraph in doc.paragraphs:
        replace_text(paragraph, subs)
        if paragraph.text.strip() == 'Hiring Manager':
            paragraph.text = manager
    # The template contains an author-only checklist; omit it and all following paragraphs.
    for index, paragraph in enumerate(list(doc.paragraphs)):
        if paragraph.text.startswith('QUICK CUSTOMIZATION CHECKLIST'):
            for item in list(doc.paragraphs)[index:]:
                item._element.getparent().remove(item._element)
            break
    # Optional positive remote-working sentence, with no personal medical disclosure.
    if mode == 'remote' and work.get('mention_remote_readiness', True):
        for paragraph in doc.paragraphs:
            if paragraph.text.startswith('I would welcome the opportunity'):
                paragraph.add_run(' I am well equipped to collaborate remotely and provide responsive support when critical issues require attention.')
                break
    leftovers = re.findall(r'\[[^\]]+\]', '\n'.join(p.text for p in doc.paragraphs))
    if leftovers:
        raise ValueError('Unfilled placeholders: ' + ', '.join(sorted(set(leftovers))))
    output.parent.mkdir(parents=True, exist_ok=True)
    doc.save(output)
    print(f'Created: {output}')

if __name__ == '__main__':
    try:
        main()
    except (ValueError, KeyError, FileNotFoundError, json.JSONDecodeError) as exc:
        raise SystemExit(f'Error: {exc}')
