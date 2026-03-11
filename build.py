import base64, os

SOUNDS_DIR = "sounds"
NOTES = [
    'C4','Db4','D4','Eb4','E4','F4','Gb4','G4','Ab4','A4','Bb4','B4',
    'C5','Db5','D5','Eb5','E5','F5','Gb5','G5','Ab5','A5','Bb5','B5'
]

# Encode all samples
samples = {}
for n in NOTES:
    path = os.path.join(SOUNDS_DIR, f"{n}.mp3")
    with open(path, "rb") as f:
        samples[n] = base64.b64encode(f.read()).decode("ascii")

# Build JS object lines
samples_lines = []
for n in NOTES:
    samples_lines.append(f'      "{n}": "{samples[n]}"')
samples_js = ",\n".join(samples_lines)

HTML = r'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Piano Virtual</title>
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }

    body {
      background: #1a1a2e;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      min-height: 100vh;
      font-family: "Segoe UI", system-ui, sans-serif;
      color: #e0e0e0;
      user-select: none;
      -webkit-user-select: none;
    }

    h1 {
      font-size: 2rem;
      margin-bottom: 0.5rem;
      color: #e0e0e0;
      font-weight: 300;
      letter-spacing: 0.3em;
      text-transform: uppercase;
    }

    .hint {
      font-size: 0.85rem;
      color: #888;
      margin-bottom: 2rem;
    }

    .piano {
      display: flex;
      position: relative;
      border-radius: 0 0 8px 8px;
      box-shadow: 0 8px 40px rgba(0,0,0,0.5);
      overflow: visible;
    }

    .key {
      position: relative;
      cursor: pointer;
      display: flex;
      align-items: flex-end;
      justify-content: center;
      padding-bottom: 12px;
      transition: background 0.05s;
    }

    .key .label {
      font-size: 0.7rem;
      font-weight: 600;
      pointer-events: none;
      opacity: 0.5;
    }

    .white {
      width: 56px;
      height: 220px;
      background: linear-gradient(to bottom, #f8f8f8, #fff);
      border: 1px solid #ccc;
      border-top: none;
      z-index: 1;
    }

    .white:not(:last-child) {
      border-right: none;
    }

    .white .label { color: #999; }

    .white.active {
      background: linear-gradient(to bottom, #ddd, #c8c8c8);
    }

    .black {
      width: 36px;
      height: 140px;
      background: linear-gradient(to bottom, #333, #111);
      border: 1px solid #000;
      border-top: none;
      position: absolute;
      z-index: 2;
      border-radius: 0 0 4px 4px;
      box-shadow: 0 4px 6px rgba(0,0,0,0.4);
    }

    .black .label { color: #666; font-size: 0.65rem; }

    .black.active {
      background: linear-gradient(to bottom, #555, #333);
      box-shadow: 0 2px 3px rgba(0,0,0,0.4);
    }

    @media (max-width: 850px) {
      .white { width: 44px; height: 180px; }
      .black { width: 28px; height: 110px; }
      .key .label { font-size: 0.55rem; }
      h1 { font-size: 1.4rem; }
    }

    @media (max-width: 650px) {
      .white { width: 34px; height: 150px; }
      .black { width: 22px; height: 90px; }
      .key .label { font-size: 0.5rem; }
      h1 { font-size: 1.1rem; }
      .hint { font-size: 0.75rem; }
    }
  </style>
</head>
<body>
  <h1>Piano Virtual</h1>
  <p class="hint">Use o teclado ou clique nas teclas</p>
  <div class="piano" id="piano"></div>

  <script>
    // --- Embedded Samples (Base64) ---
    const SAMPLES_B64 = {
__SAMPLES__
    };

    // --- Configuration ---
    const NOTES_CONFIG = [
      { note: "C4",  type: "white", key: "z" },
      { note: "Db4", type: "black", key: "s", blackIndex: 0 },
      { note: "D4",  type: "white", key: "x" },
      { note: "Eb4", type: "black", key: "d", blackIndex: 1 },
      { note: "E4",  type: "white", key: "c" },
      { note: "F4",  type: "white", key: "v" },
      { note: "Gb4", type: "black", key: "g", blackIndex: 3 },
      { note: "G4",  type: "white", key: "b" },
      { note: "Ab4", type: "black", key: "h", blackIndex: 4 },
      { note: "A4",  type: "white", key: "n" },
      { note: "Bb4", type: "black", key: "j", blackIndex: 5 },
      { note: "B4",  type: "white", key: "m" },
      { note: "C5",  type: "white", key: "q" },
      { note: "Db5", type: "black", key: "2", blackIndex: 7 },
      { note: "D5",  type: "white", key: "w" },
      { note: "Eb5", type: "black", key: "3", blackIndex: 8 },
      { note: "E5",  type: "white", key: "e" },
      { note: "F5",  type: "white", key: "r" },
      { note: "Gb5", type: "black", key: "5", blackIndex: 10 },
      { note: "G5",  type: "white", key: "t" },
      { note: "Ab5", type: "black", key: "6", blackIndex: 11 },
      { note: "A5",  type: "white", key: "y" },
      { note: "Bb5", type: "black", key: "7", blackIndex: 12 },
      { note: "B5",  type: "white", key: "u" },
    ];

    // --- Audio Engine ---
    let audioCtx = null;
    const buffers = {};

    function getAudioContext() {
      if (!audioCtx) {
        audioCtx = new (window.AudioContext || window.webkitAudioContext)();
      }
      if (audioCtx.state === "suspended") audioCtx.resume();
      return audioCtx;
    }

    function b64ToArrayBuffer(b64) {
      const binary = atob(b64);
      const len = binary.length;
      const bytes = new Uint8Array(len);
      for (let i = 0; i < len; i++) bytes[i] = binary.charCodeAt(i);
      return bytes.buffer;
    }

    async function loadAllSamples() {
      const ctx = getAudioContext();
      const promises = Object.entries(SAMPLES_B64).map(async ([note, b64]) => {
        const ab = b64ToArrayBuffer(b64);
        buffers[note] = await ctx.decodeAudioData(ab);
      });
      await Promise.all(promises);
    }

    // --- Note State ---
    const activeNotes = new Map();

    function playNote(note) {
      if (activeNotes.has(note)) return;
      const ctx = getAudioContext();
      const buffer = buffers[note];
      if (!buffer) return;

      const source = ctx.createBufferSource();
      source.buffer = buffer;
      const gain = ctx.createGain();
      gain.gain.value = 1;
      source.connect(gain);
      gain.connect(ctx.destination);
      source.start(0);

      activeNotes.set(note, { source, gain });

      const el = document.querySelector('[data-note="' + note + '"]');
      if (el) el.classList.add("active");
    }

    function stopNote(note) {
      const entry = activeNotes.get(note);
      if (!entry) return;
      const ctx = getAudioContext();
      const { source, gain } = entry;

      gain.gain.setValueAtTime(gain.gain.value, ctx.currentTime);
      gain.gain.linearRampToValueAtTime(0, ctx.currentTime + 0.05);
      setTimeout(() => { try { source.stop(); } catch(e) {} }, 60);

      activeNotes.delete(note);
      const el = document.querySelector('[data-note="' + note + '"]');
      if (el) el.classList.remove("active");
    }

    // --- Build Piano UI ---
    function buildPiano() {
      const piano = document.getElementById("piano");
      const whites = NOTES_CONFIG.filter(n => n.type === "white");
      const blacks = NOTES_CONFIG.filter(n => n.type === "black");

      whites.forEach(n => {
        const key = document.createElement("div");
        key.className = "key white";
        key.dataset.note = n.note;
        const lbl = document.createElement("span");
        lbl.className = "label";
        lbl.textContent = n.key.toUpperCase();
        key.appendChild(lbl);
        piano.appendChild(key);
      });

      blacks.forEach(n => {
        const key = document.createElement("div");
        key.className = "key black";
        key.dataset.note = n.note;
        const lbl = document.createElement("span");
        lbl.className = "label";
        lbl.textContent = n.key.toUpperCase();
        key.appendChild(lbl);
        piano.appendChild(key);
      });

      updateBlackKeyPositions();
    }

    function updateBlackKeyPositions() {
      const firstWhite = document.querySelector(".key.white");
      if (!firstWhite) return;
      const w = firstWhite.offsetWidth;
      const blackEl = document.querySelector(".key.black");
      const bw = blackEl ? blackEl.offsetWidth : 36;

      document.querySelectorAll(".key.black").forEach(el => {
        const note = el.dataset.note;
        const cfg = NOTES_CONFIG.find(n => n.note === note);
        if (!cfg) return;
        const left = (cfg.blackIndex + 1) * w - bw / 2;
        el.style.left = left + "px";
      });
    }

    // --- Keyboard Mapping ---
    const keyToNote = {};
    NOTES_CONFIG.forEach(n => { keyToNote[n.key.toLowerCase()] = n.note; });
    const pressedKeys = new Set();

    document.addEventListener("keydown", (e) => {
      if (e.repeat) return;
      const k = e.key.toLowerCase();
      const note = keyToNote[k];
      if (note && !pressedKeys.has(k)) {
        pressedKeys.add(k);
        playNote(note);
        e.preventDefault();
      }
    });

    document.addEventListener("keyup", (e) => {
      const k = e.key.toLowerCase();
      const note = keyToNote[k];
      if (note) {
        pressedKeys.delete(k);
        stopNote(note);
        e.preventDefault();
      }
    });

    // --- Mouse ---
    let mouseDown = false;
    document.addEventListener("mousedown", () => { mouseDown = true; });
    document.addEventListener("mouseup", () => {
      mouseDown = false;
      document.querySelectorAll(".key.active").forEach(el => {
        const note = el.dataset.note;
        const cfg = NOTES_CONFIG.find(n => n.note === note);
        if (cfg && !pressedKeys.has(cfg.key.toLowerCase())) stopNote(note);
      });
    });

    function addMouseEvents(el) {
      const note = el.dataset.note;
      el.addEventListener("mousedown", (e) => { e.preventDefault(); playNote(note); });
      el.addEventListener("mouseenter", () => { if (mouseDown) playNote(note); });
      el.addEventListener("mouseleave", () => {
        const cfg = NOTES_CONFIG.find(n => n.note === note);
        if (cfg && !pressedKeys.has(cfg.key.toLowerCase())) stopNote(note);
      });
      el.addEventListener("mouseup", () => {
        const cfg = NOTES_CONFIG.find(n => n.note === note);
        if (cfg && !pressedKeys.has(cfg.key.toLowerCase())) stopNote(note);
      });
    }

    // --- Touch ---
    function addTouchEvents(el) {
      const note = el.dataset.note;
      el.addEventListener("touchstart", (e) => { e.preventDefault(); playNote(note); }, { passive: false });
      el.addEventListener("touchend", (e) => { e.preventDefault(); stopNote(note); }, { passive: false });
      el.addEventListener("touchcancel", () => { stopNote(note); });
    }

    // --- Init ---
    buildPiano();
    document.querySelectorAll(".key").forEach(el => { addMouseEvents(el); addTouchEvents(el); });
    window.addEventListener("resize", updateBlackKeyPositions);

    let loaded = false;
    async function ensureLoaded() {
      if (loaded) return;
      loaded = true;
      await loadAllSamples();
    }
    document.addEventListener("click", ensureLoaded, { once: true });
    document.addEventListener("keydown", ensureLoaded, { once: true });
    document.addEventListener("touchstart", ensureLoaded, { once: true });
    ensureLoaded();
  </script>
</body>
</html>'''

# Replace placeholder with actual samples
HTML = HTML.replace("__SAMPLES__", samples_js)

with open("index.html", "w", encoding="utf-8") as f:
    f.write(HTML)

size = os.path.getsize("index.html")
print(f"index.html generated: {size:,} bytes ({size/1024:.0f} KB)")
