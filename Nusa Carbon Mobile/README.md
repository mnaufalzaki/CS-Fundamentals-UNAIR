<div align="center">

# NusaCarbon Mobile

**Flutter mobile client and Spring Boot API backend for NusaCarbon: Indonesia's tokenized carbon credit marketplace with dMRV workflows.**

*Transparent. Verified. Tokenized Carbon Credits.*

![Flutter](https://img.shields.io/badge/Flutter-3.x-02569B?logo=flutter&logoColor=white)
![Dart](https://img.shields.io/badge/Dart-Client-0175C2?logo=dart&logoColor=white)
![Spring Boot](https://img.shields.io/badge/Spring%20Boot-Backend%20API-6DB33F?logo=springboot&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)
![Android APK](https://img.shields.io/badge/Android-Release%20APK-3DDC84?logo=android&logoColor=white)

**[Download Prebuilt Android APK](NusaCarbon-APP.apk)** · [Brand Guidelines](nusacarbon_app/Nusacarbon%20brand%20guidelines.md) · [System Instructions](nusacarbon_app/Nusacarbon%20system%20instructions.md)

</div>

---

## Overview

NusaCarbon Mobile is the mobile client and REST API backend of the **NusaCarbon** ecosystem (paired with the PHP/MySQL web portal in [`../NusaCarbonWEB`](../NusaCarbonWEB/)). It gives environmental project owners and carbon credit buyers a mobile interface to track carbon portfolios, upload digital Monitoring, Reporting & Verification (dMRV) documentation, and simulate tokenized carbon credit issuance and retirement.

## System Architecture

```mermaid
flowchart LR
    subgraph Mobile["Flutter Mobile App (nusacarbon_app/nusacarbon)"]
        UI[Emerald UI & Dashboards]
        DMRV[dMRV Upload Forms]
        WALLET[Token Wallet & Retirement]
        LOCAL[(SQLite / SharedPreferences)]
    end

    subgraph Backend["Spring Boot API (NusaCarbon 2/)"]
        API[REST Controllers]
        LEDGER[Mock Blockchain Ledger Service]
        SEED[Data Seeder]
    end

    UI & DMRV & WALLET --> LOCAL
    UI & DMRV & WALLET -->|HTTP / JSON| API
    API --> LEDGER
```

## Key Features

- **Portfolio & Impact Dashboard:** Tracks active carbon credit holdings (`tCO2e`), token distribution, and historical transaction activity using the NusaCarbon emerald-to-teal design system.
- **dMRV Project Submissions:** Mobile upload workflow for environmental verification documents and project metadata.
- **Token Wallet & Ledger Simulation:** Buy, trade, and permanently retire carbon credit tokens with simulated transaction hashes and confirmation states.
- **Dockerized Spring Boot Backend:** Companion Java Spring Boot service (`NusaCarbon 2/`) ready to run locally with Maven Wrapper or Docker Compose.
- **Ready-to-Install Android APK:** Includes a compiled release build (`NusaCarbon-APP.apk`) for quick testing on Android devices.

## Tech Stack

| Layer | Technology |
|---|---|
| **Mobile Client** | Flutter 3.x (Dart), Provider / BLoC state management, HTTP client |
| **Local Persistence** | SQLite, `shared_preferences` |
| **Backend Service** | Java Spring Boot (Maven), Docker Compose |
| **Design System** | Custom NusaCarbon Emerald Brand Guidelines |

## Getting Started

### Prerequisites

- [Flutter SDK](https://docs.flutter.dev/get-started/install) (3.x recommended)
- Android Studio / VS Code with Flutter & Dart extensions (plus Android Emulator or physical device)
- Java JDK 17+ and Docker (optional, for running the local Spring Boot backend)

### 1. Run the Flutter Mobile App

```bash
cd "Nusa Carbon Mobile/nusacarbon_app/nusacarbon"
flutter pub get
flutter run
```

### 2. Run the Spring Boot Backend (Optional)

```bash
cd "Nusa Carbon Mobile/NusaCarbon 2"
docker compose up -d
# or with Maven Wrapper:
./mvnw spring-boot:run
```

## Directory Structure

```text
Nusa Carbon Mobile/
├── NusaCarbon-APP.apk                        # Prebuilt Android release APK
├── README.md                                 # Project documentation
├── nusacarbon_app/
│   ├── Nusacarbon brand guidelines.md        # UI & emerald color palette specs
│   ├── Nusacarbon system instructions.md     # Architecture & setup notes
│   └── nusacarbon/                           # Flutter application root
│       ├── lib/                              # Dart source code
│       ├── android/                          # Android build config
│       ├── ios/                              # iOS build config
│       └── web/                              # Web build target
└── NusaCarbon 2/                             # Companion Spring Boot API backend
    ├── src/                                  # Java source code
    ├── pom.xml                               # Maven dependencies
    ├── docker-compose.yml                    # Container orchestration
    └── update_seeder.py                      # Seeder helper script
```
