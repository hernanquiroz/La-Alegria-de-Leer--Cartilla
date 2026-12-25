"""Componente de planas: escritura táctil + impresión física."""
import streamlit.components.v1 as components


WRITING_TEMPLATE = r"""
<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<link href="https://fonts.googleapis.com/css2?family=Patrick+Hand&display=swap" rel="stylesheet">
<style>
  * { margin:0; padding:0; box-sizing:border-box; -webkit-tap-highlight-color:transparent; }
  html, body { height:100%; overflow:hidden; touch-action:none; }
  body { font-family: 'Patrick Hand', 'Comic Sans MS', cursive; background: transparent; user-select:none; }

  .wrap { display:flex; flex-direction:column; height:100%; }
  .sheet {
    flex:1; padding:10px; background: white; border-radius: 14px;
    margin: 4px; box-shadow: 0 4px 14px rgba(0,0,0,.08);
    position: relative; overflow: hidden;
    border: 3px solid #ffe8cc;
  }
  .sheet-inner { position: relative; width: 100%; height: 100%; }
  svg.plana-bg { position: absolute; inset:0; width:100%; height:100%; }
  canvas {
    position: absolute; inset:0; width:100%; height:100%;
    cursor: crosshair; touch-action: none;
  }
  .controls { display:flex; gap:8px; justify-content:center; padding:8px; flex-wrap: wrap; }
  button {
    padding:8px 16px; border-radius:22px; border:none;
    background:#4dabf7; color: white; font-weight:bold; font-size:13px;
    cursor:pointer; font-family:inherit;
    box-shadow: 0 3px 6px rgba(77,171,247,.4);
  }
  button:active { transform: scale(.95); }
  button.ghost { background:#adb5bd; box-shadow: 0 3px 6px rgba(173,181,189,.4); }
  button.print { background:#69db7c; box-shadow: 0 3px 6px rgba(105,219,124,.4); }

  .hint {
    position:absolute; bottom:10px; left:50%; transform:translateX(-50%);
    background:rgba(0,0,0,.65); color:white; padding:6px 14px;
    border-radius:14px; font-size:13px; pointer-events:none;
    transition: opacity .6s;
  }
  .hint.hidden { opacity:0; }
</style>
</head>
<body>
<div class="wrap">
  <div class="sheet">
    <div class="sheet-inner">
      <svg class="plana-bg" id="planaBg" viewBox="0 0 800 600" xmlns="http://www.w3.org/2000/svg">
        __PLANA_CONTENT__
      </svg>
      <canvas id="writeCanvas"></canvas>
    </div>
    <div class="hint" id="hint">✏️ Escribe con el dedo o lápiz</div>
  </div>
  <div class="controls">
    <button class="ghost" onclick="clearAll()">🧹 Limpiar</button>
    <button class="print" onclick="doPrint()">🖨️ Imprimir</button>
    <button onclick="downloadPng()">💾 Guardar PNG</button>
  </div>
</div>
<script>
(function(){
  'use strict';
  const canvas = document.getElementById('writeCanvas');
  const ctx = canvas.getContext('2d');
  const LESSON_KEY = "__LESSON_KEY__";
  const hintEl = document.getElementById('hint');
  let drawing = false, lastPoint = null, hintHidden = false;

  function setupCanvas() {
    const rect = canvas.getBoundingClientRect();
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = Math.round(rect.width * dpr);
    canvas.height = Math.round(rect.height * dpr);
    ctx.setTransform(1,0,0,1,0,0);
    ctx.scale(canvas.width / 800, canvas.height / 600);
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
    ctx.strokeStyle = '#2a2a2a';
    ctx.lineWidth = 7;
  }

  function getCoords(e) {
    const rect = canvas.getBoundingClientRect();
    return {
      x: (e.clientX - rect.left) / rect.width * 800,
      y: (e.clientY - rect.top) / rect.height * 600,
    };
  }

  function hideHint() {
    if (!hintHidden) { hintHidden = true; hintEl.classList.add('hidden'); }
  }

  function start(e) {
    e.preventDefault();
    hideHint();
    drawing = true;
    lastPoint = getCoords(e);
    ctx.beginPath();
    ctx.arc(lastPoint.x, lastPoint.y, 3.5, 0, Math.PI * 2);
    ctx.fillStyle = '#2a2a2a';
    ctx.fill();
    canvas.setPointerCapture?.(e.pointerId);
  }

  function move(e) {
    if (!drawing) return;
    e.preventDefault();
    const p = getCoords(e);
    ctx.beginPath();
    ctx.moveTo(lastPoint.x, lastPoint.y);
    ctx.lineTo(p.x, p.y);
    ctx.stroke();
    lastPoint = p;
  }

  function end() {
    if (drawing) { drawing = false; lastPoint = null; save(); }
  }

  canvas.addEventListener('pointerdown', start, {passive:false});
  canvas.addEventListener('pointermove', move, {passive:false});
  canvas.addEventListener('pointerup', end);
  canvas.addEventListener('pointercancel', end);
  canvas.addEventListener('pointerleave', end);

  function save() {
    try {
      localStorage.setItem('write_' + LESSON_KEY, canvas.toDataURL('image/png'));
    } catch(e) {}
  }

  function load() {
    try {
      const saved = localStorage.getItem('write_' + LESSON_KEY);
      if (!saved) return;
      const img = new Image();
      img.onload = () => {
        ctx.save();
        ctx.setTransform(1,0,0,1,0,0);
        ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
        ctx.restore();
      };
      img.src = saved;
    } catch(e) {}
  }

  window.clearAll = function() {
    ctx.save();
    ctx.setTransform(1,0,0,1,0,0);
    ctx.clearRect(0,0,canvas.width,canvas.height);
    ctx.restore();
    try { localStorage.removeItem('write_' + LESSON_KEY); } catch(e) {}
  };

  function buildComposite() {
    return new Promise(resolve => {
      const out = document.createElement('canvas');
      out.width = 1600; out.height = 1200;
      const octx = out.getContext('2d');
      octx.fillStyle = 'white';
      octx.fillRect(0, 0, 1600, 1200);

      const svg = document.getElementById('planaBg');
      const serializer = new XMLSerializer();
      const svgStr = serializer.serializeToString(svg);
      const blob = new Blob([svgStr], {type: 'image/svg+xml;charset=utf-8'});
      const url = URL.createObjectURL(blob);
      const img = new Image();
      img.onload = () => {
        octx.drawImage(img, 0, 0, 1600, 1200);
        octx.drawImage(canvas, 0, 0, 1600, 1200);
        URL.revokeObjectURL(url);
        resolve(out);
      };
      img.onerror = () => resolve(out);
      img.src = url;
    });
  }

  window.doPrint = async function() {
    const composite = await buildComposite();
    const dataUrl = composite.toDataURL('image/png');
    const win = window.open('', '_blank');
    win.document.write(`
      <!DOCTYPE html>
      <html><head><title>Plana - ${LESSON_KEY}</title>
      <style>
        @page { size: landscape; margin: 10mm; }
        body { margin: 0; padding: 0; display: flex; align-items: center; justify-content: center; min-height: 100vh; }
        img { max-width: 100%; max-height: 100vh; }
      </style></head>
      <body><img src="${dataUrl}"/></body></html>
    `);
    win.document.close();
    win.focus();
    setTimeout(() => win.print(), 400);
  };

  window.downloadPng = async function() {
    const composite = await buildComposite();
    const link = document.createElement('a');
    link.download = 'plana_' + LESSON_KEY + '.png';
    link.href = composite.toDataURL('image/png');
    link.click();
  };

  function init() {
    setupCanvas();
    load();
  }

  let resizeTimer = null;
  window.addEventListener('resize', () => {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(() => {
      const saved = canvas.toDataURL('image/png');
      setupCanvas();
      const img = new Image();
      img.onload = () => {
        ctx.save();
        ctx.setTransform(1,0,0,1,0,0);
        ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
        ctx.restore();
      };
      img.src = saved;
    }, 200);
  });

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
</script>
</body>
</html>
"""


