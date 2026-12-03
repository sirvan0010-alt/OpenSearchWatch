# Security policy

## Supported scope
Report vulnerabilities in this repository's code, dependencies, data handling or workflow configuration privately to the repository owner through GitHub's private vulnerability reporting feature (if enabled). Do not publish exploit details before a fix is available.

## Security design
- No face recognition, face embeddings, biometric templates or person matching.
- No camera media upload or central video storage.
- No credentials in source files; use GitHub Actions secrets only when a future integration strictly requires them.
- Collector uses HTTPS, bounded pagination, request timeouts and a fixed INTERPOL host.
- Local event intake must bind to loopback or a trusted LAN and must not be exposed directly to the internet.

## Incident response
Disable the affected workflow/service, preserve relevant application logs without collecting unnecessary personal data, rotate any exposed credentials, patch dependencies and document the impact. Do not publish personal information about suspected attackers or affected individuals.
