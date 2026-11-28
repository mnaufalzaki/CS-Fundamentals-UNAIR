from __future__ import annotations

from vektor import Vektor
from matriks import Matriks
from array2d_beda import Array2DimBedaElemen
from array3d_sama import Array3DimSama


def section(title: str) -> None:
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)

def subtitle(title: str) -> None:
    print("\n-- " + title)


def demo_vektor():
    section("DEMO VEKTOR")
    v1 = Vektor.from_array([1, 2, 3, 4])
    v2 = Vektor.from_array([10, 20, 30, 40])
    subtitle("v1")
    v1.tampilArray()
    subtitle("v2")
    v2.tampilArray()

    subtitle("v1 + v2")
    v_sum = v1.tambah(v2)
    v_sum.tampilArray()

    subtitle("v2 - v1")
    v_diff = v2.kurang(v1)
    v_diff.tampilArray()

    subtitle("setElement dan setSize(keepData=True)")
    v1.setElement(0, 99)
    v1.setSize(6, keepData=True, fill=-1)
    v1.tampilArray()


def demo_matriks():
    section("DEMO MATRIKS")
    m1 = Matriks.from_array([[1, 2, 3], [4, 5, 6]])
    m2 = Matriks.from_dims_fill(2, 3, 10)

    subtitle("m1")
    m1.tampilArray()
    subtitle("m2")
    m2.tampilArray()

    subtitle("m1 + m2")
    msum = m1.tambah(m2)
    msum.tampilArray()

    subtitle("m2 - m1")
    mdiff = m2.kurang(m1)
    mdiff.tampilArray()

    subtitle("setRow, setCol, setElement")
    m1.setRow(0, [7, 7, 7])
    m1.setCol(1, [8, 8])
    m1.setElement(1, 2, 99)
    m1.tampilArray()


def demo_array2d_beda():
    section("DEMO ARRAY 2D BEDA ELEMEN (Jagged)")
    a1 = Array2DimBedaElemen.from_array([[1, 2], [3, 4, 5]])
    a2 = Array2DimBedaElemen.from_array([[10, 20], [30, 40, 50]])

    subtitle("a1")
    a1.tampilArray()
    subtitle("a2")
    a2.tampilArray()

    subtitle("a1 + a2")
    asum = a1.tambah(a2)
    asum.tampilArray()

    subtitle("a2 - a1")
    adiff = a2.kurang(a1)
    adiff.tampilArray()

    subtitle("insertRow, setRow, setElement")
    a1.insertRow(1, [777])
    a1.setRow(0, [9, 9])
    a1.setElement(2, 1, 88)  # baris ke-2 (0-based), kolom 1
    a1.tampilArray()


def demo_array3d_sama():
    section("DEMO ARRAY 3D SAMA (Uniform)")
    t1 = Array3DimSama.from_n_fill(2, fill=1)   # 2x2x2 filled with 1
    t2 = Array3DimSama.from_dims(2, 2, 2)
    t2.setElement(0, 0, 0, 5)
    t2.setElement(1, 1, 1, 9)

    subtitle("t1")
    t1.tampilArray()
    subtitle("t2")
    t2.tampilArray()

    subtitle("t1 + t2")
    tsum = t1.tambah(t2)
    tsum.tampilArray()

    subtitle("t2 - t1")
    tdiff = t2.kurang(t1)
    tdiff.tampilArray()

    subtitle("setDimensi(keepData=True)")
    t2.setDimensi(2, 3, 2, keepData=True, fill=0)
    t2.tampilArray()


def main():
    demo_vektor()
    demo_matriks()
    demo_array2d_beda()
    demo_array3d_sama()


if __name__ == "__main__":
    main()
