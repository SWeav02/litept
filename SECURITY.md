# Security Policy

## Supported Versions

Security fixes and dataset corrections are provided for the latest `1.x` release.

| Version | Supported |
| ------- | --------- |
| `1.x` (latest) | Yes |
| `< 1.0` | No |

## Security Model

- **Offline-first & zero telemetry**: PeriLens bundles its full dataset locally and makes no network requests unless the user checks for updates (daily optional check on desktop, or manual click) or opens an external reference link.
- **Verified updates**: The built-in updater only queries `api.github.com/repos/SWeav02/perilens/releases/latest`, restricts downloads strictly to official GitHub release asset hosts, and verifies `SHA256SUMS.txt` before opening a downloaded installer.

## Reporting a Vulnerability

Please **do not** open a public issue for security vulnerabilities. Instead, use GitHub's private **Security Advisories** tab on the repository (`Security → Report a vulnerability`) with steps to reproduce and affected OS/version details.
