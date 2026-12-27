# Security Policy

## Scope

This repository is the foundation of the PinoSys R&D ecosystem. Security requirements apply to code, dependencies, configuration, data models, APIs, integrations and deployment artifacts.

## Reporting

Do not disclose vulnerabilities publicly before coordinated remediation. Report suspected security issues privately to the repository owner through the repository's configured private contact channel.

## Baseline requirements

- Least privilege and server-side authorization.
- Explicit organization/tenant boundaries before multi-organization data is stored.
- Secure session and credential handling.
- Input validation and output encoding.
- No secrets or personal/restricted research data in source control.
- Auditable security-relevant actions.
- Dependency and supply-chain checks.
- Environment separation.
- Backups and tested restore procedures before production use.
- Privacy-by-design and data minimization.

## Disclosure

Do not publish exploit details, credentials, private records or sensitive operational data in issues, pull requests or logs.
