<div align="center">

# OOP Fundamentals (Java & Python)

**Curated Semester 2-3 Object-Oriented Programming practicum covering Java inheritance/abstraction, console mini-games (`TicTacToe` & `NimGame`), and Python OOP array/matrix structures.**

![Java](https://img.shields.io/badge/Java-OOP-ED8B00?logo=openjdk&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)

</div>

---

## Overview

This folder consolidates foundational Object-Oriented Programming coursework completed across Semesters 2 and 3 at Universitas Airlangga into three structured tracks:

1. **`java-oop-practicum/`:** 19 Java classes demonstrating core OOP design patterns: hierarchical inheritance (`elektronik_hierarchical`), multilevel inheritance (`multilevel`), abstract classes (`pakaian1_abstract`), interfaces (`pakaian2_interface`, `sepatu_interface`), and geometric polymorphism (`shapes`).
2. **`java-mini-games/`:** Interactive Java console games (`TicTacToe.java` + `TicTacToeApp.java`, and `NimGame.java`).
3. **`python-oop-structures/`:** Object-oriented Python implementations of mathematical and multi-dimensional structures (`vektor.py`, `matriks.py`, `array2d_beda.py`, `array3d_sama.py`, unified via `main.py`).

## Module Map

```mermaid
flowchart TD
    ROOT[OOP Fundamentals] --> J1[java-oop-practicum/<br/>Abstract · Interface · Hierarchical · Multilevel · Shapes]
    ROOT --> J2[java-mini-games/<br/>TicTacToe & NimGame]
    ROOT --> P1[python-oop-structures/<br/>Vektor · Matriks · 2D & 3D Arrays]
```

## Getting Started

### 1. Run Java OOP Practicum

```bash
cd "OOP Fundamentals (Java & Python)/java-oop-practicum"
javac Main.java */*.java
java Main
```

### 2. Run Java Mini-Games

```bash
cd "OOP Fundamentals (Java & Python)/java-mini-games"
javac NimGame.java && java NimGame
# or Tic-Tac-Toe:
javac TicTacToe.java TicTacToeApp.java && java App
```

### 3. Run Python OOP Array & Matrix Structures

```bash
cd "OOP Fundamentals (Java & Python)/python-oop-structures"
python3 main.py
```

## Directory Structure

```text
OOP Fundamentals (Java & Python)/
├── README.md
├── java-oop-practicum/
│   ├── Main.java
│   ├── elektronik_hierarchical/   # Hierarchical inheritance (Elektronik, Laptop, Smartphone)
│   ├── multilevel/                # Multilevel inheritance chain
│   ├── pakaian1_abstract/         # Abstract class polymorphism
│   ├── pakaian2_interface/        # Interface implementation
│   ├── sepatu_interface/          # Interface & transaction modeling
│   └── shapes/                    # Geometric shape classes
├── java-mini-games/
│   ├── NimGame.java               # Console Nim strategy game
│   ├── TicTacToe.java             # Tic-Tac-Toe board & rules
│   └── TicTacToeApp.java          # Tic-Tac-Toe entry point
└── python-oop-structures/
    ├── main.py                    # Interactive runner
    ├── vektor.py                  # Vector OOP operations
    ├── matriks.py                 # Matrix OOP operations
    ├── array2d_beda.py            # Jagged/heterogeneous 2D array structure
    └── array3d_sama.py            # Uniform 3D array structure
```
