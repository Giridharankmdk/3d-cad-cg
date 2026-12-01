"""First natural frequency hand estimate for a webbed shaker fixture (single-DOF, no dependencies).

Example (4 steel webs 10 mm thick x 120 mm wide, 80 mm standoff, 3 kg DUT, 2 kg top plate, test to 500 Hz):
    python fn_estimate.py --material steel --n 4 --t 10 --w 120 --L 80 --m-dut 3 --m-top 2 --fmax 500

Lateral mode: the webs act as cantilevers (bending + shear deflection). Motion parallel to the web's width (strong axis, the default) or
its thickness (--weak). Axial mode: the webs act as columns. Output is optimistic; a 0.7 knock-down is also shown.
"""
import argparse
import math

MATERIALS = {"steel": (200e9, 7850.0), "al6061": (69e9, 2700.0)}  # E [Pa], rho [kg/m^3]


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--material", choices=MATERIALS, default="steel")
    p.add_argument("--n", type=int, required=True, help="number of identical webs/standoffs")
    p.add_argument("--t", type=float, required=True, help="web thickness, mm")
    p.add_argument("--w", type=float, required=True, help="web width, mm")
    p.add_argument("--L", type=float, required=True, help="standoff height, mm")
    p.add_argument("--m-dut", type=float, required=True, help="DUT mass, kg")
    p.add_argument("--m-top", type=float, default=0.0, help="DUT mounting plate mass, kg")
    p.add_argument("--weak", action="store_true", help="lateral motion across the web thickness (weak axis)")
    p.add_argument("--fmax", type=float, help="upper test frequency, Hz")
    p.add_argument("--margin", type=float, default=1.5, help="required f1 / fmax (default 1.5)")
    p.add_argument("--knockdown", type=float, default=0.7, help="practical factor on ideal f1 (default 0.7)")
    a = p.parse_args()

    E, rho = MATERIALS[a.material]
    t, w, L = a.t / 1e3, a.w / 1e3, a.L / 1e3
    h, b = (t, w) if a.weak else (w, t)  # h = dimension along the motion
    m_webs = a.n * rho * t * w * L
    m_eff = a.m_dut + a.m_top + 0.24 * m_webs

    # Bending and shear springs in series (Timoshenko): shear dominates for stocky webs (L/h < ~3)
    k_bend = 3 * E * (b * h**3 / 12) / L**3
    k_shear = (5 / 6) * (E / 2.6) * (b * h) / L  # kappa * G * A / L, G = E / (2 (1 + 0.3))
    k_lat = a.n / (1 / k_bend + 1 / k_shear)
    k_ax = a.n * E * (t * w) / L
    target = a.fmax * a.margin if a.fmax else None

    print(f"material {a.material}, webs {a.n} x {a.t}x{a.w} mm, standoff {a.L} mm, web mass {m_webs:.2f} kg, "
          f"m_eff {m_eff:.2f} kg")
    for name, k in (("lateral" + (" (weak axis)" if a.weak else " (strong axis)"), k_lat), ("axial", k_ax)):
        f = math.sqrt(k / m_eff) / (2 * math.pi)
        line = f"{name:24s} k {k / 1e6:10.2f} N/mm   f1 ideal {f:8.0f} Hz   practical {f * a.knockdown:8.0f} Hz"
        if target:
            line += f"   {'PASS' if f * a.knockdown >= target else 'FAIL'} (target {target:.0f} Hz)"
        print(line)


if __name__ == "__main__":
    main()
