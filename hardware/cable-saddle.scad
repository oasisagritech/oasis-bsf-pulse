// Millimetres. An M3 screw secures each foot to an independent rail.
tie_width = 4;
tie_thickness = 2;
foot_length = 34;
width = 12;
base = 3;
wall = 2.4;
screw_clearance = 3.4;
$fn = 40;
difference() {
    union() {
        cube([foot_length,width,base]);
        translate([foot_length/2-tie_width/2-wall,0,base-0.1])
            cube([tie_width+2*wall,width,tie_thickness+wall+0.1]);
    }
    translate([foot_length/2-tie_width/2,-1,base])
        cube([tie_width,width+2,tie_thickness]);
    for(x=[5,foot_length-5])
        translate([x,width/2,-1]) cylinder(h=base+2,d=screw_clearance);
}
