intersection() { include <holder.scad>; union() {
  hull() {
    translate([-30,-15,-1]) cylinder(r=3,h=11,$fn=64);
    translate([-30,15,-1]) cylinder(r=3,h=11,$fn=64);
  }
  hull() {
    translate([30,-15,-1]) cylinder(r=3,h=11,$fn=64);
    translate([30,15,-1]) cylinder(r=3,h=11,$fn=64);
  }
} }
