/* Λειτουργία εκτύπωσης των ζωντανών σχημάτων.
   Χρήση: kefNN.html?print=<id ενότητας>[&fs=1.5][&lw=1.3][&<id ρυθμιστικού>=<τιμή>...]
   Η σελίδα σχεδιάζει το σχήμα της ενότητας σε SVG (διανυσματικό), χωρίς ρυθμιστικά και κείμενα,
   με τη γραμματοσειρά του βιβλίου (Noto Sans) και γράμματα μεγεθυμένα κατά fs για το χαρτί.
   Χωρίς την παράμετρο print η σελίδα δουλεύει όπως πάντα. */
(function () {
  const Q = new URLSearchParams(location.search);
  const SEC = Q.get("print");
  if (!SEC) return;
  const FS = +(Q.get("fs") || 1.5), LW = +(Q.get("lw") || 1.3);
  const FONT = "'Noto Sans','NotoSans',sans-serif";
  const esc = s => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  const n = v => Math.round(v * 100) / 100;
  const measurer = document.createElement("canvas").getContext("2d");

  function parseFont(f) {
    const m = /(\d+(?:\.\d+)?)px/.exec(f || "") || [0, 10];
    return { size: +m[1] * FS, weight: /bold|600|700/.test(f) ? "bold" : "normal" };
  }
  // «A_x», «x_max», «T_1»: δείκτες ως tspan
  function rich(t) {
    const parts = String(t).split(/([A-Za-zΑ-Ωα-ωθμ])_(\{[^}]*\}|[A-Za-z0-9α-ωΑ-Ω]+)/);
    let out = "";
    for (let i = 0; i < parts.length; i++) {
      if (i % 3 === 0) out += esc(parts[i]);
      else if (i % 3 === 1) out += esc(parts[i]);
      else out += `<tspan baseline-shift="sub" font-size="72%">${esc(parts[i].replace(/[{}]/g, ""))}</tspan>`;
    }
    return out.replace(/\^\{([^}]*)\}/g, '<tspan baseline-shift="super" font-size="72%">$1</tspan>');
  }

  class SvgCtx {
    constructor(canvas) {
      this.canvas = canvas; this.W = canvas.width; this.H = canvas.height;
      this.items = []; this.stack = []; this.m = [1, 0, 0, 1, 0, 0];
      this.fillStyle = "#000"; this.strokeStyle = "#000"; this.lineWidth = 1; this.font = "10px sans-serif";
      this.dash = []; this.path = []; this.cur = null; this.textAlign = "start"; this.textBaseline = "alphabetic";
      this.globalAlpha = 1; this.lineCap = "butt"; this.lineJoin = "miter";
    }
    // μετασχηματισμοί
    T(x, y) { const m = this.m; return [m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5]]; }
    mul(a, b, c, d, e, f) { const m = this.m; this.m = [m[0] * a + m[2] * b, m[1] * a + m[3] * b, m[0] * c + m[2] * d, m[1] * c + m[3] * d, m[0] * e + m[2] * f + m[4], m[1] * e + m[3] * f + m[5]]; }
    translate(x, y) { this.mul(1, 0, 0, 1, x, y); }
    rotate(a) { const c = Math.cos(a), s = Math.sin(a); this.mul(c, s, -s, c, 0, 0); }
    scale(x, y) { this.mul(x, 0, 0, y, 0, 0); }
    setTransform(a, b, c, d, e, f) { this.m = [a, b, c, d, e, f]; }
    resetTransform() { this.m = [1, 0, 0, 1, 0, 0]; }
    save() { this.stack.push({ m: this.m.slice(), fillStyle: this.fillStyle, strokeStyle: this.strokeStyle, lineWidth: this.lineWidth, font: this.font, dash: this.dash.slice(), globalAlpha: this.globalAlpha }); }
    restore() { const s = this.stack.pop(); if (s) Object.assign(this, s); }
    setLineDash(d) { this.dash = d || []; }
    getLineDash() { return this.dash.slice(); }
    // διαδρομές
    beginPath() { this.path = []; this.cur = null; }
    moveTo(x, y) { const p = this.T(x, y); this.path.push("M" + n(p[0]) + " " + n(p[1])); this.cur = p; this.start = p; }
    lineTo(x, y) { const p = this.T(x, y); this.path.push((this.cur ? "L" : "M") + n(p[0]) + " " + n(p[1])); if (!this.cur) this.start = p; this.cur = p; }
    closePath() { this.path.push("Z"); this.cur = this.start; }
    rect(x, y, w, h) { this.moveTo(x, y); this.lineTo(x + w, y); this.lineTo(x + w, y + h); this.lineTo(x, y + h); this.closePath(); }
    arc(x, y, r, a0, a1, ccw) {
      let d = a1 - a0;
      if (!ccw && d < 0) d = (d % (2 * Math.PI)) + 2 * Math.PI;
      if (ccw && d > 0) d = (d % (2 * Math.PI)) - 2 * Math.PI;
      if (Math.abs(d) > 2 * Math.PI) d = Math.sign(d) * 2 * Math.PI;
      const N = Math.max(8, Math.ceil(Math.abs(d) / (Math.PI / 90)));
      for (let i = 0; i <= N; i++) { const a = a0 + d * i / N; this.lineTo(x + r * Math.cos(a), y + r * Math.sin(a)); }
    }
    quadraticCurveTo(cx, cy, x, y) { const c = this.T(cx, cy), p = this.T(x, y); this.path.push(`Q${n(c[0])} ${n(c[1])} ${n(p[0])} ${n(p[1])}`); this.cur = p; }
    bezierCurveTo(c1x, c1y, c2x, c2y, x, y) { const a = this.T(c1x, c1y), b = this.T(c2x, c2y), p = this.T(x, y); this.path.push(`C${n(a[0])} ${n(a[1])} ${n(b[0])} ${n(b[1])} ${n(p[0])} ${n(p[1])}`); this.cur = p; }
    strokeAttrs() {
      return `fill="none" stroke="${this.strokeStyle}" stroke-width="${n(this.lineWidth * LW)}"` +
        (this.dash.length ? ` stroke-dasharray="${this.dash.map(v => n(v * LW)).join(" ")}"` : "") +
        ` stroke-linejoin="${this.lineJoin}" stroke-linecap="${this.lineCap}"` + (this.globalAlpha < 1 ? ` opacity="${this.globalAlpha}"` : "");
    }
    fill() { if (this.path.length) this.items.push(`<path d="${this.path.join("")}" fill="${this.fillStyle}"${this.globalAlpha < 1 ? ` opacity="${this.globalAlpha}"` : ""}/>`); }
    stroke() { if (this.path.length) this.items.push(`<path d="${this.path.join("")}" ${this.strokeAttrs()}/>`); }
    fillRect(x, y, w, h) { const keep = this.path, kc = this.cur; this.beginPath(); this.rect(x, y, w, h); this.fill(); this.path = keep; this.cur = kc; }
    strokeRect(x, y, w, h) { const keep = this.path, kc = this.cur; this.beginPath(); this.rect(x, y, w, h); this.stroke(); this.path = keep; this.cur = kc; }
    clearRect(x, y, w, h) {
      if (x <= 0 && y <= 0 && x + w >= this.W && y + h >= this.H) { this.items = []; return; }
      const f = this.fillStyle; this.fillStyle = "#fff"; this.fillRect(x, y, w, h); this.fillStyle = f;
    }
    measureText(t) { const f = parseFont(this.font); measurer.font = `${f.weight} ${f.size}px "Noto Sans",sans-serif`; return measurer.measureText(t); }
    fillText(t, x, y) {
      const f = parseFont(this.font), m = this.m;
      const anchor = { center: "middle", right: "end", end: "end" }[this.textAlign] || "start";
      const base = { middle: "central", top: "hanging", hanging: "hanging", bottom: "text-after-edge" }[this.textBaseline] || "auto";
      this.items.push(`<text transform="matrix(${m.map(n).join(" ")})" x="${n(x)}" y="${n(y)}" font-family="${FONT}" font-size="${n(f.size)}" font-weight="${f.weight}" fill="${this.fillStyle}" text-anchor="${anchor}" dominant-baseline="${base}">${rich(t)}</text>`);
    }
    strokeText() {}
    createLinearGradient() { return { addColorStop() {} }; }
    toSVG() { return `<svg xmlns="http://www.w3.org/2000/svg" width="${this.W}" height="${this.H}" viewBox="0 0 ${this.W} ${this.H}">` + this.items.join("") + "</svg>"; }
  }

  // ενότητες χωρίς σχέδιο (μόνο αποτελέσματα): κάρτα με τις γραμμές αποτελεσμάτων
  function card(h) {
    const lines = [];
    for (let e = h && h.nextElementSibling; e && e.tagName !== "H2"; e = e.nextElementSibling)
      if (e.classList && e.classList.contains("res"))
        for (const part of e.innerHTML.split(/<br\s*\/?>/i)) {
          const t = part.replace(/<sub>(.*?)<\/sub>/g, "_{$1}").replace(/<sup>(.*?)<\/sup>/g, "^{$1}").replace(/<[^>]+>/g, "");
          const d = document.createElement("textarea"); d.innerHTML = t;
          for (const q of d.value.split(/\s+·\s+|,\s{2,}|\s{2,}(?=\()/)) if (q.trim()) lines.push(q.trim());
        }
    const fs = 14 * FS, lh = fs * 1.5, H = lines.length * lh + fs;
    measurer.font = `${fs}px "Noto Sans",sans-serif`;
    const W = Math.ceil(Math.max(...lines.map(l => measurer.measureText(l.replace(/[_^]\{([^}]*)\}/g, "$1")).width)) + 20 * LW);
    let o = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${n(H)}" viewBox="0 0 ${W} ${n(H)}"><rect x="0" y="0" width="${n(4 * LW)}" height="${n(H)}" fill="#1565C0"/>`;
    lines.forEach((l, i) => { o += `<text x="${n(12 * LW)}" y="${n(fs * 1.25 + i * lh)}" font-family="${FONT}" font-size="${n(fs)}" fill="#173448">${rich(l)}</text>`; });
    return o + "</svg>";
  }
  // ποιο h2 προηγείται του καμβά
  function sectionOf(el) {
    for (let e = el; e; e = e.previousElementSibling) if (e.tagName === "H2") return e.id;
    return null;
  }
  const orig = HTMLCanvasElement.prototype.getContext;
  const made = [];
  HTMLCanvasElement.prototype.getContext = function (kind, o) {
    if (kind === "2d" && sectionOf(this) === SEC) {
      if (!this.__svgctx) { this.__svgctx = new SvgCtx(this); made.push(this.__svgctx); }
      return this.__svgctx;
    }
    return orig.call(this, kind, o);
  };
  window.addEventListener("load", () => {
    for (const [k, v] of Q) {
      if (["print", "fs", "lw"].includes(k)) continue;
      const e = document.getElementById(k);
      if (!e) continue;
      if (e.type === "checkbox") e.checked = v === "1" || v === "true"; else e.value = v;
      e.dispatchEvent(new Event("input")); e.dispatchEvent(new Event("change"));
    }
    setTimeout(() => {
      const h = document.getElementById(SEC);
      let res = "";
      for (let e = h && h.nextElementSibling; e && e.tagName !== "H2"; e = e.nextElementSibling)
        if (e.classList && e.classList.contains("res")) res += e.textContent + "\n";
      let svg = made.map(c => c.toSVG()).join("\n");
      if (!made.length) svg = card(h);
      document.head.innerHTML = '<meta charset="utf-8"><title>print</title><style>body{margin:0;background:#fff}svg{display:block;width:100%;height:auto}</style>';
      document.body.innerHTML = svg + `<pre id="printres" hidden>${esc(res)}</pre>`;
      // περικοπή στο περιεχόμενο (χωρίς το άδειο λευκό του καμβά)
      for (const el of document.querySelectorAll("body > svg")) {
        const b = el.getBBox(), m = 6;
        const x = Math.max(0, b.x - m), y = Math.max(0, b.y - m);
        const w = Math.min(+el.getAttribute("width"), b.x + b.width + m) - x, hh = Math.min(+el.getAttribute("height"), b.y + b.height + m) - y;
        el.setAttribute("viewBox", `${n(x)} ${n(y)} ${n(w)} ${n(hh)}`); el.setAttribute("width", n(w)); el.setAttribute("height", n(hh));
      }
      document.body.setAttribute("data-print-ready", "1");
    }, 400);
  });
})();
