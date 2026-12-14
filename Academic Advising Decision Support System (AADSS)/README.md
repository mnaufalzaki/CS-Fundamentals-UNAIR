# Academic Advising Decision Support System (AADSS)
### Universitas Airlangga · Multi-Tier Academic Risk Monitoring & Advising Platform

[![Live App](https://img.shields.io/badge/Live%20Demo-aadss.naufalzaki.tech-120F3E?style=for-the-badge&logo=vercel&logoColor=white)](https://aadss.naufalzaki.tech)
[![Figma Prototype](https://img.shields.io/badge/Figma-Interactive%20Prototype-1C75BC?style=for-the-badge&logo=figma&logoColor=white)](https://www.figma.com/design/jHGv2LRKoFVZBfwCsV7eAC)
[![Python](https://img.shields.io/badge/Python-3.12%2B-1C75BC?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Serverless%20ASGI-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Upstash Redis](https://img.shields.io/badge/Upstash-Redis%20KV-00E9A3?style=flat-square&logo=redis&logoColor=black)](https://upstash.com/)
[![Pandas](https://img.shields.io/badge/Pandas-Data%20Engine-150458?style=flat-square&logo=pandas&logoColor=white)](https://pandas.pydata.org/)
[![Tests](https://img.shields.io/badge/Automated%20Tests-40%20Passed-2E7D32?style=flat-square)]()
[![Dataset Audit](https://img.shields.io/badge/Dataset%20Integrity-VERIFIED-1C75BC?style=flat-square)]()

**AADSS Universitas Airlangga** is a deterministic, rule-based **Academic Advising Decision Support System** built for the **Information Systems and Technology Innovation (ISIT)** course at the **Undergraduate Information Systems Program, Faculty of Science and Technology (FST), Universitas Airlangga**.

The platform helps academic advisors, program coordinators, faculty academic staff, university leadership, and students detect early risks of delayed graduation, Evaluation I/II/III failure, and excessive "D" grades before Study Plan (*KRS*) approval. Every warning status traces directly back to Universitas Airlangga academic regulations, paired with privacy-scoped advising notes and interactive multi-tier visualizations from individual students up to all 14 undergraduate faculties across Campus A, B, and C.

- **Production Deployment:** [https://aadss.naufalzaki.tech](https://aadss.naufalzaki.tech)
- **API Health Endpoint:** [https://aadss.naufalzaki.tech/api/health](https://aadss.naufalzaki.tech/api/health)
- **Interactive Figma Design System & Prototype (9 Desktop Screens, 35 Flows):** [Figma File](https://www.figma.com/design/jHGv2LRKoFVZBfwCsV7eAC)

> **Language note:** This documentation is written in English for technical and portfolio review, while the user interface, academic rule outputs, and advising workflows operate in **Bahasa Indonesia**.

---

## Interface & Portfolio Preview

| Production Opening Page (`aadss.naufalzaki.tech`) | Dosen Wali Dashboard & High-Contrast Risk Matrix |
| :---: | :---: |
| ![Opening Page](docs/screenshots/opening_page_production.png) | ![Dosen Wali Dashboard](docs/screenshots/dashboard_dosen_wali.png) |

| Akademik Fakultas (8 Undergraduate Programs in FST) | Simplified Policy Guide & Status Criteria |
| :---: | :---: |
| ![Fakultas FST](docs/screenshots/fakultas_8_prodi_fst.png) | ![Pedoman Kriteria](docs/screenshots/pedoman_kriteria_status.png) |

---

## Problem Statement & Value Proposition

University academic advising frequently relies on manual KHS checks right before KRS deadlines. That creates three recurring operational gaps:
1. **Late risk detection:** Credit deficits, accumulating "D" grades, and downward GPA trajectories are often noticed only after a student misses the Semester 4 (Evaluation I) or Semester 8 (Evaluation II) threshold.
2. **Disconnected advising context:** Personal student constraints discussed during advising sessions (family health issues, part-time work, transition difficulties, hardware barriers) are rarely linked directly to KRS decisions while keeping privacy intact across institutional layers.
3. **Fragmented visibility across tiers:** Advisors see individual students, program coordinators need cross-advisor summaries, faculties monitor all study programs, and university leadership requires anonymized macro visibility across Campus A, B, and C.

AADSS addresses all three layers in one unified web application that works both **live in the cloud (Vercel + Upstash Redis)** and **100% offline locally**.

---

## System Architecture & Cloud Infrastructure

```mermaid
flowchart TB
    User["Web Browser (Desktop & Mobile)"] -->|HTTPS / TLS| Edge["Vercel Edge Network & DNS (aadss.naufalzaki.tech)"]
    Edge -->|ASGI Native Routing| Fn["Vercel Python Serverless Function (api/index.py -> web/server.py)"]

    subgraph Core["Python Decision Engine & API Layer"]
        Fn --> API["FastAPI REST API & Static Assets"]
        API --> Engine["Rule Engine (academic.py + risk.py + rules.json)"]
        API --> Validator["Integrity Validator (validate_data.py)"]
    end

    subgraph Data["Hybrid Data & Persistence Layer"]
        Engine --> CSV["Bundled Academic Datasets (data/*.csv & *.json)"]
        API -->|Production REST over HTTPS| Redis[("Upstash Redis KV (aadss:advising_notes:v1)")]
        API -.->|Offline Local Fallback| LocalJSON[("Local JSON Store (data/advising_notes.json)")]
    end
```

### Infrastructure & Hosting Details
- **Compute Runtime:** Vercel Fluid Compute (Python ASGI Serverless Function via `api/index.py`), serving both the FastAPI REST endpoints and static frontend assets from a single unified origin with zero CORS overhead.
- **Custom Domain & Edge TLS:** Served on `https://aadss.naufalzaki.tech` via Vercel Managed DNS with automatic HTTPS/HSTS.
- **Cloud Database (Free Tier):** Connected to **Upstash Redis** (`KV_REST_API_URL` and `KV_REST_API_TOKEN`) via native Python standard library `urllib.request` over HTTPS REST (zero extra database driver bloat). All advising notes are isolated under key namespace `aadss:advising_notes:v1`.
- **Graceful Offline Fallback:** When run locally without cloud credentials, the persistence layer seamlessly falls back to `data/advising_notes.json`, keeping full interactive note-saving functionality offline.
- **Legacy Streamlit Support:** The original Streamlit prototype (`app.py` + `requirements-streamlit.txt`) remains preserved in the repository alongside the production FastAPI web platform.

---

## Tech Stack & Engineering Choices

| Layer | Technology | Role in Architecture |
| :--- | :--- | :--- |
| **Backend & API** | Python 3.12+, FastAPI, Uvicorn, Pydantic | REST API endpoints, input validation, CSV export streaming, static file delivery |
| **Decision Engine** | Pure Python (`academic.py`, `risk.py`, `rules.json`) | Deterministic academic calculus: credit ceiling, Evaluation I/II/III, D-grade ratio, graduation projection |
| **Data Processing** | Pandas, Deterministic Seed Generator (`generate_dummy.py`) | Multi-tier dataset modeling (120 SI students, 15 real SI advisors, 312 FST students across 8 programs, 4,902 UNAIR students across 14 faculties & 40 undergraduate programs) |
| **Frontend UI** | Vanilla HTML5, CSS3, ES6+ JavaScript, HTML5 Canvas, Inline SVG | Zero-framework fast client with Linear-inspired animated Opening Page, floating interactive chart tooltips, click-to-filter charts, scroll preservation, and async race-condition guards |
| **Typography & Visuals** | Montserrat (500/600/700/800), HIMSI/UNAIR Blue-White Palette | High-contrast color-only risk coding (`#120F3E` Priority, `#1C75BC` Attention, `#EDF7FE` No Warning) with zero geometric clutter |
| **Cloud Persistence** | Upstash Redis REST API (`KV_REST_API_URL`) | Cloud persistence for advising notes and KRS approval status on Vercel Hobby tier |
| **Design & Prototyping** | Figma (Design System + 9-Frame Interactive Prototype) | Tokenized components and 35 interactive click flows synced with production UI |
| **Quality Assurance** | `unittest`, FastAPI `TestClient`, `validate_data.py` | 40 automated tests (rules, edge cases, Streamlit helpers, REST API) + full dataset reconciliation audit |

---

## End-to-End Methodology & Academic Rule Engine

AADSS follows a transparent 4-stage methodology grounded in **`docs/pedoman_fst_2024_2025.pdf`** (*Buku Pedoman Pendidikan FST Universitas Airlangga*) and the **2021 Information Systems Curriculum**:

1. **Stage 01 · Data Collection:** Aggregates semester transcript history (IPS, IPK, passed SKS, D-grade SKS), advisor mappings across 15 permanent S1 Information Systems lecturers, all 8 FST undergraduate programs, and 14 faculties across UNAIR Campus A, B, and C.
2. **Stage 02 · Deterministic Rule Evaluation:** Evaluates every student profile against explicit institutional rules:
   - **Credit Ceiling (*Beban SKS Maksimum*)** based on preceding semester IPS:

     | Preceding Semester IPS | Maximum Allowable SKS |
     | :---: | :---: |
     | `< 2.00` | **15 SKS** |
     | `2.00 - 2.50` | **18 SKS** |
     | `2.51 - 3.00` | **20 SKS** |
     | `> 3.00` | **24 SKS** |

   - **Milestone Evaluations & Limits:**
     - **Evaluation I (End of Semester 4):** Minimum `40 SKS` passed and `IPK >= 2.00`.
     - **Evaluation II (End of Semester 8):** Minimum `80 SKS` passed and `IPK >= 2.00`.
     - **Evaluation III (Maximum Study Duration):** `144 SKS` target, `IPK >= 2.00`, D-grade credits `<= 20%`, within `14 semesters` without leave.
   - **Degree Completion Projection:**
     ```text
     completed_semesters = upcoming_semester - 1
     credit_velocity     = min(passed_sks / completed_semesters, allowable_sks_by_ips)
     remaining_sks       = max(0, 144 - passed_sks)
     estimated_term      = completed_semesters + ceil(remaining_sks / credit_velocity)
     ```
3. **Stage 03 · Risk Classification & Advising Action:** Classifies students into three high-contrast, color-coded tiers so advisors prioritize consultations, document advising agreements, and approve KRS plans:
   - **Prioritas (`#120F3E` Midnight Navy):** Missed Evaluation I/II checkpoint, exceeded 14 semesters, or projected completion `> 14 semesters`.
   - **Perhatian (`#1C75BC` Royal Blue):** No critical checkpoint breach, but triggers `IPK < 2.00`, D-grade share `> 20%`, planned KRS above IPS cap, or projected completion `> 8 semesters`.
   - **Tanpa Peringatan (`#EDF7FE` Light Ice):** Meets all normative academic criteria.
4. **Stage 04 · Multi-Tier Reporting & Anonymization:** Rolls up cohort metrics into interactive comparison bar charts for coordinators and faculty staff, and enforces full anonymization at the university level.

---

## 5-Tier Role Architecture & Privacy Boundaries

Role switching operates without login for fast demonstration, scoping visible menus, charts, and data privacy to each institutional level:

| Role | Scope & Dataset Scale | Key Views & Interactive Features | Advising Notes Access |
| :--- | :--- | :--- | :--- |
| **Dosen Wali** | 8 assigned advisees per lecturer (15 real S1 Information Systems lecturers, 120 students) | Interactive risk bar filter, advisee roster, KHS trend SVG, KRS checker, live advising notes & status updates (`Belum Konsultasi`, `Sudah Konsultasi`, `KRS Disetujui`), CSV export | **Full Read & Write** |
| **Koordinator Program Studi (KPS)** | All 15 permanent lecturers & 120 students in S1 Information Systems (KPS: *Dr. Eva Hariyanti, S.Si., M.T.*) | 15-advisor risk matrix, cross-period stacked trend (click semester to switch period), alert frequency chart, searchable follow-up table, drill-down to advising details | **Full Read & Write** |
| **Akademik Fakultas** | All 8 undergraduate programs in FST UNAIR (312 students, 36 advisors) | Interactive 8-program stacked comparison chart (Count / Percentage toggle + click filter), program summary table with priority ratios, objective Evaluation I-III verification list | **Hidden (Objective Rules Only)** |
| **Akademik Universitas** | All 14 undergraduate faculties & 40 undergraduate programs across Campus A, B, and C (4,902 students) | Campus A/B/C filter cards, 14-faculty interactive comparison chart, filterable 40-program table, multi-period university trend | **Hidden (100% Anonymized Aggregate)** |
| **Mahasiswa** | Individual student lookup by NIM + standalone KRS simulator | *Studi Saya* (KRS cap, status, KHS history chart, advising steps) + *Simulasi KRS* (what-if calculator with Priority, Attention, and Safe presets) | **Hidden (Privacy Preserved)** |

---

## REST API Overview

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/health` | Service health, dataset validation flag, record counts, and active `storage_mode` (`upstash-redis` or `local-json`) |
| `GET` | `/api/meta` | Global metadata, role definitions, 15 SI advisors, FST 8-program structure, UNAIR 14-faculty structure, and policy guide |
| `GET` | `/api/dosen-wali` | Advisor KPIs, advising progress counters, and filtered advisee roster (`period`, `advisor`, `status`, `q`) |
| `GET` | `/api/student/{nim}` | Detailed student advising profile, rule evaluation, KHS history, transcript entries, and note timeline |
| `POST` | `/api/student/{nim}/note` | Persists a new advising consultation note and updates advising status to Upstash Redis (or local JSON fallback) |
| `GET` | `/api/kps` | Cross-advisor matrix for 15 SI lecturers, multi-period trend, alert breakdown, and follow-up roster |
| `GET` | `/api/fakultas` | 8 FST undergraduate program metrics, multi-period trend, alert breakdown, and objective Evaluation I-III cases |
| `GET` | `/api/universitas` | Anonymized Campus A/B/C summaries, 14-faculty metrics, 40-program table, and university trend |
| `GET` | `/api/mahasiswa/{nim}` | Student self-service study summary, KHS trajectory, and live KRS capacity check |
| `POST` | `/api/cek-individu` | Stateless what-if KRS and graduation projection simulator |
| `GET` | `/api/export.csv` | UTF-8 BOM CSV export scoped to active role and filters (`dosen_wali`, `kps`, `fakultas`) |

---

## Project Structure

```text
Academic Advising Decision Support System (AADSS)/
├── api/
│   └── index.py                # Vercel Python serverless ASGI entrypoint
├── web/
│   ├── server.py               # FastAPI backend, rule integration & Upstash Redis store
│   └── static/
│       ├── index.html          # Dashboard shell & Opening Page container
│       ├── styles.css          # Linear-inspired Opening Page, animations & blue-white UI tokens
│       └── app.js              # SPA router, interactive charts, tooltips & scroll preservation
├── data/
│   ├── mahasiswa.csv           # 120 synthetic S1 Information Systems students (15 real lecturers)
│   ├── nilai.csv               # 4,107 course enrollment records (Semesters 1-4)
│   ├── ringkasan_semester.csv  # 480 semester summaries for S1 Information Systems
│   ├── mahasiswa_fst.csv       # 312 synthetic students across all 8 FST undergraduate programs
│   ├── ringkasan_fst.csv       # 1,248 semester summaries for FST
│   ├── struktur_fst.json       # FST faculty leadership, 4 departments & 8 undergraduate programs
│   ├── universitas_unair.csv   # 160 anonymized multi-period rows (14 faculties, 40 programs)
│   ├── struktur_unair.json     # Campus A, B, and C faculty & program taxonomy
│   ├── kurikulum_2021.csv      # 78 catalog courses with ECTS-to-SKS mappings
│   └── advising_notes.json     # Local offline persistence store for advising notes
├── docs/
│   ├── pedoman_fst_2024_2025.pdf
│   └── screenshots/            # Portfolio interface screenshots
├── tests/
│   ├── test_rules.py           # 19 academic rule & boundary unit tests
│   ├── test_web_api.py         # 6 FastAPI endpoint & note persistence integration tests
│   └── test_app.py             # 15 Streamlit prototype workflow tests
├── academic.py                 # Core academic calculus (KHS, transcript, credit caps)
├── risk.py                     # Deterministic risk classification engine
├── rules.json                  # Academic thresholds, rule weights & handbook citations
├── generate_dummy.py           # Deterministic synthetic dataset generator (Seed 2024)
├── validate_data.py            # Multi-tier dataset reconciliation & audit script
├── app.py                      # Legacy Streamlit prototype
├── vercel.json                 # Vercel Python function packaging configuration
├── requirements.txt            # Production web & Vercel dependencies (FastAPI, Pandas, Pydantic)
├── requirements-streamlit.txt  # Optional dependencies for running the legacy Streamlit app
├── run_web.sh                  # Local FastAPI launcher (http://127.0.0.1:8000)
└── README.md                   # Project documentation
```

---

## Running Locally

### Prerequisites
- Python **3.12** or higher

### Quick Start (FastAPI Web App)
1. **Clone the repository and navigate into the project directory:**
   ```bash
   git clone https://github.com/mnaufalzaki/CS-Fundamentals-UNAIR.git
   cd "CS-Fundamentals-UNAIR/Academic Advising Decision Support System (AADSS)"
   ```
2. **Create and activate a virtual environment:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```
3. **Install production web dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
4. **Launch the local server:**
   ```bash
   ./run_web.sh
   # or: uvicorn web.server:app --host 127.0.0.1 --port 8000
   ```
   Open `http://127.0.0.1:8000` in your browser.

*(Optional: to run the legacy Streamlit version, install `pip install -r requirements-streamlit.txt` and run `streamlit run app.py`.)*

---

## Testing & Data Verification

1. **Dataset Integrity Audit:**
   ```bash
   python3 validate_data.py
   ```
   Recomputes all semester summaries from raw enrollment records across S1 Information Systems and FST, verifying zero discrepancies (`status: "LULUS"`).

2. **Automated Test Suite:**
   ```bash
   python3 -m unittest discover -s tests -v
   ```
   Executes all unit and integration tests covering IPS/KRS boundaries, 20% D-grade cutoffs, Evaluation I/II/III triggers, projection math, FastAPI endpoints, advising note persistence, and CSV exports.

3. **Deterministic Data Regeneration (Optional):**
   ```bash
   python3 generate_dummy.py
   ```

---

## Data Privacy & Academic Ethics

- **Synthetic Student Records:** All student names, student IDs (*NIM*), academic trajectories, and consultation notes are synthetically generated for academic demonstration. Lecturer names for S1 Information Systems and organizational structures reflect public university directory data.
- **Role-Based Privacy Scoping:** Personal consultation notes are restricted strictly to *Dosen Wali* and *Koordinator Program Studi* views; faculty verification tables display objective rule criteria only, and university-level dashboards are 100% anonymized aggregates.
- **Decision Support Role:** AADSS assists academic advising discussions and early risk screening; final academic determinations remain under official Universitas Airlangga governance.

---

## Author & Course Context

Built by **Muhammad Naufal Zaki** ([naufalzaki.tech](https://naufalzaki.tech) · [LinkedIn](https://linkedin.com/in/naufalz) · [GitHub](https://github.com/mnaufalzaki)) as a project for the **Inovasi Sistem Informasi dan Teknologi (ISIT)** course, Program Studi S1 Sistem Informasi, Fakultas Sains dan Teknologi, Universitas Airlangga.

Licensed under the [MIT License](LICENSE).
