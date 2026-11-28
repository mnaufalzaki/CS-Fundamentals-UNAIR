import shapes.*;
import pakaian1_abstract.*;
import sepatu_interface.*;
import pakaian2_interface.*;
import multilevel.*;
import elektronik_hierarchical.*;

import java.util.Date;

public class Main {
    public static void main(String[] args) {
        System.out.println("=== 1. SHAPES ===");
        Circle c = new Circle(7, 1, 2, 0);
        Sphere s = new Sphere(5, 0, 0, 0);
        Tabung t = new Tabung(3, 10, 0, 0, 0);
        System.out.println(c);
        System.out.println(s);
        System.out.println(t);

        System.out.println("\n=== 2. PAKAIAN (abstract) ===");
        pakaian1_abstract.Kaos ka = new pakaian1_abstract.Kaos("L", 120000, "Cotton");
        ka.riwayatBeli();
        ka.riwayatBeli(new Date());
        System.out.println("Harga setelah diskon 10%: " + ka.hitungDiskon(10));
        System.out.println("Harga setelah diskon 10% + kupon: " + ka.hitungDiskon(10, "HEMAT5"));

        System.out.println("\n=== 3. SEPATU + INTERFACE ===");
        SepatuLari sl = new SepatuLari("ZoomX", 42, "Carbon Plate");
        sl.deskripsi(); sl.pakai(); sl.cekTeknologi();
        sl.bersihkan(); sl.bersihkan("Detergent"); sl.bersihkan(true);

        System.out.println("\n=== 4. PAKAIAN (non-abstract + interface) ===");
        pakaian2_interface.Kaos ka2 = new pakaian2_interface.Kaos("M", 90000, "Combed");
        ka2.riwayatBeli();
        System.out.println("Harga diskon 15% + kupon: " + ka2.hitungDiskon(15, "DISC"));

        System.out.println("\n=== 5. MULTILEVEL ===");
        Kemeja k = new Kemeja("L", 150000, "Poplin", "Slim Fit");
        k.tampilkanInfo();
        System.out.println("Harga diskon 5%: " + k.hitungDiskon(5));

        System.out.println("\n=== 6. HIERARCHICAL (ELEKTRONIK) ===");
        Laptop lap = new Laptop("Lenovo", "Slim 7", 14);
        lap.nyalakan(); lap.setVolume(60); lap.setVolume(100, true); // silent mode
        System.out.println(lap.getInfo());
        Smartphone hp = new Smartphone("Samsung", "S24", "Android");
        hp.nyalakan(); hp.setVolume(35);
        System.out.println(hp.getInfo());

        System.out.println("\n[SELESAI]");
    }
}
