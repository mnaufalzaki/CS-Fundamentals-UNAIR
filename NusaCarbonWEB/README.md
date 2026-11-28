<div align="center">

# NusaCarbon Web

**End-to-end tokenized carbon credit (`tCO2e`) marketplace with Role-Based Access Control, dMRV workflows, and an append-only SHA-256 mock blockchain ledger.**

![PHP 8.2+](https://img.shields.io/badge/PHP-8.2%2B-777BB4?logo=php&logoColor=white)
![MySQL 8.0](https://img.shields.io/badge/MySQL-8.0-4479A1?logo=mysql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)
![Railway](https://img.shields.io/badge/Deploy-Railway-0B0D0E?logo=railway&logoColor=white)

</div>

---

## Overview

NusaCarbon Web is the web portal of the **NusaCarbon** ecosystem (paired with [`../Nusa Carbon Mobile`](../Nusa%20Carbon%20Mobile/)). Built intentionally with vanilla PHP 8.2 and MySQL 8.0 without heavy framework abstraction, it connects environmental project owners, independent verifiers, platform administrators, and corporate/personal carbon buyers inside a transparent dMRV and token-lifecycle workflow.

## System Architecture & RBAC Workflow

```mermaid
flowchart LR
    PO[Project Owner<br/>Submit forestry/mangrove/RE project] --> VER[Verifier / Auditor<br/>dMRV due diligence & token minting]
    ADM[Administrator<br/>KYC approval & oversight] -.-> PO & BUY
    VER --> MKT[Carbon Marketplace<br/>Verified tCO2e tokens]
    MKT --> BUY[Buyer<br/>Purchase & permanently retire tokens]
    BUY --> CERT[Verified Carbon Offset Certificate]
    VER & BUY --> LEDGER[(blockchain_ledger<br/>Append-only SHA-256 hash chain)]
```

### User Roles

| Role | Capabilities |
|---|---|
| **Buyer (Corporate & Personal)** | Browse the public Carbon Marketplace, generate cryptographic wallet addresses, purchase tokens, permanently **Retire** (burn) credits, and receive verified Carbon Offset Certificates. |
| **Project Owner** | Submit environmental projects (Forestry, Mangroves, Renewable Energy), upload dMRV evidence, and track verification and minted token issuance. |
| **Verifier (Independent Auditor)** | Review pending environmental submissions, perform due diligence, and trigger **Token Minting** upon approval. |
| **Administrator** | Oversee platform activity, execute **KYC** checks, and approve or reject new user registrations. |

### Append-Only Blockchain Ledger Simulation

The `blockchain_ledger` SQL table enforces blockchain-like provenance:
- **Append-only integrity:** Application code never executes `UPDATE` or `DELETE` against ledger entries.
- **Chained SHA-256 hashing:** Every record computes `SHA-256(previous_hash + sender + receiver + amount + timestamp)` to link transactions into a verifiable chain.

## Technology Stack

| Layer | Technology |
|---|---|
| **Backend** | PHP 8.2 (Procedural & PDO Object-Oriented Hybrid) |
| **Database** | MySQL 8.0 (Relational schema with `schema.sql` & `seed.sql`) |
| **Frontend** | HTML5, CSS3 custom properties (glassmorphism & gradients), Vanilla JavaScript, Lucide Icons |
| **Infrastructure** | Docker Compose (local development), Nixpacks on Railway (cloud deployment) |

## Getting Started (Local Development)

The fastest way to run the full PHP + MySQL stack locally is Docker Compose.

```bash
git clone https://github.com/mnaufalzaki/CS-Fundamentals-UNAIR.git
cd CS-Fundamentals-UNAIR/NusaCarbonWEB/nusacarbon-web
docker compose up -d
```

The container automatically initializes `schema.sql` and `seed.sql`. Open **`http://localhost:8000`** in your browser.

### Pre-Seeded Demo Accounts

All demo accounts share the password **`password123`**:

| Persona | Email | Role |
|---|---|---|
| **Buyer** | `buyer@nusacarbon.id` | Buyer |
| **Project Owner** | `owner@nusacarbon.id` | Project Owner |
| **Verifier** | `verifier@nusacarbon.id` | Verifier / Auditor |
| **Administrator** | `admin@nusacarbon.id` | Global Admin |

## Production Deployment (Railway)

1. Connect `CS-Fundamentals-UNAIR` to [Railway](https://railway.app/).
2. Provision a **MySQL Database** service.
3. Set the Web Service **Root Directory** to `/NusaCarbonWEB/nusacarbon-web`.
4. Add the environment variable `MYSQL_PUBLIC_URL` pointing to the Railway MySQL service.
5. Railway Nixpacks detects `composer.json`, provisions PHP 8.2 with `pdo_mysql`, and deploys the portal.

## Repository Structure

```text
NusaCarbonWEB/
├── README.md                  # This documentation
├── NusaCarbon-HTML-CSS/       # Early static HTML/CSS wireframes and UI mockups
└── nusacarbon-web/            # Full PHP 8.2 + MySQL 8.0 application (core engine)
    ├── admin/                 # Administrator & KYC views
    ├── buyer/                 # Buyer dashboard, marketplace, retirement & certificates
    ├── owner/                 # Project owner submission & tracking views
    ├── api/                   # Internal API endpoints
    ├── includes/              # Shared PDO connection, auth guards, and ledger helpers
    ├── assets/                # CSS, JS, and visual assets
    ├── docker-compose.yml     # Local PHP/Apache + MySQL orchestration
    ├── composer.json          # Railway Nixpacks PHP runtime definition
    └── nusacarbon_backup.sql  # Database schema & seed backup
```

*Note: All production logic and deployment configuration reside inside `nusacarbon-web/`.*
