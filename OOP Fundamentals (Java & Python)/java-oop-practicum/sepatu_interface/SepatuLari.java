package sepatu_interface;

public class SepatuLari extends Sepatu implements FiturOlahraga {
    private String teknologiSol;

    public SepatuLari(String merek, int ukuran, String teknologiSol) {
        super(merek, ukuran);
        this.teknologiSol = teknologiSol;
    }

    @Override public void deskripsi() {
        System.out.println("Sepatu lari " + merek + " uk." + ukuran + " dengan teknologi " + teknologiSol);
    }

    @Override public void pakai() { System.out.println("Dipakai untuk jogging..."); }

    @Override public void cekTeknologi() { System.out.println("Teknologi sol: " + teknologiSol); }

    // overloading "bersihkan"
    public void bersihkan() { System.out.println("Bersihkan dengan lap kering."); }
    public void bersihkan(String jenisSabun) { System.out.println("Cuci pakai sabun: " + jenisSabun); }
    public void bersihkan(boolean cuciBasah) {
        System.out.println(cuciBasah ? "Direndam dan dicuci." : "Cukup disikat ringan.");
    }
}
