import puppeteer from 'puppeteer';
import fs from 'fs';
import path from 'path';
import { execFileSync } from 'child_process';
import { fileURLToPath } from 'url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const outDir = path.join(root, 'out'), frames = path.join(outDir, 'frames');
fs.mkdirSync(frames, { recursive: true });

// Gerbang checker kit sebelum render penuh (render dilarang bila hard gagal)
execFileSync('node', [path.join(root, 'src', 'check.mjs')], { stdio: 'inherit' });

// Aset biner disimpan base64 di repo, di-decode saat render
for (const f of fs.readdirSync(path.join(root, 'assets'))) {
  if (f.endsWith('.png.b64'))
    fs.writeFileSync(path.join(root, 'assets', f.slice(0, -4)),
      Buffer.from(fs.readFileSync(path.join(root, 'assets', f), 'utf8'), 'base64'));
}
fs.writeFileSync(path.join(outDir, 'vo.mp3'),
  Buffer.from(fs.readFileSync(path.join(root, 'public', 'vo.mp3.b64'), 'utf8'), 'base64'));
execFileSync('python3', [path.join(root, 'src', 'buat-sfx.py')], { stdio: 'inherit' });

const browser = await puppeteer.launch({
  headless: true,
  args: ['--no-sandbox', '--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--allow-file-access-from-files'],
});
const page = await browser.newPage();
await page.setViewport({ width: 720, height: 1280 });
page.on('pageerror', e => console.log('ERR', e.message));
await page.goto('file://' + path.join(root, 'src', 'scene.html'), { waitUntil: 'load', timeout: 60000 });
await page.waitForFunction(() => window.__ready === true, { timeout: 60000 });

// Mode stills verifikasi murah (pipeline): node src/render.mjs stills 1.0,3.0,...
const FPS = 30, DUR = 16;
if (process.argv[2] === 'stills') {
  for (const t of process.argv[3].split(',').map(Number)) {
    await page.evaluate(tt => window.renderAt(tt), t);
    await page.screenshot({ path: path.join(outDir, `still-${t.toFixed(1)}.jpg`), type: 'jpeg', quality: 90 });
    console.log('still', t);
  }
  await browser.close(); process.exit(0);
}

const N = FPS * DUR, t0 = Date.now();
for (let f = 0; f < N; f++) {
  await page.evaluate(tt => window.renderAt(tt), f / FPS);
  await page.screenshot({ path: path.join(frames, `f${String(f).padStart(4, '0')}.jpg`), type: 'jpeg', quality: 90 });
  if (f % 60 === 0) console.log('frame', f);
}
await browser.close();
console.log('Render frame (detik):', ((Date.now() - t0) / 1000).toFixed(1));

execFileSync('ffmpeg', [
  '-y', '-framerate', '30', '-i', path.join(frames, 'f%04d.jpg'),
  '-i', path.join(outDir, 'vo.mp3'),
  '-i', path.join(outDir, 'sfx.wav'),
  '-filter_complex',
  '[0:v]scale=1080:1920:flags=lanczos,fps=30[v];' +
  '[1:a]adelay=1000|1000,apad[vo];[2:a]volume=0.5[sfx];' +
  '[vo][sfx]amix=inputs=2:duration=longest,loudnorm=I=-14:TP=-1.5:LRA=11[a]',
  '-map', '[v]', '-map', '[a]', '-t', '16',
  '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-r', '30',
  '-c:a', 'aac', '-b:a', '160k',
  path.join(outDir, 'built-it-hawsi.mp4'),
], { stdio: 'inherit' });
console.log('Selesai:', path.join(outDir, 'built-it-hawsi.mp4'));
