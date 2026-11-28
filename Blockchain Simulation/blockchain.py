"""
=============================================================
  SIMPLE BLOCKCHAIN WITH SMART CONTRACT - Python
  Dibuat sederhana agar mudah dipahami dan dijalankan lokal
=============================================================
"""

import hashlib
import json
import time
from datetime import datetime


# ─────────────────────────────────────────────
#  BLOCK - Satu blok dalam rantai
# ─────────────────────────────────────────────
class Block:
    def __init__(self, index, transactions, previous_hash, nonce=0):
        self.index = index
        self.timestamp = datetime.now().isoformat()
        self.transactions = transactions
        self.previous_hash = previous_hash
        self.nonce = nonce
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        """Hitung hash SHA-256 dari isi blok."""
        block_data = json.dumps({
            "index": self.index,
            "timestamp": self.timestamp,
            "transactions": self.transactions,
            "previous_hash": self.previous_hash,
            "nonce": self.nonce
        }, sort_keys=True)
        return hashlib.sha256(block_data.encode()).hexdigest()

    def mine_block(self, difficulty):
        """Proof-of-Work: cari hash yang dimulai dengan '0' * difficulty."""
        target = "0" * difficulty
        while not self.hash.startswith(target):
            self.nonce += 1
            self.hash = self.calculate_hash()

    def __repr__(self):
        return (
            f"Block #{self.index}\n"
            f"  Waktu     : {self.timestamp}\n"
            f"  Transaksi : {json.dumps(self.transactions, indent=2)}\n"
            f"  Prev Hash : {self.previous_hash[:16]}...\n"
            f"  Hash      : {self.hash[:16]}...\n"
            f"  Nonce     : {self.nonce}\n"
        )


# ─────────────────────────────────────────────
#  SMART CONTRACT - Logika Transfer Sederhana
# ─────────────────────────────────────────────
class SmartContract:
    """
    Smart contract sederhana untuk mengelola saldo akun
    dan memproses transfer antar akun.
    """

    def __init__(self):
        self.accounts = {}  # {nama: saldo}
        self.logs = []

    def create_account(self, name, initial_balance=0):
        """Buat akun baru dengan saldo awal."""
        if name in self.accounts:
            return {"status": "GAGAL", "pesan": f"Akun '{name}' sudah ada"}

        self.accounts[name] = initial_balance
        log = {
            "aksi": "BUAT_AKUN",
            "akun": name,
            "saldo_awal": initial_balance,
            "status": "SUKSES"
        }
        self.logs.append(log)
        return log

    def transfer(self, sender, receiver, amount):
        """Transfer saldo dari sender ke receiver."""
        # Validasi
        if sender not in self.accounts:
            return {"status": "GAGAL", "pesan": f"Pengirim '{sender}' tidak ditemukan"}
        if receiver not in self.accounts:
            return {"status": "GAGAL", "pesan": f"Penerima '{receiver}' tidak ditemukan"}
        if amount <= 0:
            return {"status": "GAGAL", "pesan": "Jumlah harus lebih dari 0"}
        if self.accounts[sender] < amount:
            return {"status": "GAGAL", "pesan": f"Saldo '{sender}' tidak cukup ({self.accounts[sender]} < {amount})"}

        # Eksekusi transfer
        self.accounts[sender] -= amount
        self.accounts[receiver] += amount

        log = {
            "aksi": "TRANSFER",
            "dari": sender,
            "ke": receiver,
            "jumlah": amount,
            "saldo_pengirim": self.accounts[sender],
            "saldo_penerima": self.accounts[receiver],
            "status": "SUKSES"
        }
        self.logs.append(log)
        return log

    def get_balance(self, name):
        """Cek saldo akun."""
        if name not in self.accounts:
            return {"status": "GAGAL", "pesan": f"Akun '{name}' tidak ditemukan"}
        return {"akun": name, "saldo": self.accounts[name], "status": "SUKSES"}

    def get_all_balances(self):
        """Lihat semua saldo."""
        return dict(self.accounts)


# ─────────────────────────────────────────────
#  BLOCKCHAIN - Rantai blok utama
# ─────────────────────────────────────────────
class Blockchain:
    def __init__(self, difficulty=2):
        self.chain = []
        self.pending_transactions = []
        self.difficulty = difficulty
        self.smart_contract = SmartContract()
        self._create_genesis_block()

    def _create_genesis_block(self):
        """Buat blok pertama (genesis block)."""
        genesis = Block(0, [{"info": "Genesis Block - Blok Pertama"}], "0" * 64)
        genesis.mine_block(self.difficulty)
        self.chain.append(genesis)

    def get_latest_block(self):
        """Ambil blok terakhir."""
        return self.chain[-1]

    def add_transaction(self, transaction):
        """Tambah transaksi ke pending list."""
        self.pending_transactions.append(transaction)

    def mine_pending_transactions(self):
        """Mining: masukkan semua transaksi pending ke blok baru."""
        if not self.pending_transactions:
            print("  ⚠️  Tidak ada transaksi untuk di-mining.")
            return None

        new_block = Block(
            index=len(self.chain),
            transactions=self.pending_transactions,
            previous_hash=self.get_latest_block().hash
        )

        print(f"  ⛏️  Mining blok #{new_block.index}...", end=" ")
        start = time.time()
        new_block.mine_block(self.difficulty)
        elapsed = time.time() - start
        print(f"selesai! ({elapsed:.3f} detik)")

        self.chain.append(new_block)
        self.pending_transactions = []
        return new_block

    def is_chain_valid(self):
        """Validasi integritas seluruh rantai blok."""
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            previous = self.chain[i - 1]

            # Cek hash blok ini masih benar
            if current.hash != current.calculate_hash():
                return False, f"Hash blok #{current.index} tidak valid"

            # Cek link ke blok sebelumnya
            if current.previous_hash != previous.hash:
                return False, f"Link blok #{current.index} ke #{previous.index} rusak"

        return True, "Rantai blok valid ✅"

    def print_chain(self):
        """Tampilkan seluruh rantai blok."""
        for block in self.chain:
            print(block)


