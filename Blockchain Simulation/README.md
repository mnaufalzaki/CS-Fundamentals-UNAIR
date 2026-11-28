<div align="center">

# Blockchain Simulation with Smart Contract (Python)

**Educational blockchain implementation from scratch in pure Python featuring SHA-256 block chaining, Proof-of-Work mining, chain integrity verification, and smart contract execution.**

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![Dependencies: None](https://img.shields.io/badge/Dependencies-Standard%20Library%20Only-2E7D32)
![Crypto: SHA-256](https://img.shields.io/badge/Hashing-SHA--256-181717)

</div>

---

## Overview

`blockchain.py` is a self-contained Python implementation built to demystify how blockchains guarantee immutability and execute programmable rules locally without external libraries. Using only Python's standard library (`hashlib`, `json`, `time`, `datetime`), it models block creation, Proof-of-Work mining, cryptographic hash linking, tampering detection, and simple smart contract state transitions.

## Core Architecture

```mermaid
flowchart LR
    GEN[Genesis Block<br/>index = 0 · prev_hash = 0] --> B1[Block #1<br/>SHA-256 + Nonce Mining]
    B1 --> B2[Block #2<br/>Transactions & Smart Contract Events]
    B2 --> VAL[Chain Validator<br/>Recompute hashes & verify prev_hash links]
    TX[Pending Transactions /<br/>Smart Contract Rules] --> B1 & B2
```

## Key Mechanics Implemented

- **`Block` Class:** Stores `index`, `timestamp`, `transactions`, `previous_hash`, `nonce`, and deterministic SHA-256 `hash` computed over sorted JSON block data.
- **Proof-of-Work (`mine_block(difficulty)`):** Increments `nonce` until the resulting SHA-256 digest starts with `"0" * difficulty`.
- **Immutability & Verification:** Demonstrates how modifying any past transaction breaks downstream `previous_hash` links during chain validation.
- **Smart Contract Logic:** Encapsulates deterministic conditional rules executed directly on top of recorded transactions.

## Getting Started

No third-party packages required (uses Python standard library only):

```bash
cd "Blockchain Simulation"
python3 blockchain.py
```

## Directory Structure

```text
Blockchain Simulation/
├── README.md       # Project overview & architecture
└── blockchain.py   # Complete Blockchain, PoW, and Smart Contract simulation
```
