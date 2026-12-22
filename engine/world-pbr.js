// world-pbr.js — dunia 3D semi-realistis PBR + cahaya premium Lite.
// Adaptasi ramping dari WORLD_PBR.md + world_pbr.ts (animated-shorts-pipeline)
// dan 08_PREMIUM_LIGHT.md (animated-shorts-kit), ditulis ulang untuk Three.js polos.
// Karakter TIDAK memakai material ini (tetap billboard sprite Hawsi).
import * as THREE from 'three';

// Tabel rough/metal dari WORLD_PBR pipeline.
export const PBR_TABLE = {
  aspal:   { rough: 0.93, grain: 0.14 },
  beton:   { rough: 0.85, grain: 0.08 },
  baja:    { rough: 0.35, metal: 0.9 },
  cat:     { rough: 0.45, metal: 0.35 },
  kaca:    { rough: 0.05, metal: 0.7 },
  air:     { rough: 0.07, metal: 0.05, env: 1.8 },
  tanah:   { rough: 0.97, grain: 0.14 },
  kayu:    { rough: 0.80 },
  rumput:  { rough: 0.95, grain: 0.18 },
  genteng: { rough: 0.72, grain: 0.10 },
  dinding: { rough: 0.88, grain: 0.06 },
};

function grainTexture(base, grain, scale = 256, blotch = 0) {
  const c = document.createElement('canvas'); c.width = c.height = scale;
  const g = c.getContext('2d');
  g.fillStyle = base; g.fillRect(0, 0, scale, scale);
  let seed = 42;
  const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const img = g.getImageData(0, 0, scale, scale), d = img.data;
  const col = new THREE.Color(base);
  for (let y = 0; y < scale; y++) for (let x = 0; x < scale; x++) {
    const i = (y * scale + x) * 4;
    const n = Math.sin(x * 0.31 + Math.sin(y * 0.23) * 3) * Math.cos(y * 0.27 + Math.sin(x * 0.19) * 3);
    const f = 1 + grain * (rnd() - 0.5) * 1.6 + blotch * n * 0.35;
    d[i] = Math.min(255, col.r * 255 * f); d[i + 1] = Math.min(255, col.g * 255 * f); d[i + 2] = Math.min(255, col.b * 255 * f);
  }
  g.putImageData(img, 0, 0);
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  return t;
}

export function worldMat(color, kind = 'tanah', extra = {}) {
  const p = PBR_TABLE[kind] || {};
  const mat = new THREE.MeshStandardMaterial({
    map: grainTexture(color, p.grain ?? 0.08, 256, extra.blotch ?? 0.25),
    roughness: extra.rough ?? p.rough ?? 0.85,
    metalness: extra.metal ?? p.metal ?? 0,
    envMapIntensity: extra.env ?? p.env ?? 0.55,
    transparent: extra.opacity !== undefined && extra.opacity < 1,
    opacity: extra.opacity ?? 1,
  });
  if (extra.repeat) mat.map.repeat.set(extra.repeat[0], extra.repeat[1]);
  return mat;
}

// Peta lingkungan langit prosedural (pantulan air/baja/cat), pola skyEnv pipeline.
export function skyEnv(renderer) {
  const c = document.createElement('canvas'); c.width = 512; c.height = 256;
  const g = c.getContext('2d');
  const gr = g.createLinearGradient(0, 0, 0, 256);
  gr.addColorStop(0, '#5f9ae0'); gr.addColorStop(0.42, '#a9cdf0');
  gr.addColorStop(0.5, '#f1e6cc'); gr.addColorStop(0.56, '#a39580'); gr.addColorStop(1, '#6b6558');
  g.fillStyle = gr; g.fillRect(0, 0, 512, 256);
  const sg = g.createRadialGradient(150, 70, 0, 150, 70, 34);
  sg.addColorStop(0, 'rgba(255,250,235,1)'); sg.addColorStop(0.25, 'rgba(255,240,205,0.85)'); sg.addColorStop(1, 'rgba(255,230,190,0)');
  g.fillStyle = sg; g.fillRect(0, 0, 512, 256);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace; t.mapping = THREE.EquirectangularReflectionMapping;
  const sc = new THREE.Scene();
  sc.add(new THREE.Mesh(new THREE.SphereGeometry(50, 32, 16), new THREE.MeshBasicMaterial({ map: t, side: THREE.BackSide })));
  const pm = new THREE.PMREMGenerator(renderer);
  const rt = pm.fromScene(sc, 0.02); pm.dispose();
  return rt.texture;
}

// Cahaya premium Lite: bayangan matahari menutup seluruh bingkai
// (pelajaran Light 1 kit: shadow box lebar, bukan hanya sekitar karakter),
// tanpa glow susu, warna tidak terbakar matahari.
export function premiumLight(scene, renderer) {
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.02;
  scene.add(new THREE.HemisphereLight(0xdff2ff, 0x8a6a4a, 0.85));
  const sun = new THREE.DirectionalLight(0xfff0d6, 2.6);
  sun.position.set(7, 11, 6); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  sun.shadow.camera.left = -11; sun.shadow.camera.right = 11;
  sun.shadow.camera.top = 11; sun.shadow.camera.bottom = -11;
  sun.shadow.camera.far = 40; sun.shadow.bias = -0.0004; sun.shadow.radius = 3;
  scene.add(sun);
  return sun;
}

// Kubah langit gradasi + awan billboard lembut yang bergerak (lingkungan hidup).
export function skyDome(scene) {
  const c = document.createElement('canvas'); c.width = 64; c.height = 256;
  const g = c.getContext('2d');
  const gr = g.createLinearGradient(0, 0, 0, 256);
  gr.addColorStop(0, '#4f97dd'); gr.addColorStop(0.55, '#9ecdf2'); gr.addColorStop(0.82, '#dceef8'); gr.addColorStop(1, '#f4ecd8');
  g.fillStyle = gr; g.fillRect(0, 0, 64, 256);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  const dome = new THREE.Mesh(new THREE.SphereGeometry(60, 32, 16),
    new THREE.MeshBasicMaterial({ map: t, side: THREE.BackSide, fog: false }));
  scene.add(dome);
  scene.fog = new THREE.Fog(0xcfe4ef, 26, 58);
  return dome;
}
