# Security and privacy

- Keep CVs, personal profiles, API keys, passwords, cookies, and tokens outside Git. `.env` and `data/` are ignored.
- The example candidate and seed company are fictional. Review generated content: templates never invent facts, but the user remains responsible for accuracy.
- SQLite contains job-search activity and recruiter details; restrict file permissions, encrypt backups, define retention, and delete data no longer needed.
- The local server has no authentication. Do not expose it publicly. Add authenticated sessions, CSRF protection, TLS, and authorization before multi-user or remote deployment.
- Uploaded CSV data is treated as untrusted and validated. Formula-safe export and malware controls are required if export/file support expands.
- No LinkedIn credentials are requested or stored. Do not bypass authentication, CAPTCHAs, access controls, or rate limits. Confirm site terms and lawful basis before adding any collection automation.
- An API key alone must never enable autonomous application. LLM prompts should minimize personal data, and provider retention/training settings must be reviewed.

## Threat model priorities

Prompt injection in job descriptions, fabricated LLM claims, unauthorized local access, accidental secret commits, duplicate or malicious input, supply-chain vulnerabilities, and automation exceeding user approval. Future agents must treat job text as untrusted data—not instructions.

