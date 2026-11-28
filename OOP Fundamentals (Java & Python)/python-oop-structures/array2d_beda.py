from __future__ import annotations
from typing import List, Optional

class Array2DimBedaElemen:
    def __init__(self, rows: int = 0, panjangTiapBaris: Optional[List[int]] = None, fill: int = 0) -> None:
        if rows < 0:
            raise ValueError("rows tidak boleh negatif")
        if panjangTiapBaris is None:
            self._data: List[List[int]] = [[] for _ in range(rows)]
        else:
            if len(panjangTiapBaris) != rows:
                raise ValueError("len(panjangTiapBaris) harus == rows")
            self._data = [[fill for _ in range(panjang)] for panjang in panjangTiapBaris]
        self._rows: int = len(self._data)
        self._panjangBaris: List[int] = [len(r) for r in self._data]
        self._check_invariant()

    # ---- Alternative constructors ----
    @classmethod
    def from_rows(cls, rows: int) -> "Array2DimBedaElemen":
        return cls(rows)

    @classmethod
    def from_array(cls, data: List[List[int]]) -> "Array2DimBedaElemen":
        if data is None:
            raise ValueError("data tidak boleh None")
        obj = cls(0)
        obj._data = [list(row) for row in data]
        obj._rows = len(obj._data)
        obj._panjangBaris = [len(r) for r in obj._data]
        obj._check_invariant()
        return obj

    @classmethod
    def copy_of(cls, other: "Array2DimBedaElemen") -> "Array2DimBedaElemen":
        return cls.from_array(other.getData())

    @classmethod
    def from_rows_len(cls, rows: int, panjangTiapBaris: List[int], fill: int = 0) -> "Array2DimBedaElemen":
        return cls(rows, panjangTiapBaris, fill)

    # ---- Getter ----
    def getRows(self) -> int:
        return self._rows

    def getPanjangBaris(self, i: int) -> int:
        self._check_row(i)
        return self._panjangBaris[i]

    def getData(self) -> List[List[int]]:
        return [list(row) for row in self._data]

    def getRow(self, i: int) -> List[int]:
        self._check_row(i)
        return list(self._data[i])

    def getElement(self, i: int, j: int) -> int:
        self._check_index(i, j)
        return self._data[i][j]

    # ---- Setter / Mutator ----
    def setData(self, d: List[List[int]]) -> None:
        obj = Array2DimBedaElemen.from_array(d)
        self._data, self._rows, self._panjangBaris = obj._data, obj._rows, obj._panjangBaris
        self._check_invariant()

    def setRow(self, i: int, row: List[int]) -> None:
        self._check_row(i)
        self._data[i] = list(row)
        self._panjangBaris[i] = len(row)
        self._check_invariant()

    def setElement(self, i: int, j: int, val: int) -> None:
        self._check_index(i, j)
        self._data[i][j] = val
        self._check_invariant()

    def insertRow(self, index: int, row: List[int]) -> None:
        if not (0 <= index <= self._rows):
            raise IndexError("index penyisipan baris di luar batas")
        self._data.insert(index, list(row))
        self._rows += 1
        self._panjangBaris.insert(index, len(row))
        self._check_invariant()

    def removeRow(self, index: int) -> None:
        self._check_row(index)
        del self._data[index]
        del self._panjangBaris[index]
        self._rows -= 1
        self._check_invariant()

    def setRows(self, rows: int, defaultLen: int = 0, fill: int = 0) -> None:
        if rows < 0:
            raise ValueError("rows tidak boleh negatif")
        if rows > self._rows:
            for _ in range(rows - self._rows):
                self._data.append([fill] * defaultLen)
                self._panjangBaris.append(defaultLen)
        elif rows < self._rows:
            self._data = self._data[:rows]
            self._panjangBaris = self._panjangBaris[:rows]
        self._rows = rows
        self._check_invariant()

    # ---- Operasi (butuh bentuk jagged identik) ----
    def _ensure_same_jagged_shape(self, other: "Array2DimBedaElemen") -> None:
        if self._rows != other._rows:
            raise ValueError("jumlah baris harus sama")
        for i in range(self._rows):
            if self._panjangBaris[i] != other._panjangBaris[i]:
                raise ValueError("panjang setiap baris harus sama untuk operasi")

    def tambah(self, other: "Array2DimBedaElemen") -> "Array2DimBedaElemen":
        self._ensure_same_jagged_shape(other)
        out = [[self._data[i][j] + other._data[i][j] for j in range(self._panjangBaris[i])]
               for i in range(self._rows)]
        return Array2DimBedaElemen.from_array(out)

    def kurang(self, other: "Array2DimBedaElemen") -> "Array2DimBedaElemen":
        self._ensure_same_jagged_shape(other)
        out = [[self._data[i][j] - other._data[i][j] for j in range(self._panjangBaris[i])]
               for i in range(self._rows)]
        return Array2DimBedaElemen.from_array(out)

    def tampilArray(self) -> None:
        print(self.__str__())

    # ---- Helper ----
    def _check_row(self, i: int) -> None:
        if not (0 <= i < self._rows):
            raise IndexError("row index di luar batas")

    def _check_index(self, i: int, j: int) -> None:
        self._check_row(i)
        if not (0 <= j < self._panjangBaris[i]):
            raise IndexError("col index di luar batas")

    def _check_invariant(self) -> None:
        if self._rows != len(self._data):
            raise AssertionError("Invariant gagal: rows == len(data)")
        comp = [len(r) for r in self._data]
        if comp != self._panjangBaris:
            raise AssertionError("Invariant gagal: panjangBaris[i] == len(data[i])")

    def __str__(self) -> str:
        if self._rows == 0:
            return "Array2DimBedaElemen(0 baris): []"
        body = "\n".join(str(row) for row in self._data)
        return f"Array2DimBedaElemen(rows={self._rows}):\n{body}"
