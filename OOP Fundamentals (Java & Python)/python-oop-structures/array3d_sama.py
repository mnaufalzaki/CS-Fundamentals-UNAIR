from __future__ import annotations
from typing import List
import copy

class Array3DimSama:
    def __init__(self, dimX: int = 0, dimY: int = 0, dimZ: int = 0, fill: int = 0) -> None:
        for d in (dimX, dimY, dimZ):
            if d < 0:
                raise ValueError("dimensi tidak boleh negatif")
        self._dimX, self._dimY, self._dimZ = dimX, dimY, dimZ
        self._a: List[List[List[int]]] = [[[fill for _ in range(dimZ)] for _ in range(dimY)] for _ in range(dimX)]
        self._check_invariant()

    # ---- Alternative constructors ----
    @classmethod
    def from_n(cls, n: int) -> "Array3DimSama":
        return cls(n, n, n)

    @classmethod
    def from_n_fill(cls, n: int, fill: int) -> "Array3DimSama":
        return cls(n, n, n, fill)

    @classmethod
    def from_dims(cls, dimX: int, dimY: int, dimZ: int) -> "Array3DimSama":
        return cls(dimX, dimY, dimZ)

    @classmethod
    def from_array(cls, a1: List[List[List[int]]]) -> "Array3DimSama":
        if a1 is None:
            raise ValueError("array tidak boleh None")
        dimX = len(a1)
        if dimX == 0:
            return cls(0, 0, 0)
        dimY = len(a1[0])
        if dimY == 0:
            raise ValueError("dimY tidak boleh 0 bila dimX>0")
        dimZ = len(a1[0][0]) if dimY > 0 else 0
        # validasi uniform
        for x in range(dimX):
            if len(a1[x]) != dimY:
                raise ValueError("setiap slice X harus punya dimY yang sama")
            for y in range(dimY):
                if len(a1[x][y]) != dimZ:
                    raise ValueError("setiap baris di (x,y) harus punya dimZ yang sama")
        obj = cls(dimX, dimY, dimZ)
        obj._a = copy.deepcopy(a1)
        obj._check_invariant()
        return obj

    @classmethod
    def copy_of(cls, other: "Array3DimSama") -> "Array3DimSama":
        return cls.from_array(other.getA())

    # ---- Getter ----
    def getDimX(self) -> int: return self._dimX
    def getDimY(self) -> int: return self._dimY
    def getDimZ(self) -> int: return self._dimZ

    def getA(self) -> List[List[List[int]]]:
        return copy.deepcopy(self._a)

    def getElement(self, x: int, y: int, z: int) -> int:
        self._check_index(x, y, z)
        return self._a[x][y][z]

    # ---- Setter / Mutator ----
    def setA(self, a1: List[List[List[int]]]) -> None:
        obj = Array3DimSama.from_array(a1)
        self._dimX, self._dimY, self._dimZ = obj._dimX, obj._dimY, obj._dimZ
        self._a = obj._a
        self._check_invariant()

    def setElement(self, x: int, y: int, z: int, val: int) -> None:
        self._check_index(x, y, z)
        self._a[x][y][z] = val
        self._check_invariant()

    def setDimensi(self, dimX: int, dimY: int, dimZ: int, keepData: bool = False, fill: int = 0) -> None:
        for d in (dimX, dimY, dimZ):
            if d < 0:
                raise ValueError("dimensi tidak boleh negatif")
        if not keepData:
            self._dimX, self._dimY, self._dimZ = dimX, dimY, dimZ
            self._a = [[[fill for _ in range(dimZ)] for _ in range(dimY)] for _ in range(dimX)]
        else:
            new_a = [[[fill for _ in range(dimZ)] for _ in range(dimY)] for _ in range(dimX)]
            minX = min(self._dimX, dimX)
            minY = min(self._dimY, dimY)
            minZ = min(self._dimZ, dimZ)
            for x in range(minX):
                for y in range(minY):
                    for z in range(minZ):
                        new_a[x][y][z] = self._a[x][y][z]
            self._dimX, self._dimY, self._dimZ = dimX, dimY, dimZ
            self._a = new_a
        self._check_invariant()

    # ---- Operasi ----
    def _ensure_same_dims(self, other: "Array3DimSama") -> None:
        if (self._dimX, self._dimY, self._dimZ) != (other._dimX, other._dimY, other._dimZ):
            raise ValueError("dimensi (X, Y, Z) harus identik untuk operasi")

    def tambah(self, other: "Array3DimSama") -> "Array3DimSama":
        self._ensure_same_dims(other)
        out = Array3DimSama(self._dimX, self._dimY, self._dimZ)
        for x in range(self._dimX):
            for y in range(self._dimY):
                for z in range(self._dimZ):
                    out._a[x][y][z] = self._a[x][y][z] + other._a[x][y][z]
        return out

    def kurang(self, other: "Array3DimSama") -> "Array3DimSama":
        self._ensure_same_dims(other)
        out = Array3DimSama(self._dimX, self._dimY, self._dimZ)
        for x in range(self._dimX):
            for y in range(self._dimY):
                for z in range(self._dimZ):
                    out._a[x][y][z] = self._a[x][y][z] - other._a[x][y][z]
        return out

    def tampilArray(self) -> None:
        print(self.__str__())

    # ---- Helper ----
    def _check_index(self, x: int, y: int, z: int) -> None:
        if not (0 <= x < self._dimX and 0 <= y < self._dimY and 0 <= z < self._dimZ):
            raise IndexError("index (x,y,z) di luar batas")

    def _check_invariant(self) -> None:
        if len(self._a) != self._dimX:
            raise AssertionError("Invariant gagal: len(a) == dimX")
        for x in range(self._dimX):
            if len(self._a[x]) != self._dimY:
                raise AssertionError("Invariant gagal: len(a[x]) == dimY")
            for y in range(self._dimY):
                if len(self._a[x][y]) != self._dimZ:
                    raise AssertionError("Invariant gagal: len(a[x][y]) == dimZ")

    def __str__(self) -> str:
        if self._dimX == 0 or self._dimY == 0 or self._dimZ == 0:
            return f"Array3DimSama({self._dimX}x{self._dimY}x{self._dimZ}): []"
        lines = [f"Array3DimSama({self._dimX}x{self._dimY}x{self._dimZ}):"]
        for x in range(self._dimX):
            lines.append(f"  Slice X={x}:")
            for y in range(self._dimY):
                lines.append(f"    {self._a[x][y]}")
        return "\n".join(lines)
