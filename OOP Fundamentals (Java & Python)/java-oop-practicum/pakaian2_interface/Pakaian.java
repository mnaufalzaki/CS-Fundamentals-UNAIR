package pakaian2_interface;

public class Pakaian {
    protected String jenis;
    protected String ukuran;
    protected double harga;

    public Pakaian(String jenis, String ukuran, double harga) {
        this.jenis = jenis; this.ukuran = ukuran; this.harga = harga;
    }

    public double hitungDiskon(double persen) { return harga - (harga * persen / 100.0); }
    public double hitungDiskon(double persen, String kupon) {
        double after = hitungDiskon(persen);
        if (kupon != null && !kupon.isBlank()) after -= 5000;
        return Math.max(after, 0);
    }
}
