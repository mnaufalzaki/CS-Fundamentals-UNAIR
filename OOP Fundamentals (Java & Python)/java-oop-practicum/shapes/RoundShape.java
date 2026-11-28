package shapes;

public abstract class RoundShape {
    protected double radiusOfCircle;
    protected Center objC;

    // nested class Center (x, y, z) sesuai UML "inner class C"
    public static class Center {
        public double x, y, z;
        public Center(double x, double y) { this(x, y, 0); }
        public Center(double x, double y, double z) { this.x = x; this.y = y; this.z = z; }
        @Override public String toString() { return "Center(" + x + ", " + y + ", " + z + ")"; }
    }

    public RoundShape(double radiusOfCircle) {
        this.radiusOfCircle = radiusOfCircle;
        this.objC = new Center(0, 0, 0);
    }

    public double getRadiusOfCircle() { return radiusOfCircle; }
    public Center getCenter() { return objC; }

    // factory method "Center(...)" versi 2D & 3D (sesuai UML)
    public Center Center(double x, double y) { return (this.objC = new Center(x, y)); }
    public Center Center(double x, double y, double z) { return (this.objC = new Center(x, y, z)); }

    public abstract double getArea();

    @Override
    public String toString() {
        return getClass().getSimpleName() + "{r=" + radiusOfCircle + ", center=" + objC + "}";
    }
}
