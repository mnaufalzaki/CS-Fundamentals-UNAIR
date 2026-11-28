<div align="center">

# Student Information Portal (Portal Informasi Mahasiswa)

**Responsive single-page student information portal built with semantic HTML5, custom CSS3, and vanilla JavaScript form validation.**

![HTML5](https://img.shields.io/badge/HTML5-Semantic-E34F26?logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-Responsive-1572B6?logo=css3&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-Vanilla-F7DF1E?logo=javascript&logoColor=black)

**[Full Documentation (PDF)](Dokumentasi_Website_Portal_Mahasiswa.pdf)** · [Entry Page (`index.html`)](index.html)

</div>

---

## Overview

`Student Information Portal` (*Portal Informasi Mahasiswa*) is a lightweight frontend web project demonstrating semantic HTML structure, responsive CSS layout, hero banner styling, and client-side JavaScript form validation without external frameworks.

![Hero Background](hero-bg.png)

## Key Features

- **Navigation & Hero Section:** Sticky header navigation (`Beranda`, `Profil`, `Kontak`) paired with a full-width hero banner.
- **Interactive Contact Form (`script.js`):** Custom client-side validation (`novalidate` HTML form handled in JavaScript) with inline feedback and a dynamic submission success banner (`#success-banner`).
- **Complete Technical Report:** Includes [`Dokumentasi_Website_Portal_Mahasiswa.pdf`](Dokumentasi_Website_Portal_Mahasiswa.pdf) covering layout design, code explanation, and UI testing screenshots.

## Getting Started

No build step or package manager required. Open `index.html` directly in any browser, or serve locally:

```bash
cd "Student Information Portal"
python3 -m http.server 8080
```

Visit `http://localhost:8080`.

## Directory Structure

```text
Student Information Portal/
├── README.md                                  # Project overview
├── index.html                                 # Main portal markup
├── style.css                                  # Responsive layout & component styling
├── script.js                                  # Form validation & interactive feedback
├── hero-bg.png                                # Hero section banner asset
├── IMG_0271.png                               # Supporting visual asset
└── Dokumentasi_Website_Portal_Mahasiswa.pdf   # Full project documentation
```
