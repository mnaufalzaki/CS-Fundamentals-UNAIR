package elektronik_hierarchical;

public class Smartphone extends Elektronik {
    private String model;
    private int currentVolume;
    private String os;

    public Smartphone(String brand, String model, String os) {
        super(brand);
        this.model = model;
        this.os = os;
    }

    @Override public void nyalakan() { System.out.println("Smartphone menyala."); }
    @Override public void matikan() { System.out.println("Smartphone mati."); }
    @Override public void setVolume(int volume) { this.currentVolume = Math.max(0, Math.min(100, volume)); }

    @Override public String getInfo() {
        return "Smartphone " + brand + " " + model + " (" + os + ") vol=" + currentVolume;
    }
}
