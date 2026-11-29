// Split layers let the heavy base stay still while the crew turns, breathes and recoils.
function flameDirection(angle) { return (Math.round((angle || 0) / (Math.PI / 4)) % 8 + 8) % 8; }
function flamePose(b) {
  var t = screen === 'raid' && R ? R.now || now() : now();
  var elapsed = b.fire ? Math.max(0, t - b.fire) / 1000 : 2;
  if (b.winding) return -.09 - .055 * Math.min(1, (b.press || 0) / .18);
  if (elapsed < .62) return .15 * Math.exp(-elapsed * 5.8) * Math.cos(elapsed * 23);
  return .018 * Math.sin(t / 310 + (b.id || 0));
}
function drawFlameCrew(b, p, st, im, k, wobbleScale, dead) {
  var cs = st.cell, baseHeight = flameDeck(b.lv) + .111;
  function tile(index) { ctx.drawImage(im, (index % 5) * cs, Math.floor(index / 5) * cs, cs, cs,
    -st.ax * k, -st.ay * k, cs * k, cs * k); }
  ctx.save(); ctx.translate(p.x, p.y); ctx.scale(wobbleScale[0], wobbleScale[1]);
  if (b.lv === 0) ctx.globalAlpha = .55;
  if (dead) { ctx.globalAlpha = .76; ctx.scale(1,.78); }
  tile(8);
  if (!dead) {
    var t = screen === 'raid' && R ? R.now || now() : now();
    var phase = flameIdlePhase(b,t), flinch = Math.max(0, 1 - Math.abs(phase - 18.83) / .21);
    var stretch = flamePose(b) + .17 * flinch, pivot = -baseHeight * .803 * st.ppu * k;
    ctx.translate(0, pivot); ctx.scale(1 - .65 * stretch, 1 + stretch); ctx.translate(0,-pivot);
    tile(flameDirection(b.aim));
    if (phase >= 0) {
      var scale = st.ppu * k;
      ctx.translate(0,pivot); ctx.scale(scale,scale);
      drawFlameIdle(b,phase);
    }
  }
  ctx.restore();
}
function flameDeck(level) {
  var n = Math.max(1,level) - 1;
  return .29 + .047 * Math.floor(n / 3) + .012 * (n % 3);
}
// Crew-local coordinates are measured in tiles from the feet, using the atlas camera.
function flameAnchor(angle, forward, across, height) {
  var c = Math.cos(angle), s = Math.sin(angle);
  var x = forward*c - across*s, y = forward*s + across*c;
  return {x:(x-y)*H, y:(x+y)*H*.596 - height*.803};
}
function flameNozzle(b, angle) {
  var rank = Math.max(1,b.lv) - 1;
  return flameAnchor(angle,.965 + .051*Math.floor(rank/3) + .011*(rank%3),.30,.858);
}
function flameIdlePhase(b,t) {
  if (!b.id || !b.lv || b.dead || b.up || b.winding) return -1;
  if (b.lastAimAt !== undefined) {
    var quiet = t - b.lastAimAt;
    return quiet < 750 ? -1 : ((quiet - 750) / 1000) % 24;
  }
  return (t / 1000 + b.id * 3.71) % 24;
}
function idleFlame(x,y,size,t) {
  ctx.save();ctx.translate(x,y);ctx.scale(size,size);
  var sway = .22*Math.sin(t*11);
  ctx.beginPath(); ctx.moveTo(0,.04);
  ctx.bezierCurveTo(-.72,.02,-.48,-.55,-.29,-.75);
  ctx.quadraticCurveTo(-.35,-.42,-.12,-.46);
  ctx.quadraticCurveTo(.2,-.76,sway,-1.42);
  ctx.bezierCurveTo(.94,-.66,.60,.06,0,.04);
  ctx.fillStyle='#ff772b';ctx.fill();
  ctx.beginPath();ctx.moveTo(0,0);ctx.quadraticCurveTo(-.33,-.15,.08,-.71);
  ctx.quadraticCurveTo(.48,-.13,0,0);ctx.fillStyle='#fff1a0';ctx.fill();ctx.restore();
}
function idleVapour(x,y,t,strength) {
  for (var i=0;i<3;i++) {
    var u=(t*.74+i/3)%1;
    ctx.fillStyle='rgba(226,240,245,'+(.52*Math.sin(Math.PI*u)*strength)+')';
    ctx.beginPath();ctx.ellipse(x+.10*Math.sin(t*2+u*4)*u,y-.10-.60*u,
      .045+.12*u,.068+.10*u,-.35,0,Math.PI*2);ctx.fill();
  }
}
function drawFlameIdle(b,t) {
  var angle=flameDirection(b.aim)*Math.PI/4, muzzle=flameNozzle(b,angle);
  var cap=flameAnchor(angle,-.19,0,1.53);
  var puff=Math.max(0,Math.sin(t*1.55));
  idleFlame(muzzle.x,muzzle.y,.14+.035*Math.sin(t*13),t);
  if (puff>.02) idleVapour(muzzle.x,muzzle.y,t,puff);
  if (t<18 || t>21.65) return;

  if (t<18.65) {
    var fly=(t-18)/.65;
    idleFlame(muzzle.x+(cap.x-muzzle.x)*fly,muzzle.y+(cap.y-muzzle.y)*fly-.48*Math.sin(fly*Math.PI),.09,t);
  } else if (t<20.32) {
    var heat=Math.min(1,(t-18.65)*6,(20.32-t)*7);
    idleFlame(cap.x,cap.y,(.31+.04*Math.sin(t*17))*heat,t);
  }
  if (t<19.15) return;
  // The pail rises beside the wing, tips over the cap and drops out of sight.
  var side=cap.x<=0 ? -1 : 1;
  var lift=clamp(Math.min((t-19.15)/.74,(21.65-t)/.66),0,1);
  var tilt=clamp(Math.min((t-19.89)/.29,(20.99-t)/.33),0,1);
  var px=cap.x+side*(.40+.10*lift), py=cap.y+.71-.97*lift;
  var wingX=cap.x+side*.16, wingY=cap.y+.72;
  var gripX=px-side*.09, gripY=py-.10*lift;
  ctx.save();ctx.globalAlpha*=lift;
  ctx.beginPath();ctx.moveTo(wingX,wingY);
  ctx.quadraticCurveTo(wingX+side*.24,wingY+.02,gripX,gripY);
  ctx.quadraticCurveTo(gripX-side*.08,gripY-.09,gripX-side*.13,gripY+.07);
  ctx.quadraticCurveTo(wingX-side*.05,wingY+.01,wingX,wingY);
  ctx.fillStyle='#fff2d2';ctx.fill();ctx.lineWidth=.018;ctx.strokeStyle='#c79b68';ctx.stroke();
  ctx.restore();
  ctx.save();ctx.translate(px,py);ctx.scale(side*lift,lift);ctx.rotate(-1.1*tilt);
  ctx.lineWidth=.028;ctx.strokeStyle='#264d70';
  ctx.beginPath();ctx.arc(0,-.09,.13,Math.PI,2*Math.PI);ctx.stroke();
  ctx.beginPath();ctx.moveTo(-.20,-.09);ctx.lineTo(.20,-.09);
  ctx.lineTo(.14,.18);ctx.quadraticCurveTo(0,.24,-.14,.18);ctx.closePath();
  ctx.fillStyle='#46bbdb';ctx.fill();ctx.stroke();
  ctx.beginPath();ctx.ellipse(0,-.09,.20,.057,0,0,Math.PI*2);
  ctx.fillStyle='#bafaff';ctx.fill();ctx.stroke();ctx.restore();
  if (t>=20 && t<20.62) {
    var flow=Math.sin((t-20)/.62*Math.PI);
    ctx.beginPath();ctx.moveTo(px-side*.17,py+.08);
    ctx.quadraticCurveTo(cap.x,py+.05,cap.x,cap.y+.05);
    ctx.lineWidth=.095*flow+.008;ctx.lineCap='round';ctx.strokeStyle='#70e4ff';ctx.stroke();
  }
  if (t>=20.28 && t<21.19) {
    var drop=(t-20.28)/.91;
    for (var i=0;i<6;i++) {
      var spread=(i-2.5)/2.5;
      ctx.beginPath();ctx.ellipse(cap.x+spread*.70*drop,cap.y+.59*drop*drop-(.40-.12*Math.abs(spread))*Math.sin(Math.PI*drop),
        .042*(1-drop),.081*(1-drop),spread*.66,0,Math.PI*2);ctx.fillStyle='#87eaff';ctx.fill();
    }
    idleVapour(cap.x,cap.y,t,1-drop);
  }
}
function drawFlameFan(f, phase) {
  var b=f.source, angle=flameDirection(b.aim)*Math.PI/4, muzzle=flameNozzle(b,angle);
  var foot=flameDeck(b.lv)+.111, stretch=flamePose(b), scale=cam.s;
  var p=toScreen(f.x,f.y);
  p.x+=muzzle.x*scale*(1-.65*stretch);
  p.y+=(-foot*.803+muzzle.y*(1+stretch))*scale;
  var tip = toScreen(f.x+Math.cos(f.angle)*f.range, f.y+Math.sin(f.angle)*f.range, .35);
  var dx = tip.x-p.x, dy = tip.y-p.y, length = Math.hypot(dx,dy);
  var grow = Math.min(1, .20+phase*3.9), fade = Math.min(1,(1-phase)*4);
  var L = length*grow, width = Math.min(.68*scale,length*.30)*grow;
  ctx.save(); ctx.translate(p.x,p.y); ctx.rotate(Math.atan2(dy,dx)); ctx.globalAlpha = fade;
  // Three nested tongues with a moving scalloped edge. No per-frame particle allocation.
  function tongue(n,w,colour,offset) {
    var flick = Math.sin(20*phase+offset)*w*.21;
    ctx.beginPath(); ctx.moveTo(0,0);
    ctx.bezierCurveTo(n*.20,-w*.18,n*.42,-w*.86,n*.62,-w*.72+flick);
    ctx.quadraticCurveTo(n*.57,-w*.45,n*.82,-w*.90+flick);
    ctx.quadraticCurveTo(n*.75,-w*.42,n,-w*.16+flick);
    ctx.quadraticCurveTo(n*.92,w*.14,n*.82,w*.18);
    ctx.quadraticCurveTo(n*.97,w*.39,n*.90,w*.64+flick);
    ctx.quadraticCurveTo(n*.74,w*.40,n*.63,w*.76);
    ctx.bezierCurveTo(n*.41,w*.70,n*.19,w*.12,0,0);
    ctx.fillStyle=colour; ctx.fill();
  }
  tongue(L,width,'#f44926',0);
  tongue(L*.87,width*.73,'#ff9827',1.7);
  tongue(L*.64,width*.44,'#fff18c',3.1);
  for (var i=0;i<3;i++) {
    var drift=(phase*1.8+i*.34)%1, sparkX=L*(.65+.38*drift), sparkY=(i%2?1:-1)*width*(.6+.38*drift);
    ctx.fillStyle=i%2?'#ffcd51':'#ff8431'; ctx.beginPath();
    ctx.ellipse(sparkX,sparkY,scale*.088,scale*.035,0,0,Math.PI*2);ctx.fill();
  }
  ctx.restore();
}