# ─────────────────────────────────────────────
#  MAIN - Demo & Testing
# ─────────────────────────────────────────────
def print_header(text):
    width = 55
    print("\n" + "═" * width)
    print(f"  {text}")
    print("═" * width)


def print_section(text):
    print(f"\n  ── {text} ──")


def main():
    print_header("🔗 SIMPLE BLOCKCHAIN - Python")
    print("  Blockchain sederhana dengan Smart Contract")
    print("  Difficulty: 2 (hash dimulai dengan '00')")

    # 1. Inisialisasi blockchain
    print_section("1. Membuat Blockchain")
    bc = Blockchain(difficulty=2)
    print("  ✅ Blockchain berhasil dibuat!")
    print(f"  ✅ Genesis block sudah di-mining")

    # 2. Smart Contract: Buat akun
    print_section("2. Smart Contract - Buat Akun")
    sc = bc.smart_contract

    result1 = sc.create_account("Alice", 1000)
    print(f"  → Buat akun Alice (saldo: 1000) : {result1['status']}")

    result2 = sc.create_account("Bob", 500)
    print(f"  → Buat akun Bob   (saldo: 500)  : {result2['status']}")

    result3 = sc.create_account("Charlie", 250)
    print(f"  → Buat akun Charlie (saldo: 250) : {result3['status']}")

    # Catat ke transaksi blockchain
    bc.add_transaction(result1)
    bc.add_transaction(result2)
    bc.add_transaction(result3)

    # 3. Mining blok pertama (pembuatan akun)
    print_section("3. Mining Blok #1 (Pembuatan Akun)")
    bc.mine_pending_transactions()

    # 4. Smart Contract: Transfer
    print_section("4. Smart Contract - Transfer")

    tx1 = sc.transfer("Alice", "Bob", 200)
    print(f"  → Alice → Bob (200)    : {tx1['status']}")

    tx2 = sc.transfer("Bob", "Charlie", 100)
    print(f"  → Bob → Charlie (100)  : {tx2['status']}")

    tx3 = sc.transfer("Charlie", "Alice", 50)
    print(f"  → Charlie → Alice (50) : {tx3['status']}")

    bc.add_transaction(tx1)
    bc.add_transaction(tx2)
    bc.add_transaction(tx3)

    # 5. Mining blok kedua (transfer)
    print_section("5. Mining Blok #2 (Transfer)")
    bc.mine_pending_transactions()

    # 6. Smart Contract: Transfer gagal (saldo tidak cukup)
    print_section("6. Test Transfer Gagal")
    tx_fail = sc.transfer("Charlie", "Alice", 99999)
    print(f"  → Charlie → Alice (99999) : {tx_fail['status']}")
    print(f"     Pesan: {tx_fail['pesan']}")

    # 7. Cek saldo semua akun
    print_section("7. Saldo Akhir Semua Akun")
    balances = sc.get_all_balances()
    for name, balance in balances.items():
        print(f"  💰 {name:10s} : {balance}")

    # 8. Tampilkan seluruh rantai blok
    print_section("8. Seluruh Rantai Blok")
    bc.print_chain()

    # 9. Validasi rantai
    print_section("9. Validasi Blockchain")
    is_valid, message = bc.is_chain_valid()
    print(f"  {message}")

    # 10. Rangkuman
    print_header("📊 RANGKUMAN")
    print(f"  Total blok       : {len(bc.chain)}")
    print(f"  Total akun       : {len(sc.accounts)}")
    print(f"  Total log SC     : {len(sc.logs)}")
    print(f"  Chain valid      : {'Ya ✅' if is_valid else 'Tidak ❌'}")

    print_header("🎉 SUKSES! Blockchain berjalan dengan baik!")
    print("  Semua fitur berfungsi:")
    print("  ✅ Pembuatan blok (mining + proof-of-work)")
    print("  ✅ Smart contract (buat akun & transfer)")
    print("  ✅ Validasi integritas blockchain")
    print("  ✅ Penanganan error (saldo tidak cukup)")
    print()


if __name__ == "__main__":
    main()
