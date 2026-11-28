package pakaian1_abstract;

import java.util.Date;

public class Kaos extends Pakaian {
    private String bahan;

    public Kaos(String ukuran, double harga, String bahan) {
        super("Kaos", ukuran, harga);
        this.bahan = bahan;
    }

    @Override public void riwayatBeli() { // override contoh
        System.out.println("[Riwayat] Kaos " + bahan + " ukuran " + ukuran + " @ " + harga);
    }

    @Override public void riwayatBeli(Date tanggal) {
        System.out.println("[Riwayat] (" + tanggal + ") Kaos " + bahan + " ukuran " + ukuran + " @ " + harga);
    }

    @Override public double hitungDiskon(double persen) { return super.hitungDiskon(persen); }

    @Override public double hitungDiskon(double persen, String kupon) { return super.hitungDiskon(persen, kupon); }

    @Override public String toString() { return "Kaos{ukuran=" + ukuran + ", harga=" + harga + ", bahan=" + bahan + "}"; }
}
