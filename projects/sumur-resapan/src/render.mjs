import puppeteer from 'puppeteer';
import fs from 'fs';
import path from 'path';
import { execFileSync } from 'child_process';
import { fileURLToPath } from 'url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const frames = path.join(root, 'out', 'frames');
fs.mkdirSync(frames, { recursive: true });

// Voiceover disimpan base64 agar repositori tetap teks.
const voB64 = fs.readFileSync(path.join(root, 'public', 'vo.mp3.b64'), 'utf8');
fs.writeFileSync(path.join(root, 'out', 'vo.mp3'), Buffer.from(voB64, 'base64'));

// SFX sintetis dibuat ulang tiap render, deterministik.
execFileSync('python3', [path.join(root, 'src', 'buat-sfx.py')], { stdio: 'inherit' });
fs.renameSync(path.join(root, 'src', 'sfx.wav'), path.join(root, 'out', 'sfx.wav'));

const browser = await puppeteer.launch({
  headless: true,
  args: ['--no-sandbox', '--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--allow-file-access-from-files'],
});
const page = await browser.newPage();
await page.setViewport({ width: 720, height: 1280 });
page.on('pageerror', (e) => console.log('ERR', e.message));
await page.goto('file://' + path.join(root, 'src', 'scene.html'), { waitUntil: 'load', timeout: 60000 });
await page.waitForFunction(() => window.__ready === true, { timeout: 60000 });

const FPS = 30, DUR = 16, N = FPS * DUR;
for (let f = 0; f < N; f++) {
  await page.evaluate((t) => window.renderAt(t), f / FPS);
  await page.screenshot({ path: path.join(frames, `f${String(f).padStart(4, '0')}.jpg`), type: 'jpeg', quality: 88 });
  if (f % 60 === 0) console.log('frame', f);
}
await browser.close();

// Rakit: frame 720x1280 di-upscale ke 1080x1920, VO mulai detik 1,
// SFX di bawah VO, loudnorm -14 LUFS.
execFileSync('ffmpeg', [
  '-y', '-framerate', '30', '-i', path.join(frames, 'f%04d.jpg'),
  '-i', path.join(root, 'out', 'vo.mp3'),
  '-i', path.join(root, 'out', 'sfx.wav'),
  '-filter_complex',
  '[0:v]scale=1080:1920:flags=lanczos,fps=30[v];' +
  '[1:a]adelay=1000|1000,apad[vo];' +
  '[2:a]volume=0.5[sfx];' +
  '[vo][sfx]amix=inputs=2:duration=longest,loudnorm=I=-14:TP=-1.5:LRA=11[a]',
  '-map', '[v]', '-map', '[a]', '-t', '16',
  '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-r', '30',
  '-c:a', 'aac', '-b:a', '160k',
  path.join(root, 'out', 'sumur-resapan.mp4'),
], { stdio: 'inherit' });
console.log('Selesai:', path.join(root, 'out', 'sumur-resapan.mp4'));