def build_plana_svg(rows, letter_color="#2a2a2a", trace_color="#c8c8c8"):
    """Construye el fondo SVG de la plana: líneas guía + modelo + letras punteadas."""
    if not rows:
        return ""
    n = min(len(rows), 4)
    row_h = 600 / n
    parts = []

    for i, row_text in enumerate(rows[:n]):
        y_top = i * row_h + 6
        y_mid = i * row_h + row_h * 0.55
        y_bot = i * row_h + row_h * 0.9

        parts.append(
            f'<line x1="20" y1="{y_top:.1f}" x2="780" y2="{y_top:.1f}" '
            f'stroke="#b0b0b0" stroke-width="1.5"/>'
        )
        parts.append(
            f'<line x1="20" y1="{y_mid:.1f}" x2="780" y2="{y_mid:.1f}" '
            f'stroke="#b0b0b0" stroke-width="1.5" stroke-dasharray="6 5"/>'
        )
        parts.append(
            f'<line x1="20" y1="{y_bot:.1f}" x2="780" y2="{y_bot:.1f}" '
            f'stroke="#b0b0b0" stroke-width="1.5"/>'
        )

        font_size = row_h * 0.55
        baseline_y = y_bot - 5
        text_len = len(row_text)
        slot_w = font_size * (text_len * 0.65 + 0.8)

        parts.append(
            f'<text x="55" y="{baseline_y:.1f}" font-size="{font_size:.1f}" '
            f'fill="{letter_color}" font-family="Patrick Hand, Comic Sans MS, cursive" '
            f'font-weight="bold">{row_text}</text>'
        )

        x = 55 + slot_w
        while x + slot_w * 0.7 < 780:
            parts.append(
                f'<text x="{x:.1f}" y="{baseline_y:.1f}" font-size="{font_size:.1f}" '
                f'fill="{trace_color}" font-family="Patrick Hand, Comic Sans MS, cursive" '
                f'font-weight="bold">{row_text}</text>'
            )
            x += slot_w

    return "".join(parts)


def render_writing(rows, lesson_key="lesson", height=640):
    """Renderiza el componente de planas táctiles + imprimibles."""
    svg_content = build_plana_svg(rows)
    html = (WRITING_TEMPLATE
            .replace("__PLANA_CONTENT__", svg_content)
            .replace("__LESSON_KEY__", lesson_key))
    components.html(html, height=height, scrolling=False)
