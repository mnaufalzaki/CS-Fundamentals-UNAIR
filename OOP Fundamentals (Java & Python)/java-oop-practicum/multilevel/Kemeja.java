package multilevel;

public class Kemeja extends Atasan {
    private String model;

    public Kemeja(String ukuran, double harga, String bahan, String model) {
        super(ukuran, harga, bahan);
        this.model = model;
        this.jenis = "Kemeja";
    }

    @Override public void tampilkanInfo() {
        System.out.println("Kemeja model " + model + ", bahan " + bahan + ", ukuran " + ukuran + " @ " + harga);
    }
}
