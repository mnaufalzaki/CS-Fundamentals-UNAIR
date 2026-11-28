package pakaian2_interface;

import java.util.Date;

public class Kaos extends Pakaian implements Pembelian {
    private String bahan;

    public Kaos(String ukuran, double harga, String bahan) {
        super("Kaos", ukuran, harga);
        this.bahan = bahan;
    }

    @Override public void riwayatBeli() {
        System.out.println("[Pembelian] Kaos bahan " + bahan + " ukuran " + ukuran + " harga " + harga);
    }

    @Override public void riwayatBeli(Date tanggal) {
        System.out.println("[Pembelian] (" + tanggal + ") Kaos bahan " + bahan + " ukuran " + ukuran + " harga " + harga);
    }
}
