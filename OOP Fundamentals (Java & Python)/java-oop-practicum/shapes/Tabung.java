package shapes;

public class Tabung extends RoundShape {
    private double tinggi;
    private double phi = Math.PI;

    public Tabung(double radius, double tinggi, double x, double y, double z) {
        super(radius);
        this.tinggi = tinggi;
        Center(x, y, z);
    }

    // luas permukaan tabung = 2πr(r + t)
    @Override public double getArea() { return 2 * phi * radiusOfCircle * (radiusOfCircle + tinggi); }

    @Override public String toString() {
        return super.toString() + ", tinggi=" + tinggi + ", area=" + getArea();
    }
}
