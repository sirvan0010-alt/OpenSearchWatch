# OpenSearchWatch

**Community-assisted public notice awareness — without facial recognition or person tracking.**

OpenSearchWatch is an open-source project for monitoring the availability and status of official public missing-person and wanted-person notices. It is designed to help people reach the original issuing authority's information and report genuinely relevant observations through official channels.

> **This project does not identify people.** It does not ingest face images, create biometric templates, compare camera footage with notices, track individuals, or automatically accuse or report a person based on appearance.

## What it does

- Polls the public INTERPOL Notices API for notice identifiers and metadata needed to track updates.
- Keeps only a minimal local index: notice type, official notice ID, source URL, retrieval time and status.
- Does not download or republish notice photographs, names, dates of birth, allegations, or other personal details.
- Opens the original official notice for a person to review.
- Provides a local-only event intake example for generic camera motion/person-detection events. Camera events are not matched to people or notices.
- Includes safeguards against stale data, source failures, accidental personal-data collection and false-positive claims.

## What it deliberately does not do

- Facial recognition, face embeddings, face search, watchlists or biometric databases.
- Matching CCTV, doorbell or NVR footage against public notices.
- Central collection of camera images, video, audio, plate numbers or visitor identities.
- Automatic alerts to police that a particular passer-by is a wanted person.
- Scraping unofficial criminal databases or treating an INTERPOL notice as proof of guilt.

## Data sources

- [INTERPOL public Red Notices](https://www.interpol.int/en/How-we-work/Notices/View-Red-Notices)
- [INTERPOL public Yellow Notices](https://www.interpol.int/en/How-we-work/Notices/Yellow-Notices)
- [INTERPOL Notices overview](https://www.interpol.int/en/How-we-work/Notices)

The collector uses the public INTERPOL Notices web service at `https://ws-public.interpol.int/notices/v1/`. The service's public endpoints and response structure are documented by a community-maintained OpenAPI description; see [the API specification](https://github.com/bundesAPI/interpol-api). The official INTERPOL pages remain the authoritative source. This project is not affiliated with or endorsed by INTERPOL.

INTERPOL states that a Red Notice is a request to law enforcement to locate and provisionally arrest a person; it is **not** an international arrest warrant. A Yellow Notice is a police alert to help locate a missing person. Public notices are a subset of all notices.

## Quick start

Requirements: Python 3.11+

```bash
python -m venv .venv
# Linux/macOS:
. .venv/bin/activate
# Windows PowerShell:
# .venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
python -m opensearchwatch.collector --output data/notices-index.json
```

The collector stores only notice identifiers and minimal operational metadata. It intentionally does not retrieve individual notice details or image endpoints.

Run tests:

```bash
python -m unittest discover -s tests -v
```

## Scheduled refresh

The GitHub Actions workflow checks upstream API availability daily; it deliberately does not download or publish a list of people. To refresh your own local minimal cache, schedule the collector on your own computer (for example with Windows Task Scheduler or cron). The local `data/` directory is gitignored and is never uploaded by this project.

## Camera event intake

See [docs/CAMERA_EVENTS.md](docs/CAMERA_EVENTS.md). Hikvision/ONVIF/NVR integrations are limited to generic event signals such as motion or a camera health event. Events remain on the owner's local network. No frame or identity is sent to GitHub or this service.

For Windows installation and daily local refresh, see [docs/WINDOWS_INSTALL.md](docs/WINDOWS_INSTALL.md). See [ARCHITECTURE.md](ARCHITECTURE.md) for the trust boundaries and data flow.

## Reporting an observation

If you believe you have information relevant to an official notice:

1. Open the official notice from the source link.
2. Check that the notice is still active and that the information is current.
3. Do not confront, follow, detain, photograph, or publicly identify anyone.
4. Contact the police or authority named by the official source using its published channel.
5. Provide only what you directly observed; clearly distinguish facts from assumptions.

Never submit a report based solely on resemblance, a camera alert, or an automated score.

## Project status

Early-stage reference implementation. The collector and tests are provided; this is not a police service, emergency channel, identity verification system, or production-ready camera product.

## License

MIT. See [LICENSE](LICENSE).
