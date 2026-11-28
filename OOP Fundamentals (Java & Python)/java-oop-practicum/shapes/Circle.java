package shapes;

public class Circle extends RoundShape {
    private double phi = Math.PI;

    public Circle(double radiusOfCircle, double x, double y, double z) {
        super(radiusOfCircle);
        Center(x, y, z);
    }

    @Override public double getArea() { return phi * radiusOfCircle * radiusOfCircle; }

    @Override public String toString() { return super.toString() + ", area=" + getArea(); }
}
