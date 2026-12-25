
"""Componente interactivo de pintura para Streamlit."""
from typing import Optional

import streamlit.components.v1 as components


TEMPLATE = r"""
<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
  html, body { height: 100%; overflow: hidden; touch-action: none; }
  body { font-family: 'Comic Sans MS', system-ui, sans-serif; background: transparent; user-select: none; }
  .wrap { display: flex; flex-direction: column; height: 100%; }
  .stage-wrap { flex: 1; display: flex; align-items: center; justify-content: center; min-height: 0; padding: 6px; }
  .stage {
    position: relative;
    width: min(96vw, 96%);
    max-width: 640px;
    aspect-ratio: 1 / 1;
    background: white;
    border-radius: 20px;
    box-shadow: 0 6px 18px rgba(0,0,0,.1), inset 0 0 0 3px __ACCENT__;
    overflow: hidden;
  }
  #paintCanvas, #svgWrap { position: absolute; inset: 0; width: 100%; height: 100%; }
  #paintCanvas { z-index: 1; cursor: crosshair; touch-action: none; }
  #svgWrap { z-index: 2; pointer-events: none; }
  #svgWrap svg { width: 100%; height: 100%; display: block; }

  .progress-bar {
    height: 8px; background: rgba(0,0,0,.08); border-radius: 6px;
    margin: 4px 16px 0; overflow: hidden;
  }
  .progress-fill {
    height: 100%; width: 0%;
    background: linear-gradient(90deg, #ffb3c6 0%, #ff8fab 60%, #ffd43b 100%);
    transition: width .25s ease; border-radius: 6px;
  }
  .palette {
    display: flex; justify-content: center; flex-wrap: wrap;
    gap: 6px; padding: 6px 10px;
  }
  .swatch {
    width: 34px; height: 34px; border-radius: 50%;
    border: 3px solid rgba(0,0,0,.15); cursor: pointer;
    transition: transform .15s, border-color .15s;
    box-shadow: 0 2px 4px rgba(0,0,0,.15);
  }
  .swatch.active {
    border-color: #333;
    box-shadow: 0 0 0 3px rgba(255,255,255,.9), 0 0 0 5px #333;
    transform: scale(1.12);
  }
  .controls { display: flex; gap: 8px; justify-content: center; padding: 0 10px 10px; }
  button {
    padding: 7px 14px; border-radius: 20px; border: none;
    background: #ff8fab; color: white; font-weight: bold;
    font-size: 13px; cursor: pointer; font-family: inherit;
    box-shadow: 0 3px 6px rgba(255,143,171,.4);
  }
  button:active { transform: scale(.95); }
  button.ghost { background: #b8c4cc; box-shadow: 0 3px 6px rgba(184,196,204,.4); }

  .hint {
    position: absolute; bottom: 8px; left: 50%; transform: translateX(-50%);
    background: rgba(0,0,0,.65); color: white; padding: 5px 12px;
    border-radius: 14px; font-size: 12px; pointer-events: none;
    opacity: 1; transition: opacity .6s;
  }
  .hint.hidden { opacity: 0; }

  .done-msg {
    position: absolute; top: 50%; left: 50%;
    transform: translate(-50%, -50%) scale(.5);
    font-size: 44px; font-weight: bold; color: #ff5d8f;
    text-shadow: 3px 3px 0 white, -3px -3px 0 white, 3px -3px 0 white, -3px 3px 0 white;
    opacity: 0; transition: opacity .4s, transform .4s;
    pointer-events: none; z-index: 10; text-align: center; line-height: 1.2;
  }
  .done-msg.show { opacity: 1; transform: translate(-50%, -50%) scale(1); }

  .celebrate [class*="ear-l"] { animation: earWigL .45s ease-in-out 4; transform-origin: center; transform-box: fill-box; }
  .celebrate [class*="ear-r"] { animation: earWigR .45s ease-in-out 4; transform-origin: center; transform-box: fill-box; }
  .celebrate .anim-tail { animation: tailWag .5s ease-in-out 6; transform-origin: center; transform-box: fill-box; }
  .celebrate .anim-head { animation: headBounce .55s ease-in-out 4; }
  .celebrate .anim-blink { animation: blink .7s ease-in-out 2; transform-origin: center; transform-box: fill-box; }
  .celebrate .anim-legs { animation: legsJump .4s ease-in-out 4; transform-origin: center; transform-box: fill-box; }

  @keyframes headBounce { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-8px); } }
  @keyframes earWigL    { 0%,100% { transform: rotate(0); } 50% { transform: rotate(-8deg); } }
  @keyframes earWigR    { 0%,100% { transform: rotate(0); } 50% { transform: rotate(8deg); } }
  @keyframes tailWag    { 0%,100% { transform: rotate(0); } 50% { transform: rotate(12deg); } }
  @keyframes blink      { 0%,100% { transform: scaleY(1); } 50% { transform: scaleY(.1); } }
  @keyframes legsJump   { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-6px); } }
</style>
</head>
<body>
<div class="wrap">
  <div class="stage-wrap">
    <div class="stage" id="stage">
      <canvas id="paintCanvas"></canvas>
      <div id="svgWrap">__SVG__</div>
      <div class="done-msg" id="doneMsg">__DONE_MSG__</div>
      <div class="hint" id="hint">Toca y arrastra para pintar 🖌️</div>
    </div>
  </div>
  <div class="progress-bar"><div class="progress-fill" id="progressFill"></div></div>
  <div class="palette" id="palette"></div>
  <div class="controls">
    <button class="ghost" onclick="reset()">🧹 Limpiar</button>
    <button onclick="finish()">✨ Terminar</button>
  </div>
</div>
<script>
(function(){
  'use strict';
  const COLORS = ['#ff6b6b','#ffa94d','#ffd43b','#69db7c','#4dabf7','#b197fc','#f783ac','#8b5a2b','#868e96','#ffffff'];
  let currentColor = COLORS[0];
  let isPainting = false, lastPoint = null;
  let celebrated = false, celebrating = false;
  let audioCtx = null, hintHidden = false;
  const SOUND_FILE = "__SOUND__";

  const stage        = document.getElementById('stage');
  const paintCanvas  = document.getElementById('paintCanvas');
  const ctx          = paintCanvas.getContext('2d');
  const svg          = document.querySelector('#svgWrap svg');
  const paletteEl    = document.getElementById('palette');
  const progressFill = document.getElementById('progressFill');
  const doneMsg      = document.getElementById('doneMsg');
  const hintEl       = document.getElementById('hint');

  const coverCanvas = document.createElement('canvas');
  coverCanvas.width = 100; coverCanvas.height = 100;
  const coverCtx = coverCanvas.getContext('2d', { willReadFrequently: true });

  const testCanvas = document.createElement('canvas');
  const testCtx = testCanvas.getContext('2d');

  COLORS.forEach((c, i) => {
    const sw = document.createElement('div');
    sw.className = 'swatch' + (i === 0 ? ' active' : '');
    sw.style.background = c;
    sw.addEventListener('click', () => {
      document.querySelectorAll('.swatch').forEach(s => s.classList.remove('active'));
      sw.classList.add('active');
      currentColor = c;
    });
    paletteEl.appendChild(sw);
  });

  const zones = [];
  function collectZones() {
    svg.querySelectorAll('.colorable').forEach(el => {
      let path2d;
      if (el.tagName === 'path') {
        path2d = new Path2D(el.getAttribute('d'));
      } else if (el.tagName === 'ellipse') {
        path2d = new Path2D();
        path2d.ellipse(
          parseFloat(el.getAttribute('cx')),
          parseFloat(el.getAttribute('cy')),
          parseFloat(el.getAttribute('rx')),
          parseFloat(el.getAttribute('ry')),
          0, 0, Math.PI * 2
        );
      } else if (el.tagName === 'circle') {
        path2d = new Path2D();
        path2d.arc(
          parseFloat(el.getAttribute('cx')),
          parseFloat(el.getAttribute('cy')),
          parseFloat(el.getAttribute('r')),
          0, 0, Math.PI * 2
        );
      }
      if (path2d) {
        zones.push({
          id: el.getAttribute('data-zone') || 'z',
          el, path: path2d,
          gridPoints: [], filled: 0, complete: false, exclusions: []
        });
      }
    });
  }

  function bboxOverlap(a, b) {
    return !(a.x + a.width < b.x || b.x + b.width < a.x ||
             a.y + a.height < b.y || b.y + b.height < a.y);
  }

  function buildExclusions() {
    zones.forEach(z => { z.bbox = z.el.getBBox(); });
    zones.forEach((zone) => {
      const higher = zones.filter(
        h => h !== zone && h.bbox && bboxOverlap(zone.bbox, h.bbox) &&
             zones.indexOf(h) > zones.indexOf(zone)
      );
      zone.exclusions = higher.map(h => {
        const p = new Path2D();
        p.rect(-1000, -1000, 3000, 3000);
        p.addPath(h.path);
        return p;
      });
    });
  }

  function buildGrid() {
    zones.forEach(zone => {
      zone.gridPoints = [];
      for (let x = 10; x < 800; x += 20) {
        for (let y = 10; y < 800; y += 20) {
          if (testCtx.isPointInPath(zone.path, x, y)) {
            zone.gridPoints.push({ x, y });
          }
        }
      }
    });
  }

  function setupCanvas() {
    const rect = stage.getBoundingClientRect();
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    paintCanvas.width  = Math.round(rect.width  * dpr);
    paintCanvas.height = Math.round(rect.height * dpr);
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.scale(paintCanvas.width / 800, paintCanvas.height / 800);
  }

  function findZone(vx, vy) {
    for (const zone of zones) {
      if (testCtx.isPointInPath(zone.path, vx, vy)) return zone;
    }
    return null;
  }

  function paintBrush(vx, vy, zone) {
    const radius = 26;
    ctx.save();
    ctx.clip(zone.path);
    for (const ep of zone.exclusions) ctx.clip(ep, 'evenodd');
    const grad = ctx.createRadialGradient(vx, vy, 0, vx, vy, radius);
    grad.addColorStop(0,    currentColor);
    grad.addColorStop(0.65, currentColor);
    grad.addColorStop(1,    currentColor + '00');
    ctx.fillStyle = grad;
    ctx.beginPath();
    ctx.arc(vx, vy, radius, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();

    coverCtx.fillStyle = '#000';
    coverCtx.beginPath();
    coverCtx.arc(vx / 8, vy / 8, radius / 8, 0, Math.PI * 2);
    coverCtx.fill();
  }

  let progressRaf = null;
  function scheduleProgress() {
    if (progressRaf) return;
    progressRaf = requestAnimationFrame(() => {
      progressRaf = null;
      updateProgress();
    });
  }

  function updateProgress() {
    const data = coverCtx.getImageData(0, 0, 100, 100).data;
    let total = 0, count = 0, allFilled = true;
    zones.forEach(zone => {
      if (!zone.gridPoints.length) return;
      let filled = 0;
      for (const pt of zone.gridPoints) {
        const idx = ((pt.y / 8 | 0) * 100 + (pt.x / 8 | 0)) * 4;
        if (data[idx + 3] > 100) filled++;
      }
      zone.filled = filled / zone.gridPoints.length;
      if (zone.filled >= 0.85) zone.complete = true;
      total += zone.filled; count++;
      if (zone.filled < 0.5) allFilled = false;
    });
    const avg = count ? total / count : 0;
    progressFill.style.width = (avg * 100).toFixed(1) + '%';
    if (!celebrated && (avg >= 0.92 || allFilled)) {
      celebrated = true;
      celebrate();
    }
  }

  function ensureAudio() {
    if (!audioCtx) {
      const AC = window.AudioContext || window.webkitAudioContext;
      if (AC) audioCtx = new AC();
    }
    if (audioCtx && audioCtx.state === 'suspended') audioCtx.resume();
  }

  function playSound() {
    if (SOUND_FILE && SOUND_FILE !== 'None') {
      const a = new Audio(SOUND_FILE);
      a.play().catch(() => synthChime());
    } else {
      synthChime();
    }
  }

  function synthChime() {
    ensureAudio();
    if (!audioCtx) return;
    const now = audioCtx.currentTime;
    [523.25, 659.25, 783.99, 1046.5].forEach((freq, i) => {
      const osc = audioCtx.createOscillator();
      const gain = audioCtx.createGain();
      osc.type = 'sine';
      osc.frequency.value = freq;
      gain.gain.setValueAtTime(0, now + i * 0.12);
      gain.gain.linearRampToValueAtTime(0.18, now + i * 0.12 + 0.03);
      gain.gain.exponentialRampToValueAtTime(0.001, now + i * 0.12 + 0.4);
      osc.connect(gain); gain.connect(audioCtx.destination);
      osc.start(now + i * 0.12); osc.stop(now + i * 0.12 + 0.45);
    });
  }

  function celebrate() {
    if (celebrating) return;
    celebrating = true;
    doneMsg.classList.add('show');
    svg.classList.add('celebrate');
    playSound();
    setTimeout(() => {
      svg.classList.remove('celebrate');
      doneMsg.classList.remove('show');
      celebrating = false;
    }, 4200);
  }

  function getViewBoxCoords(e) {
    const rect = paintCanvas.getBoundingClientRect();
    return {
      x: (e.clientX - rect.left) / rect.width  * 800,
      y: (e.clientY - rect.top)  / rect.height * 800,
    };
  }

  function hideHint() {
    if (!hintHidden) { hintHidden = true; hintEl.classList.add('hidden'); }
  }

  function onDown(e) {
    if (celebrating) return;
    e.preventDefault();
    ensureAudio(); hideHint();
    isPainting = true;
    const { x, y } = getViewBoxCoords(e);
    lastPoint = { x, y };
    const zone = findZone(x, y);
    if (zone) { paintBrush(x, y, zone); scheduleProgress(); }
    paintCanvas.setPointerCapture?.(e.pointerId);
  }

  function onMove(e) {
    if (!isPainting || celebrating) return;
    e.preventDefault();
    const { x, y } = getViewBoxCoords(e);
    const zone = findZone(x, y);
    if (zone && lastPoint) {
      const insideLast = testCtx.isPointInPath(zone.path, lastPoint.x, lastPoint.y);
      if (insideLast) {
        const dx = x - lastPoint.x, dy = y - lastPoint.y;
        const dist = Math.hypot(dx, dy);
        const steps = Math.max(1, Math.ceil(dist / 8));
        for (let i = 1; i <= steps; i++) {
          const t = i / steps;
          const px = lastPoint.x + dx * t;
          const py = lastPoint.y + dy * t;
          if (testCtx.isPointInPath(zone.path, px, py)) paintBrush(px, py, zone);
        }
      } else {
        paintBrush(x, y, zone);
      }
      scheduleProgress();
    }
    lastPoint = { x, y };
  }

  function onUp() { isPainting = false; lastPoint = null; }

  paintCanvas.addEventListener('pointerdown', onDown, { passive: false });
  paintCanvas.addEventListener('pointermove', onMove, { passive: false });
  paintCanvas.addEventListener('pointerup', onUp);
  paintCanvas.addEventListener('pointercancel', onUp);
  paintCanvas.addEventListener('pointerleave', onUp);

  window.reset = function() {
    ctx.save();
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.clearRect(0, 0, paintCanvas.width, paintCanvas.height);
    ctx.restore();
    coverCtx.clearRect(0, 0, 100, 100);
    zones.forEach(z => { z.filled = 0; z.complete = false; });
    progressFill.style.width = '0%';
    svg.classList.remove('celebrate');
    doneMsg.classList.remove('show');
    celebrated = false; celebrating = false;
  };

  window.finish = function() {
    coverCtx.fillStyle = '#000';
    zones.forEach(zone => {
      for (const pt of zone.gridPoints) {
        coverCtx.beginPath();
        coverCtx.arc(pt.x / 8, pt.y / 8, 3, 0, Math.PI * 2);
        coverCtx.fill();
      }
    });
    zones.forEach(zone => {
      ctx.save();
      ctx.clip(zone.path);
      for (const ep of zone.exclusions) ctx.clip(ep, 'evenodd');
      ctx.fillStyle = currentColor;
      ctx.fillRect(0, 0, 800, 800);
      ctx.restore();
    });
    updateProgress();
  };

  function init() {
    collectZones();
    buildExclusions();
    buildGrid();
    setupCanvas();
    updateProgress();
  }

  let resizeTimer = null;
  window.addEventListener('resize', () => {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(() => setupCanvas(), 200);
  });

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
</script>
</body>
</html>
"""


def render_painting(
    svg_content: str,
    accent: str = "#ffd8a8",
    sound_file: Optional[str] = None,
    done_msg: str = "¡Muy bien! ⭐",
    height: int = 720,
    key: str = "canvas",
):
    """Renderiza el componente interactivo de pintura."""
    html = (TEMPLATE
            .replace("__SVG__", svg_content)
            .replace("__ACCENT__", accent)
            .replace("__DONE_MSG__", done_msg)
            .replace("__SOUND__", str(sound_file) if sound_file else "None"))
    components.html(html, height=height, scrolling=False)
