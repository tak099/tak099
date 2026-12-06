// Renders a scene.html to a silent vertical MP4 (1080x1920, 30 fps).
// Usage: node render.js <scene.html> <theme: light|dark|pop> <out.mp4>
const path = require('path');
const { chromium } = require('playwright');
const { spawn } = require('child_process');

(async () => {
  const [scene, theme = 'dark', out = 'out.mp4'] = process.argv.slice(2);
  if (!scene) { console.error('Usage: node render.js <scene.html> <theme> <out.mp4>'); process.exit(1); }
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  await page.goto('file://' + path.resolve(scene) + '#' + theme);
  await page.waitForTimeout(300);
  const duration = await page.evaluate(() => window.DURATION);
  if (errors.length || !duration) { console.error('Scene failed to load:', errors); process.exit(1); }

  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', '30', '-i', '-',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out]);
  const frames = Math.round(duration * 30);
  for (let i = 0; i < frames; i++) {
    await page.evaluate(t => window.render(t), i / 30);
    const buf = await page.screenshot({ type: 'jpeg', quality: 92 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await browser.close();
  console.log(`Rendered ${frames} frames (${duration}s) to ${out}`);
})();
