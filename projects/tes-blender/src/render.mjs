import fs from 'fs';
import path from 'path';
import { execFileSync } from 'child_process';
import { fileURLToPath } from 'url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const sh = (cmd, args) => execFileSync(cmd, args, { stdio: 'inherit' });

// Dependensi Blender headless di runner Ubuntu
sh('sudo', ['apt-get', 'update', '-qq']);
sh('sudo', ['apt-get', 'install', '-y', '-qq',
  'libx11-6', 'libxi6', 'libxxf86vm1', 'libxfixes3', 'libxrender1',
  'libgl1', 'libegl1', 'libsm6', 'libxkbcommon0', 'xz-utils']);

// Unduh Blender portable LTS
const tar = path.join(root, 'blender.tar.xz');
sh('curl', ['-L', '-o', tar,
  'https://download.blender.org/release/Blender4.2/blender-4.2.3-linux-x64.tar.xz']);
sh('tar', ['-xf', tar, '-C', root]);
const blender = path.join(root, 'blender-4.2.3-linux-x64', 'blender');
sh(blender, ['--version']);

// Render adegan 5 detik
fs.mkdirSync(path.join(root, 'out', 'frames'), { recursive: true });
const t0 = Date.now();
sh(blender, ['-b', '--python', path.join(root, 'src', 'scene.py')]);
console.log('Waktu render Blender (detik):', ((Date.now() - t0) / 1000).toFixed(1));

// Rakit MP4 1080x1920 + watermark + subtitle + nada latar lembut
const font = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf';
sh('ffmpeg', ['-y', '-framerate', '30',
  '-i', path.join(root, 'out', 'frames', 'f%04d.png'),
  '-f', 'lavfi', '-i', 'sine=frequency=220:duration=5',
  '-filter_complex',
  '[0:v]scale=1080:1920:flags=lanczos,' +
  `drawtext=fontfile=${font}:text='@hai.hawsi':fontsize=34:fontcolor=white:borderw=2:bordercolor=black@0.5:x=(w-text_w)/2:y=54,` +
  `drawtext=fontfile=${font}:text='Tes Blender di GitHub Actions':fontsize=44:fontcolor=white:borderw=3:bordercolor=black@0.6:x=(w-text_w)/2:y=h-220[v];` +
  '[1:a]volume=0.04,loudnorm=I=-14:TP=-1.5:LRA=11[a]',
  '-map', '[v]', '-map', '[a]', '-t', '5',
  '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-r', '30',
  '-c:a', 'aac', '-b:a', '128k',
  path.join(root, 'out', 'tes-blender.mp4')]);
console.log('Selesai:', path.join(root, 'out', 'tes-blender.mp4'));
