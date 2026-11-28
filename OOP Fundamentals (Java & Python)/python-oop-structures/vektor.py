from __future__ import annotations
from typing import List

class Vektor:
    def __init__(self, size: int = 0) -> None:
        if size < 0:
            raise ValueError("size tidak boleh negatif")
        self._size: int = size
        self._v: List[int] = [0] * size
        self._check_invariant()

    # ---- Alternative constructors ----
    @classmethod
    def from_size(cls, size: int) -> "Vektor":
        return cls(size)

    @classmethod
    def from_array(cls, v1: List[int]) -> "Vektor":
        if v1 is None:
            raise ValueError("array tidak boleh None")
        obj = cls(len(v1))
        obj._v = list(v1)
        obj._check_invariant()
        return obj

    @classmethod
    def copy_of(cls, other: "Vektor") -> "Vektor":
        return cls.from_array(other.getV())

    @classmethod
    def from_size_and_array(cls, size: int, v1: List[int]) -> "Vektor":
        if size != len(v1):
            raise ValueError("size harus sama dengan panjang array")
        return cls.from_array(v1)

    # ---- Getter ----
    def getSize(self) -> int:
        return self._size

    def getV(self) -> List[int]:
        return list(self._v)

    def getElement(self, i: int) -> int:
        self._check_index(i)
        return self._v[i]

    # ---- Setter ----
    def setV(self, v1: List[int]) -> None:
        if v1 is None:
            raise ValueError("v1 tidak boleh None")
        self._v = list(v1)
        self._size = len(self._v)
        self._check_invariant()

    def setElement(self, i: int, val: int) -> None:
        self._check_index(i)
        self._v[i] = val
        self._check_invariant()

    def setSize(self, size: int, keepData: bool = False, fill: int = 0) -> None:
        if size < 0:
            raise ValueError("size tidak boleh negatif")
        if keepData:
            new_v = [fill] * size
            for idx in range(min(self._size, size)):
                new_v[idx] = self._v[idx]
            self._v = new_v
            self._size = size
        else:
            self._size = size
            self._v = [fill] * size
        self._check_invariant()

    # ---- Operasi ----
    def tambah(self, other: "Vektor") -> "Vektor":
        self._ensure_same_size(other)
        return Vektor.from_array([a + b for a, b in zip(self._v, other._v)])

    def kurang(self, other: "Vektor") -> "Vektor":
        self._ensure_same_size(other)
        return Vektor.from_array([a - b for a, b in zip(self._v, other._v)])

    def tampilArray(self) -> None:
        print(self.__str__())

    # ---- Helper ----
    def _check_index(self, i: int) -> None:
        if not (0 <= i < self._size):
            raise IndexError("index di luar batas")

    def _ensure_same_size(self, other: "Vektor") -> None:
        if self._size != other._size:
            raise ValueError("ukuran vektor harus sama untuk operasi")

    def _check_invariant(self) -> None:
        if self._size != len(self._v):
            raise AssertionError("Invariant gagal: size == len(v)")

    def __str__(self) -> str:
        return f"Vektor(size={self._size}): {self._v}"
