package shapes;

public class Sphere extends RoundShape {
    private double phi = Math.PI;

    public Sphere(double radiusOfCircle, double x, double y, double z) {
        super(radiusOfCircle);
        Center(x, y, z);
    }

    @Override public double getArea() { return 4 * phi * radiusOfCircle * radiusOfCircle; }

    @Override public String toString() { return super.toString() + ", area=" + getArea(); }
}
