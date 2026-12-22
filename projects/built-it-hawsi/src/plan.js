// plan.js — satu-satunya sumber waktu: kamera, akting, efek, SFX (LESSONS #2).
// Waktu kata dari align.json (align_voice LAYAK 4/5) + VO mulai detik 1,0.
import { on } from '../../../engine/camera-grammar.js';

export const DUR = 16, VO_START = 1.0;
// kata kunci (detik adegan = waktu kata align + VO_START)
export const WORD = { lubang: 1.38, banjir: 3.04, kubangan: 6.06, meluap: 8.22, rapat: 11.17, menunggu: 13.96 };

export const SHOTS = [
  { start: 0.0,  end: 1.9,  label: 'SUMUR RESAPAN', pose: 'jempol',  char: { x: -0.2, z: 1.6, height: 2.15, footY: 0 }, subject: { x: -0.6, y: 0.9, z: 1.6 },
    sub: 'Gali lubang ini,' },
  { start: 1.9,  end: 3.9,  label: 'TANDAI DULU',   pose: 'ukur',    char: { x: -0.1, z: 1.9, height: 1.65, footY: 0 }, subject: { x: 0.7, y: 0.5, z: 1.9 },
    sub: 'halaman tidak banjir lagi.' },
  { start: 3.9,  end: 6.6,  label: 'GALI ASAL-ASALAN', pose: 'gali', char: { x: 0.45, z: 1.7, height: 1.8, footY: 0 }, subject: { x: 1.3, y: 0.4, z: 1.6 },
    sub: 'Tapi lubang asal gali cuma jadi kubangan.' },
  { start: 6.6,  end: 9.6,  label: 'HUJAN DERAS',   pose: 'siram',   char: { x: 0.0, z: 1.8, height: 1.8, footY: 0 }, subject: { x: 1.2, y: 0.4, z: 1.5 },
    sub: 'Hujan deras, airnya meluap ke teras.' },
  { start: 9.6,  end: 11.9, label: 'TANAH LIAT RAPAT', pose: 'tandai', char: { x: -0.5, z: 1.7, height: 1.65, footY: 0 }, subject: { x: 0.6, y: -0.7, z: 0.6 },
    sub: 'Kenapa? Tanah liat itu rapat.' },
  { start: 11.9, end: 14.0, label: 'AIR MENUNGGU',  pose: 'cincin',  char: { x: -0.1, z: 1.9, height: 1.7, footY: 0 }, subject: { x: 1.35, y: -0.4, z: 1.2 },
    sub: 'Air tidak turun. Dia cuma menunggu.' },
  { start: 14.0, end: 16.0, label: 'HAWSI BUILT IT', pose: 'penutup', char: { x: -0.35, z: 2.0, height: 1.95, footY: 0 }, subject: { x: 0.2, y: 0.5, z: 1.2 },
    sub: 'Bangun yang benar, air pulang ke tanah.' },
];

// Kunci kamera mendarat 0,25 dtk sebelum kata kunci (jendela ideal 0-0,35).
export const CAMERA_KEYS = [
  { t: 0, pos: [-4.2, 3.6, 12.5], target: [0.2, 0.4, 0.8], fov: 47 },
  on(WORD.lubang,   [-2.0, 3.0, 11.0], [0.4, 0.3, 1.0], 47),
  on(WORD.banjir,   [3.2, 3.4, 11.4],  [0.5, 0.2, 1.0], 47),
  on(WORD.kubangan, [4.0, 2.8, 10.2],  [1.1, 0.1, 1.2], 46),
  on(WORD.meluap,   [-3.4, 3.2, 11.2], [0.6, 0.2, 1.0], 47),
  on(WORD.rapat,    [2.2, 2.6, 11.6],  [0.5, -0.6, 0.4], 48),
  on(WORD.menunggu, [3.6, 3.0, 10.8],  [0.9, -0.2, 0.9], 47),
  { t: 15.2, pos: [-2.6, 4.0, 13.5], target: [0.3, 0.2, 0.8], fov: 48 },
];

export const SOLIDS = [
  { x: -3.1, z: -1.6, r: 1.7, label: 'rumah', occluder: false },
  { x: 3.6, z: -1.2, r: 0.5, label: 'pohon' },
];

export const PLAN = { duration: DUR, shots: SHOTS, cameraKeys: CAMERA_KEYS, solids: SOLIDS };
