package sepatu_interface;

public abstract class Sepatu {
    protected String merek;
    protected int ukuran;

    public Sepatu(String merek, int ukuran) { this.merek = merek; this.ukuran = ukuran; }

    public abstract void deskripsi();
    public abstract void pakai();
    public int getUkuran() { return ukuran; }
}
