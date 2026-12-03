"use strict";
const byId = id => document.getElementById(id);
const map = byId("map").getContext("2d");
const stops = [[44,31,80],[113,49,111],[194,74,76],[246,151,69],[255,232,144]];
function render() {
  const warming = Number(byId("heat").value);
  let peak = 0;
  for (let y=0; y<24; y++) {
    for (let x=0; x<32; x++) {
      const rise = warming * Math.exp(-((x-19)**2/62 + (y-10)**2/33));
      const shade = rise / 5;
      const i = Math.min(3, Math.floor(shade));
      const rgb = stops[i].map((v,c) => Math.round(v+(shade-i)*(stops[i+1][c]-v)));
      map.fillStyle = "rgb("+rgb.join(",")+")";
      map.fillRect(x,y,1,1);
      peak = Math.max(peak,22+rise);
    }
  }
  byId("peak").value = peak.toFixed(1)+" °C";
  byId("degrees").value = warming+" °C";
  const kg = id => Number(byId(id).value);
  for (const id of ["feed","evap","harvest"]) byId(id+"Val").value = kg(id).toFixed(2)+" kg";
  byId("mass").value = (8+kg("feed")-kg("evap")-kg("harvest")).toFixed(2)+" kg";
}
document.addEventListener("input",render);
render();
