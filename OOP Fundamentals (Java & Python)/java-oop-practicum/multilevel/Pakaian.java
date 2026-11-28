package multilevel;

public class Pakaian {
    protected String jenis;
    protected String ukuran;
    protected double harga;

    public Pakaian(String jenis, String ukuran, double harga) {
        this.jenis = jenis; this.ukuran = ukuran; this.harga = harga;
    }

    public void tampilkanInfo() {
        System.out.println(jenis + " ukuran " + ukuran + " @ " + harga);
    }

    public double hitungDiskon(double persen) { return harga - harga * persen / 100.0; }
}
