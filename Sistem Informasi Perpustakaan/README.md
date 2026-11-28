<div align="center">

# Sistem Informasi Perpustakaan (APSI)

**Web-based library management system built with Laravel 11 and MySQL to digitize book catalogs, member records, borrowing/return workflows, and automated late-fee calculation.**

![Laravel 11](https://img.shields.io/badge/Laravel-11-FF2D20?logo=laravel&logoColor=white)
![PHP 8.2+](https://img.shields.io/badge/PHP-8.2%2B-777BB4?logo=php&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-InnoDB-4479A1?logo=mysql&logoColor=white)
![Bootstrap 5](https://img.shields.io/badge/Bootstrap-5-7952B3?logo=bootstrap&logoColor=white)
![Railway](https://img.shields.io/badge/Deploy-Railway-0B0D0E?logo=railway&logoColor=white)

**[System Specification](System%20Instruction.md)**

</div>

---

## Overview

Built for the **Analisis dan Perancangan Sistem Informasi (APSI)** course at Universitas Airlangga, this Laravel 11 application digitizes end-to-end library operations: cataloging books and categories, managing member roles, recording multi-item book loans, processing returns, and automatically calculating overdue fines. It runs locally with MySQL and includes Nixpacks/Procfile configuration for one-click cloud deployment on Railway.

## System Architecture & Workflow

```mermaid
flowchart LR
    USER[Librarian / Member] --> BLADE[Blade + Bootstrap 5 UI]
    BLADE --> CTRL[Laravel 11 Controllers & Routes]
    CTRL --> AUTH[Role-Based Access Control]
    CTRL --> LOAN[Borrowing & Return Engine<br/>Automated Late-Fee Calculation]
    AUTH & LOAN --> DB[(MySQL InnoDB<br/>roles · users · categories · books<br/>borrowings · borrowing_details · returns)]
```

## Key Features

- **Catalog & Category Management:** Create, update, and search books with stock tracking and category relations.
- **Role & Member Management:** Relational role-based access (`roles` and `users` tables) separating staff and library members.
- **Borrowing & Return Transactions:** Multi-book loan recording (`borrowings` + `borrowing_details`) paired with return processing (`returns`) and automatic overdue fine calculation.
- **Cloud-Ready Deployment:** Preconfigured with `nixpacks.toml`, `Procfile`, and `.env.example` for Railway + MySQL deployment.

## Tech Stack

| Layer | Technology |
|---|---|
| **Backend** | Laravel 11 (PHP 8.2+) |
| **Frontend** | Blade Templates, Bootstrap 5, Custom CSS |
| **Database** | MySQL (InnoDB with foreign key constraints) |
| **Deployment** | Railway (Nixpacks + managed MySQL) |

## Getting Started (Local Development)

**Prerequisites:** PHP `8.2+`, Composer, and a running MySQL server.

```bash
cd "Sistem Informasi Perpustakaan"
composer install
cp .env.example .env
php artisan key:generate
```

Configure your MySQL credentials inside `.env`, then run migrations and start the development server:

```bash
php artisan migrate --seed
php artisan serve
```

Open `http://127.0.0.1:8000` in your browser.

## Directory Structure

```text
Sistem Informasi Perpustakaan/
├── app/                   # Models, HTTP Controllers, and middleware
├── bootstrap/             # Laravel application bootstrap
├── config/                # Framework configuration files
├── database/              # Migrations (roles, categories, books, borrowings, returns) & seeders
├── public/                # Public web entry point & static assets
├── resources/             # Blade views and frontend stylesheets
├── routes/                # Web & API route definitions
├── storage/               # Runtime logs and framework cache structure
├── System Instruction.md  # Detailed functional and architectural specification
├── composer.json          # PHP dependencies
├── nixpacks.toml          # Railway Nixpacks build configuration
├── Procfile               # Process definition for deployment
└── .env.example           # Environment template
```
