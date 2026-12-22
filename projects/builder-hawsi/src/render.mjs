import fs from 'fs';
import path from 'path';
import { execFileSync } from 'child_process';
import { fileURLToPath } from 'url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const sh = (cmd, args) => execFileSync(cmd, args, { stdio: 'inherit' });
fs.mkdirSync(path.join(root, 'out', 'frames'), { recursive: true });

// Voiceover lama dipakai ulang (base64), tanpa API/token baru.
const voB64 = fs.readFileSync(path.join(root, 'public', 'vo.mp3.b64'), 'utf8');
fs.writeFileSync(path.join(root, 'out', 'vo.mp3'), Buffer.from(voB64, 'base64'));

// Pillow untuk renderer sprite; gratis.
try { sh('python3', ['-c', 'import PIL']); }
catch { sh('python3', ['-m', 'pip', 'install', '--quiet', 'pillow']); }
sh('python3', [path.join(root, 'src', 'scene.py')]);

// Rakit 10 detik: upscale 1080x1920, VO dipercepat ringan 1.18x lalu fade,
// SFX nada lembut di bawahnya, loudnorm -14 LUFS.
sh('ffmpeg', ['-y', '-framerate', '30',
  '-i', path.join(root, 'out', 'frames', 'f%04d.jpg'),
  '-i', path.join(root, 'out', 'vo.mp3'),
  '-f', 'lavfi', '-i', 'sine=frequency=196:duration=10',
  '-filter_complex',
  '[0:v]scale=1080:1920:flags=lanczos,fps=30[v];' +
  '[1:a]atempo=1.18,adelay=250|250,apad,afade=t=out:st=9.2:d=0.8[vo];' +
  '[2:a]volume=0.025[sfx];' +
  '[vo][sfx]amix=inputs=2:duration=longest,loudnorm=I=-14:TP=-1.5:LRA=11[a]',
  '-map', '[v]', '-map', '[a]', '-t', '10',
  '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-r', '30',
  '-c:a', 'aac', '-b:a', '160k',
  path.join(root, 'out', 'builder-hawsi.mp4')]);
console.log('Selesai:', path.join(root, 'out', 'builder-hawsi.mp4'));
