# Using JobApplicationAutomator
  
  This tool creates a cover letter from a Word template and a JSON configuration.
  See the README for setup instructions, a fictional Acme example, and the
  supported template markers.
  
  Set the employer, job, hiring recipient, and work arrangement in the
  configuration. For on-site or hybrid work, confirm that the location is
  acceptable before setting `within_accepted_counties` to true. The tool checks
  this flag, not the location or the informational list of counties.
  
  Run the generator with `python tailor_cover_letter.py --config job_config.json`.
  It writes a new document and does not overwrite the original template.
  Review the generated letter and customize your template before sending it.
  