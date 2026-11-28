from __future__ import annotations
from typing import List

class Matriks:
    def __init__(self, rows: int = 0, cols: int = 0, fill: int = 0) -> None:
        if rows < 0 or cols < 0:
            raise ValueError("rows/cols tidak boleh negatif")
        self._rows: int = rows
        self._cols: int = cols
        self._m: List[List[int]] = [[fill for _ in range(cols)] for _ in range(rows)]
        self._check_invariant()

    # ---- Alternative constructors ----
    @classmethod
    def from_dims(cls, rows: int, cols: int) -> "Matriks":
        return cls(rows, cols)

    @classmethod
    def from_array(cls, m1: List[List[int]]) -> "Matriks":
        if m1 is None:
            raise ValueError("m1 tidak boleh None")
        if len(m1) == 0:
            return cls(0, 0)
        cols = len(m1[0])
        for r in m1:
            if len(r) != cols:
                raise ValueError("Matriks harus persegi panjang (setiap baris punya cols yang sama)")
        rows = len(m1)
        obj = cls(rows, cols)
        obj._m = [list(row) for row in m1]
        obj._check_invariant()
        return obj

    @classmethod
    def copy_of(cls, other: "Matriks") -> "Matriks":
        return cls.from_array(other.getM())

    @classmethod
    def from_dims_fill(cls, rows: int, cols: int, fill: int) -> "Matriks":
        return cls(rows, cols, fill)

    # ---- Getter ----
    def getRows(self) -> int: return self._rows
    def getCols(self) -> int: return self._cols

    def getM(self) -> List[List[int]]:
        return [list(row) for row in self._m]

    def getElement(self, i: int, j: int) -> int:
        self._check_index(i, j)
        return self._m[i][j]

    def getRow(self, i: int) -> List[int]:
        self._check_row(i)
        return list(self._m[i])

    def getCol(self, j: int) -> List[int]:
        self._check_col(j)
        return [self._m[i][j] for i in range(self._rows)]

    # ---- Setter / Mutator ----
    def setM(self, m1: List[List[int]]) -> None:
        obj = Matriks.from_array(m1)
        self._rows, self._cols, self._m = obj._rows, obj._cols, obj._m
        self._check_invariant()

    def setElement(self, i: int, j: int, val: int) -> None:
        self._check_index(i, j)
        self._m[i][j] = val
        self._check_invariant()

    def setRow(self, i: int, row: List[int]) -> None:
        self._check_row(i)
        if len(row) != self._cols:
            raise ValueError("panjang row harus sama dengan cols")
        self._m[i] = list(row)
        self._check_invariant()

    def setCol(self, j: int, col: List[int]) -> None:
        self._check_col(j)
        if len(col) != self._rows:
            raise ValueError("panjang col harus sama dengan rows")
        for i in range(self._rows):
            self._m[i][j] = col[i]
        self._check_invariant()

    def setUkuran(self, rows: int, cols: int, keepData: bool = False, fill: int = 0) -> None:
        if rows < 0 or cols < 0:
            raise ValueError("rows/cols tidak boleh negatif")
        if not keepData:
            self._rows, self._cols = rows, cols
            self._m = [[fill for _ in range(cols)] for _ in range(rows)]
        else:
            new_m = [[fill for _ in range(cols)] for _ in range(rows)]
            min_r = min(self._rows, rows)
            min_c = min(self._cols, cols)
            for i in range(min_r):
                for j in range(min_c):
                    new_m[i][j] = self._m[i][j]
            self._rows, self._cols, self._m = rows, cols, new_m
        self._check_invariant()

    # ---- Operasi ----
    def tambah(self, other: "Matriks") -> "Matriks":
        self._ensure_same_dims(other)
        out = Matriks(self._rows, self._cols)
        for i in range(self._rows):
            for j in range(self._cols):
                out._m[i][j] = self._m[i][j] + other._m[i][j]
        return out

    def kurang(self, other: "Matriks") -> "Matriks":
        self._ensure_same_dims(other)
        out = Matriks(self._rows, self._cols)
        for i in range(self._rows):
            for j in range(self._cols):
                out._m[i][j] = self._m[i][j] - other._m[i][j]
        return out

    def tampilArray(self) -> None:
        print(self.__str__())

    # ---- Helper ----
    def _check_row(self, i: int) -> None:
        if not (0 <= i < self._rows):
            raise IndexError("row index di luar batas")

    def _check_col(self, j: int) -> None:
        if not (0 <= j < self._cols):
            raise IndexError("col index di luar batas")

    def _check_index(self, i: int, j: int) -> None:
        self._check_row(i)
        self._check_col(j)

    def _ensure_same_dims(self, other: "Matriks") -> None:
        if self._rows != other._rows or self._cols != other._cols:
            raise ValueError("ordo matriks harus sama untuk operasi")

    def _check_invariant(self) -> None:
        if self._rows == 0 and self._cols == 0:
            if len(self._m) != 0:
                raise AssertionError("Invariant gagal pada matriks kosong")
            return
        if len(self._m) != self._rows:
            raise AssertionError("Invariant gagal: jumlah baris != rows")
        for r in self._m:
            if len(r) != self._cols:
                raise AssertionError("Invariant gagal: semua baris harus punya cols yang sama")

    def __str__(self) -> str:
        if self._rows == 0 and self._cols == 0:
            return "Matriks(0x0): []"
        body = "\n".join(str(row) for row in self._m)
        return f"Matriks({self._rows}x{self._cols}):\n{body}"
