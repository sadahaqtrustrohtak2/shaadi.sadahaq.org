# SadaHaq Shaadi Matrimony Platform Replica
**Platform Canonical Domain**: `shaadi.sadahaq.org` | `replica.sadahaq.org`  
**Host Location**: `datahub` (34.131.252.82) | Port: `3012`  
**Database**: SQLite (`data/shaadi.db`) / PostgreSQL compatible schema

## Architecture & Features
- **Frontend SPA / Pages**:
  - `index.html`: Hero banner, quick search widget, verified Haryana matches.
  - `profile-search.html`: Filter by gender, religion, district, caste, age.
  - `profile-detail.html`: Full candidate dossier with education, career, bio.
  - `register.html`: Public free registration with mobile validation.
  - `dashboard.html`: Member recommendations, outgoing connect requests.
- **Backend REST API**:
  - `GET /api/health`: Service telemetry & status.
  - `GET /api/profiles/search`: Dynamic query filtering.
  - `GET /api/profiles/<id>`: Full profile view.
  - `POST /api/auth/register`: Real profile persistence to DB.
  - `POST /api/interests/send`: Real connect request storage.
  - `GET /api/interests`: List connect requests.
- **Governance Compliance**:
  - Warm Cream & Gold Palette (#FFF8F0, #F5EDE0, #D4AF37, #2C1810, #C85A32, #197D09).
  - Zero pure black, zero cool greys, zero dark overlays.
  - Real database commits, zero fake endpoints.
