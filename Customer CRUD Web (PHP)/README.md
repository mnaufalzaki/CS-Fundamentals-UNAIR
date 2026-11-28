<div align="center">

# Customer CRUD Web App (PHP + MySQL)

**Relational customer directory web application built with vanilla PHP, MySQL foreign-key schema (`kota` and `pelanggan`), and lightweight JavaScript.**

![PHP](https://img.shields.io/badge/PHP-Native-777BB4?logo=php&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-Relational-4479A1?logo=mysql&logoColor=white)
![HTML/CSS/JS](https://img.shields.io/badge/Frontend-HTML%20%C2%B7%20CSS%20%C2%B7%20JS-F7DF1E)

</div>

---

## Overview

This coursework project implements full **Create, Read, Update, Delete (CRUD)** operations for managing customer records (`pelanggan`) linked to a master city reference table (`kota`) inside a MySQL `penjualan` database, without any backend framework abstraction.

## Database Schema (`database.sql`)

```mermaid
erDiagram
    KOTA ||--o{ PELANGGAN : "birth city (idkotalahir)"
    KOTA ||--o{ PELANGGAN : "address city (idkotaalamat)"
    KOTA {
        int idkota PK
        varchar namakota
    }
    PELANGGAN {
        int no_pel PK
        varchar nama
        char gender
        varchar alamat
        int idkotalahir FK
        date tanggal_lahir
        int idkotaalamat FK
    }
```

## Application Endpoints

| File | Responsibility |
|---|---|
| `koneksi.php` | MySQL connection configuration |
| `index.php` | Customer listing table with city joins and action buttons |
| `newpelanggan.php` | Form & handler to insert a new customer record |
| `updatepelanggan.php` | Form & handler to edit an existing customer record |
| `deletepelanggan.php` | Handler to delete a customer record by `no_pel` |
| `style.css` & `script.js` | Page layout styling and client-side confirmation/interactivity |

## Getting Started

1. Import `database.sql` into your local MySQL server (creates the `penjualan` database, `kota` and `pelanggan` tables, and sample seed rows).
2. Update database credentials in `koneksi.php` if needed.
3. Run PHP's built-in development server:

```bash
cd "Customer CRUD Web (PHP)"
php -S localhost:8080
```

Open `http://localhost:8080` in your browser.

## Directory Structure

```text
Customer CRUD Web (PHP)/
├── README.md            # Project overview & ER diagram
├── database.sql         # Schema & seed data for penjualan DB
├── koneksi.php          # MySQL connection helper
├── index.php            # Read / list customers
├── newpelanggan.php     # Create customer
├── updatepelanggan.php  # Update customer
├── deletepelanggan.php  # Delete customer
├── style.css            # Stylesheet
└── script.js            # Client-side interactivity
```
