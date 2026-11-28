package elektronik_hierarchical;

public abstract class Elektronik {
    protected String brand;

    public Elektronik(String brand) { this.brand = brand; }

    public abstract void nyalakan();
    public abstract void matikan();
    public abstract void setVolume(int volume);
    public abstract String getInfo();
}
