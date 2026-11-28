package pakaian1_abstract;

import java.util.Date;

public abstract class Pakaian {
    protected String jenis;
    protected String ukuran;
    protected double harga;

    public Pakaian(String jenis, String ukuran, double harga) {
        this.jenis = jenis; this.ukuran = ukuran; this.harga = harga;
    }

    // overload riwayatBeli()
    public void riwayatBeli() {
        System.out.println("[Riwayat] Beli " + jenis + " ukuran " + ukuran + " seharga " + harga);
    }
    public void riwayatBeli(Date tanggal) {
        System.out.println("[Riwayat] (" + tanggal + ") Beli " + jenis + " ukuran " + ukuran + " seharga " + harga);
    }

    // overload hitungDiskon()
    public double hitungDiskon(double persen) {
        return harga - (harga * persen / 100.0);
    }
    public double hitungDiskon(double persen, String kupon) {
        double after = hitungDiskon(persen);
        if (kupon != null && !kupon.isBlank()) after -= 5000; // contoh kupon
        return Math.max(after, 0);
    }
}
