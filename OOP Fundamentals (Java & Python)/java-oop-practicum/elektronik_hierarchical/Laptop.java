package elektronik_hierarchical;

public class Laptop extends Elektronik {
    private String model;
    private int currentVolume;
    private int screenSize;

    public Laptop(String brand, String model, int screenSize) {
        super(brand);
        this.model = model;
        this.screenSize = screenSize;
        this.currentVolume = 0;
    }

    @Override public void nyalakan() { System.out.println("Laptop menyala."); }
    @Override public void matikan() { System.out.println("Laptop mati."); }

    @Override public void setVolume(int volume) { this.currentVolume = Math.max(0, Math.min(100, volume)); }
    // overload setVolume(int, boolean) (silentMode)
    public void setVolume(int volume, boolean silentMode) { this.currentVolume = silentMode ? 0 : Math.max(0, Math.min(100, volume)); }

    @Override public String getInfo() {
        return "Laptop " + brand + " " + model + " " + screenSize + "\" vol=" + currentVolume;
    }
}
