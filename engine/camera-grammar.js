// camera-grammar.js — kamera grammar kit versi ramping.
// Aturan terukur 03_CAMERA_GRAMMAR.md + LESSONS pipeline:
// - gerakan mendarat DI kata kunci, selesai 0-0,35 dtk sebelum kata mulai
// - ease puncak kecepatan ±40% durasi gerakan, mulai lembut, settle lebih lama
// - kamera tidak pernah diam: creep terus di antara gerakan
// - push-in bawaan, pull-back untuk reveal, arc/pan pindah subjek
// Ditambah master kamera Iswah: pindah adegan 1-3 detik, tiap kalimat ada adegan.

// Ease dengan puncak kecepatan di 40%: gabungan dua kurva halus.
export function easePeak40(u) {
  u = Math.min(1, Math.max(0, u));
  return u < 0.4
    ? 0.5 * (1 - Math.cos(Math.PI * u / 0.4)) * 0.62
    : 0.62 + 0.38 * (1 - Math.pow(1 - (u - 0.4) / 0.6, 2.2));
}

const lerp = (a, b, u) => a + (b - a) * u;
const lerp3 = (a, b, u) => [lerp(a[0], b[0], u), lerp(a[1], b[1], u), lerp(a[2], b[2], u)];

// Satu take kamera: kunci-kunci {t, pos, target, fov} yang mendarat di kata.
// Di antara kunci kamera bergerak easePeak40; sesudah kunci terakhir creep-in.
export class CameraTake {
  constructor(keys) { this.keys = keys.slice().sort((a, b) => a.t - b.t); }
  sample(t) {
    const k = this.keys;
    if (t <= k[0].t) return { pos: k[0].pos, target: k[0].target, fov: k[0].fov ?? 46 };
    for (let i = 0; i < k.length - 1; i++) {
      if (t <= k[i + 1].t) {
        const u = easePeak40((t - k[i].t) / Math.max(0.001, k[i + 1].t - k[i].t));
        return {
          pos: lerp3(k[i].pos, k[i + 1].pos, u),
          target: lerp3(k[i].target, k[i + 1].target, u),
          fov: lerp(k[i].fov ?? 46, k[i + 1].fov ?? 46, u),
        };
      }
    }
    // creep-in 3%/detik menuju target supaya tidak pernah diam
    const last = k[k.length - 1], dt = t - last.t;
    const dir = last.target.map((v, i) => v - last.pos[i]);
    const len = Math.hypot(...dir) || 1;
    const step = Math.min(0.03 * len * dt, len * 0.18);
    return {
      pos: last.pos.map((v, i) => v + dir[i] / len * step),
      target: last.target, fov: last.fov ?? 46,
    };
  }
  speedAt(t) {
    const a = this.sample(t), b = this.sample(t + 0.05);
    return Math.hypot(b.pos[0] - a.pos[0], b.pos[1] - a.pos[1], b.pos[2] - a.pos[2]) / 0.05;
  }
}

// Bangun kunci yang mendarat sebelum kata: on(waktuKata, pos, target, fov)
// menghasilkan kunci pada waktuKata - lead (lead bawaan 0,25 dtk, jendela ideal 0-0,35).
export function on(wordTime, pos, target, fov = 46, lead = 0.25) {
  return { t: Math.max(0, wordTime - lead), pos, target, fov, wordTime };
}
