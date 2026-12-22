// checker.mjs — gerbang framing/logika kit versi ramping (06_CHECKS.md).
// Render dilarang bila gerbang keras gagal. Dipakai proyek sebelum render penuh:
//   node src/check.mjs   ->  PASS hard=0  atau daftar FAIL
import { CameraTake } from './camera-grammar.js';

// plan: {duration, shots:[{start,end,label,pose,char:{x,z,height},subject:{x,y,z}}],
//        cameraKeys:[{t,pos,target,fov,wordTime}], solids:[{x,z,r,label}]}
// Semua koordinat dunia: tanah y=0, karakter berdiri di (x,z) setinggi height.
export function runChecks(plan) {
  const hard = [], warn = [];
  const take = new CameraTake(plan.cameraKeys);

  // Gerbang pendaratan kamera: selesai 0-0,35 dtk sebelum kata (LESSONS #4)
  for (const k of plan.cameraKeys) {
    if (k.wordTime === undefined) continue;
    const lead = k.wordTime - k.t;
    if (lead < 0 || lead > 0.35) hard.push(`LANDING kunci t=${k.t.toFixed(2)} lead=${lead.toFixed(2)} di luar jendela 0-0,35`);
  }

  // Master kamera Iswah: adegan 1-3 detik
  for (const s of plan.shots) {
    const d = s.end - s.start;
    if (d > 3.0) hard.push(`SHOT ${s.label} ${d.toFixed(2)} dtk > 3 dtk`);
    if (d < 0.8) warn.push(`SHOT ${s.label} ${d.toFixed(2)} dtk sangat pendek`);
    if (!s.pose) hard.push(`SHOT ${s.label} tanpa karakter logis`);
  }

  // Sampel tiap 0,1 detik: framing + logika
  for (let t = 0; t <= plan.duration; t += 0.1) {
    const shot = plan.shots.find(s => t >= s.start && t < s.end) || plan.shots[plan.shots.length - 1];
    const cam = take.sample(t);
    // FLOOR: kaki karakter di tanah
    if (Math.abs(shot.char.footY ?? 0) > 0.02) hard.push(`FLOOR t=${t.toFixed(1)} kaki y=${shot.char.footY}`);
    // CAMIN: kamera tidak di bawah tanah / di dalam benda padat
    if (cam.pos[1] < 0.4) hard.push(`CAMIN t=${t.toFixed(1)} kamera y=${cam.pos[1].toFixed(2)}`);
    for (const sol of plan.solids || []) {
      const d = Math.hypot(cam.pos[0] - sol.x, cam.pos[2] - sol.z);
      if (d < sol.r) hard.push(`CAMIN t=${t.toFixed(1)} kamera di dalam ${sol.label}`);
    }
    // Jarak kamera ke subjek masuk akal, subjek tidak terlalu kecil/besar
    const dist = Math.hypot(cam.pos[0] - shot.subject.x, cam.pos[1] - shot.subject.y, cam.pos[2] - shot.subject.z);
    if (dist < 2.2) hard.push(`CROP t=${t.toFixed(1)} kamera terlalu dekat ${dist.toFixed(2)} m`);
    if (dist > 16) warn.push(`EDGE t=${t.toFixed(1)} subjek jauh ${dist.toFixed(1)} m`);
    // OCCL sederhana: benda padat di antara kamera dan karakter
    for (const sol of plan.solids || []) {
      if (sol.occluder === false) continue;
      const ax = cam.pos[0], az = cam.pos[2], bx = shot.char.x, bz = shot.char.z;
      const vx = bx - ax, vz = bz - az, L2 = vx * vx + vz * vz || 1;
      const u = Math.max(0, Math.min(1, ((sol.x - ax) * vx + (sol.z - az) * vz) / L2));
      const d = Math.hypot(sol.x - (ax + u * vx), sol.z - (az + u * vz));
      if (d < sol.r * 0.8 && u > 0.15 && u < 0.85) hard.push(`OCCL t=${t.toFixed(1)} ${sol.label} menutupi karakter`);
    }
    // Kamera tidak diam (master kamera + grammar kit)
    if (t > 0.2 && t < plan.duration - 0.2 && take.speedAt(t) < 0.02)
      warn.push(`STILL t=${t.toFixed(1)} kamera nyaris diam`);
  }
  const uniq = a => [...new Set(a.map(s => s.replace(/t=[\d.]+/, 't=*')))];
  return { hard: uniq(hard), warn: uniq(warn) };
}

export function report(plan, name = 'proyek') {
  const { hard, warn } = runChecks(plan);
  console.log(`CHECK ${name}: PASS hard=${hard.length} warn=${warn.length}`);
  hard.forEach(h => console.log('  FAIL', h));
  warn.forEach(w => console.log('  warn', w));
  if (hard.length) { console.error('Gerbang keras gagal — render dilarang.'); process.exit(1); }
  return { hard, warn };
}
