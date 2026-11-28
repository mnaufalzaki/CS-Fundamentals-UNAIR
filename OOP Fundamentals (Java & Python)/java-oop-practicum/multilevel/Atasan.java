package multilevel;

public class Atasan extends Pakaian {
    protected String bahan;

    public Atasan(String ukuran, double harga, String bahan) {
        super("Atasan", ukuran, harga);
        this.bahan = bahan;
    }

    @Override public void tampilkanInfo() {
        System.out.println("Atasan bahan " + bahan + ", ukuran " + ukuran + " @ " + harga);
    }
}
