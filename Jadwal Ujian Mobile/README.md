<div align="center">

# Jadwal Ujian Mobile (Flutter)

**Cross-platform Flutter mobile application for browsing, filtering, bookmarking, and setting reminders for university exam schedules.**

![Flutter](https://img.shields.io/badge/Flutter-3.x-02569B?logo=flutter&logoColor=white)
![Dart](https://img.shields.io/badge/Dart-Mobile-0175C2?logo=dart&logoColor=white)
![Android & iOS](https://img.shields.io/badge/Platform-Android%20%26%20iOS-3DDC84?logo=android&logoColor=white)

</div>

---

## Overview

`Jadwal Ujian Mobile` (`jadwal_ujian`) is a Flutter mobile app designed to help university students manage exam schedules cleanly on Android and iOS. It organizes exam entries with filter chips and grouped headers, supports detailed schedule inspection, saves favorite exams locally, and provides a dedicated reminder view.

## App Architecture

```mermaid
flowchart TB
    MAIN[main.dart] --> HOME[HomeScreen]
    HOME --> LIST[JadwalListScreen<br/>FilterChipBar · GroupHeader · JadwalCard]
    HOME --> FAV[FavoritScreen<br/>Bookmarked exams]
    HOME --> REM[ReminderScreen<br/>Upcoming exam alerts]
    LIST & FAV --> DETAIL[JadwalDetailScreen<br/>Full exam details]
    LIST & DETAIL --> API[ApiService<br/>Remote schedule fetch]
    FAV & REM --> DB[DatabaseService<br/>Local persistence]
    API & DB --> MODEL[Jadwal Model<br/>models/jadwal.dart]
```

## Key Features

- **Grouped Exam Schedule (`JadwalListScreen`):** Displays exam cards grouped by header with interactive `FilterChipBar` filtering and `EmptyState` fallbacks.
- **Exam Detail View (`JadwalDetailScreen`):** Inspects full course, time, room, and metadata for each selected exam.
- **Favorites & Reminders (`FavoritScreen`, `ReminderScreen`):** Bookmark important exams and track upcoming reminders backed by `DatabaseService`.
- **Modular Flutter Architecture:** Clean separation across `models/`, `screens/`, `services/`, `utils/`, and reusable `widgets/`.

## Getting Started

**Prerequisites:** [Flutter SDK](https://docs.flutter.dev/get-started/install) (3.x), Android Studio or Xcode, and an emulator or physical device.

```bash
cd "Jadwal Ujian Mobile"
flutter pub get
flutter run
```

To run the included widget test:

```bash
flutter test
```

## Directory Structure

```text
Jadwal Ujian Mobile/
├── lib/
│   ├── main.dart                         # App entry point & routing
│   ├── models/
│   │   └── jadwal.dart                   # Exam schedule data model
│   ├── screens/
│   │   ├── home_screen.dart              # Main navigation shell
│   │   ├── jadwal_list_screen.dart       # Searchable & filterable schedule list
│   │   ├── jadwal_detail_screen.dart     # Single exam detail view
│   │   ├── favorit_screen.dart           # Saved favorite exams
│   │   └── reminder_screen.dart          # Exam reminder screen
│   ├── services/
│   │   ├── api_service.dart              # Remote data service
│   │   └── database_service.dart         # Local storage layer
│   ├── utils/
│   │   └── constants.dart                # Colors, styles, and app constants
│   └── widgets/
│       ├── empty_state.dart              # Empty view component
│       ├── filter_chip_bar.dart          # Category filter bar
│       ├── group_header.dart             # Date/group section header
│       └── jadwal_card.dart              # Reusable exam card UI
├── test/                                 # Flutter widget tests
├── android/ & ios/                       # Platform build configurations
└── pubspec.yaml                          # Dart/Flutter dependencies
```
