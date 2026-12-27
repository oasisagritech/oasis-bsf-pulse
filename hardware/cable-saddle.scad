// Millimetres. An M3 screw secures each foot to an independent rail.
// Revision 3 (2026-12-18): waisted foot with rounded screw ends and fillets, chamfered bed edge,
// rounded bridge; same screw holes, tie slot, width, length and height.

// ---------- material profile: https://oasisagritech.org/designs/print-guide/ ----------
// Starting values, not print-tested. Export mating parts with the same profile.
material_profile = "PLA_BENCH";  // "PLA_BENCH" (geometry as drawn) | "PETG_FIELD" | "ASA_FIELD"
shrink_comp = -1;                // added size in percent; -1 = profile value (ASA 0.3, others 0)
fit_clearance = -1;              // added radial clearance in mm on sliding and snap fits; -1 = profile value
mat_shrink = shrink_comp >= 0 ? shrink_comp : material_profile == "ASA_FIELD" ? 0.3 : 0;
mat_fit = fit_clearance >= 0 ? fit_clearance : material_profile == "ASA_FIELD" ? 0.2 : material_profile == "PETG_FIELD" ? 0.1 : 0;
assert(material_profile == "PLA_BENCH" || material_profile == "PETG_FIELD" || material_profile == "ASA_FIELD", "unknown material_profile");
module mat_scale() { scale((1 + mat_shrink / 100) * [1, 1, 1]) children(); }
tie_width = 4;
tie_thickness = 2;
foot_length = 34;
width = 12;
base = 3;
wall = 2.4;
screw_clearance = 3.4;
$fn = 40;
eps = 0.05;
bx = tie_width + 2*wall;                 // bridge length along x (8.8)
bh = base + tie_thickness + wall;        // overall height (7.4)
module rr2d(w, d, r) {   // rounded rectangle, centred (hull of four circles)
  rr = min(r, w/2, d/2);
  hull() for (sx = [-1, 1], sy = [-1, 1]) translate([sx*(w/2 - rr), sy*(d/2 - rr)]) circle(r = rr);
}
module foot2d() {        // screw ends 10 mm wide, 7 mm waist, full 12 mm under the bridge; filleted joins
  offset(r = -2) offset(r = 2) union() {
    for (x = [5, foot_length - 5]) hull() {
      translate([x, width/2]) circle(r = 5);
      translate([foot_length/2, width/2]) circle(r = 3.5);
    }
    translate([foot_length/2, width/2]) rr2d(bx, width, 2);
  }
}
mat_scale() difference() {
    union() {
        // foot, with a stepped 0.6 mm chamfer on the bed edge
        for (k = [0:2]) translate([0, 0, 0.2*k]) linear_extrude(height = 0.2 + eps) offset(delta = -0.6 + 0.2*k) foot2d();
        translate([0, 0, 0.6]) linear_extrude(height = base - 0.6) foot2d();
        // bridge over the tie slot: rounded top edges and rounded corners in plan, standing on the foot
        intersection() {
            translate([foot_length/2, width, base - eps]) rotate([90, 0, 0]) linear_extrude(height = width)
                hull() {
                    translate([-bx/2, 0]) square([bx, 1]);
                    for (sx = [-1, 1]) translate([sx*(bx/2 - 2.4), bh - base + eps - 2.4]) circle(r = 2.4);
                }
            translate([foot_length/2, width/2, 0]) linear_extrude(height = bh) rr2d(bx, width, 2);
        }
    }
    translate([foot_length/2-tie_width/2,-1,base])
        cube([tie_width,width+2,tie_thickness]);
    for(x=[5,foot_length-5])
        translate([x,width/2,-1]) cylinder(h=base+2,d=screw_clearance);
}
