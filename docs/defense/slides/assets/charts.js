// Small SVG chart helpers shared by the report figures and the slides (no dependencies).
// Bars carry class "bar" (vertical, grow from the baseline) or "hbar" (horizontal) so the slides can animate them.
(function () {
  const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
  const wrap = (text, n) => {
    const out = [''];
    for (const w of String(text).split(' ')) {
      if ((out[out.length - 1] + ' ' + w).trim().length > n && out[out.length - 1]) out.push(w);
      else out[out.length - 1] = (out[out.length - 1] + ' ' + w).trim();
    }
    return out;
  };
  const head = (o, width) => {
    let legendX = width;
    const legend = o.series.slice().reverse().map((s) => {
      const w = (26 + s.name.length * 7.4) * (o.fs || 1);
      legendX -= w + 14;
      return `<g transform="translate(${legendX},${o.title ? 44 : 8})"><rect width="12" height="12" rx="2" fill="${s.color}"/><text x="18" y="11" font-size="13" fill="#3f4347">${esc(s.name)}</text></g>`;
    }).join('');
    const title = o.title ? `<text x="0" y="20" font-family="var(--serif)" font-size="20" font-weight="600" fill="#222426">${esc(o.title)}</text>` : '';
    return title + legend;
  };
  const note = (o, y) => (o.note ? `<text x="0" y="${y}" font-size="13" fill="#595e63">${esc(o.note)}</text>` : '');
  // o.fs scales every font size (the report prints charts at 16 cm, the slides show them large)
  const scaleFonts = (o, body) => (o.fs ? body.replace(/font-size="([\d.]+)"/g, (_, n) => `font-size="${(n * o.fs).toFixed(1)}"`) : body);
  const svg = (o, body) => `<svg viewBox="0 0 ${o.width} ${o.height}" width="${o.width}" height="${o.height}" font-family="var(--sans)" role="img" aria-label="${esc(o.title || '')}">${scaleFonts(o, body)}</svg>`;

  function grouped(sel, o) {
    const top = o.title ? 84 : 44, bottom = 78 + (o.note ? 24 : 0), left = 44, w = o.width - left, h = o.height - top - bottom;
    const fmt = o.fmt || ((v) => v), y = (v) => top + h - (v / o.max) * h;
    const gw = w / o.groups.length, bw = Math.min(o.barMax || 46, (gw * 0.72) / o.series.length);
    let body = head(o, o.width);
    for (const t of o.ticks) body += `<line x1="${left}" x2="${o.width}" y1="${y(t)}" y2="${y(t)}" stroke="${t ? '#e4e6e6' : '#b6babb'}"/><text x="${left - 8}" y="${y(t) + 4}" text-anchor="end" font-size="12" fill="#595e63">${t}</text>`;
    o.groups.forEach((g, gi) => {
      const x0 = left + gi * gw + (gw - bw * o.series.length) / 2;
      o.series.forEach((s, si) => {
        const v = s.values[gi], x = x0 + si * bw;
        body += `<rect class="bar" x="${x + 2}" y="${y(v)}" width="${bw - 4}" height="${Math.max(0, top + h - y(v))}" rx="2" fill="${s.color}" style="transform-origin:${x}px ${top + h}px"/>`;
        body += `<text class="val" x="${x + bw / 2}" y="${y(v) - 6}" text-anchor="middle" font-size="${bw < 30 ? 10.5 : 12}" fill="#3f4347">${fmt(v)}</text>`;
      });
      wrap(g, Math.max(14, Math.floor(gw / 8))).forEach((line, li) => (body += `<text x="${left + gi * gw + gw / 2}" y="${top + h + 22 + li * 17}" text-anchor="middle" font-size="13.5" fill="#222426">${esc(line)}</text>`));
      for (const m of (o.marks || []).filter((m) => m.group === gi)) {
        const xa = x0 + m.from * bw + bw / 2, xb = x0 + m.to * bw + bw / 2;
        const ya = Math.min(y(o.series[m.from].values[gi]), y(o.series[m.to].values[gi])) - 26 * (o.fs || 1);
        body += `<g class="mark"><path d="M${xa} ${ya + 8} V${ya} H${xb} V${ya + 8}" fill="none" stroke="#222426" stroke-width="1.3"/><text x="${(xa + xb) / 2}" y="${ya - 6}" text-anchor="middle" font-size="12.5" font-weight="600" fill="#222426">${esc(m.label)}</text></g>`;
      }
    });
    body += note(o, o.height - 6);
    document.querySelector(sel).innerHTML = svg(o, body);
  }

  function hbars(sel, o) {
    const top = o.title ? 84 : 44, left = 380 * (o.fs || 1), right = 70 * (o.fs || 1), w = o.width - left - right;
    const rowH = (o.height - top - (o.note ? 34 : 10)) / o.rows.length, bh = Math.min(16, (rowH - 14) / o.series.length);
    let body = head(o, o.width);
    o.rows.forEach((r, ri) => {
      const y0 = top + ri * rowH;
      wrap(r, 46).forEach((line, li) => (body += `<text x="0" y="${y0 + 18 + li * 17}" font-size="13.5" fill="#222426">${esc(line)}</text>`));
      o.series.forEach((s, si) => {
        const v = s.values[ri], y = y0 + 6 + si * (bh + 3);
        body += `<rect x="${left}" y="${y}" width="${w}" height="${bh}" rx="2" fill="#f1f2f2"/>`;
        body += `<rect class="hbar" x="${left}" y="${y}" width="${Math.max(2, (v / 100) * w)}" height="${bh}" rx="2" fill="${s.color}" style="transform-origin:${left}px ${y}px"/>`;
        body += `<text class="val" x="${left + Math.max(2, (v / 100) * w) + 6}" y="${y + bh - 3}" font-size="12" fill="#3f4347">${v.toFixed(1)}%</text>`;
      });
    });
    body += note(o, o.height - 6);
    document.querySelector(sel).innerHTML = svg(o, body);
  }

  function stacked(sel, o) {
    const top = o.title ? 84 : 44, bottom = 40 + (o.note ? 24 : 0), left = 60, w = o.width - left, h = o.height - top - bottom;
    const totals = o.groups.map((_, gi) => o.series.reduce((a, s) => a + s.values[gi], 0)), max = Math.max(...totals);
    const bw = Math.min(140, (w / o.groups.length) * 0.5), gw = w / o.groups.length, y = (v) => top + h - (v / max) * h;
    let body = head(o, o.width);
    for (let t = 0; t <= max; t += 2) body += `<line x1="${left}" x2="${o.width}" y1="${y(t)}" y2="${y(t)}" stroke="${t ? '#e4e6e6' : '#b6babb'}"/><text x="${left - 8}" y="${y(t) + 4}" text-anchor="end" font-size="12" fill="#595e63">${t}</text>`;
    o.groups.forEach((g, gi) => {
      const x = left + gi * gw + (gw - bw) / 2;
      let acc = 0;
      o.series.forEach((s) => {
        const v = s.values[gi];
        if (v) {
          body += `<rect class="bar" x="${x}" y="${y(acc + v)}" width="${bw}" height="${y(acc) - y(acc + v)}" fill="${s.color}" stroke="#fff" stroke-width="1.5" style="transform-origin:${x}px ${top + h}px"/>`;
          body += `<text class="val" x="${x + bw / 2}" y="${(y(acc) + y(acc + v)) / 2 + 4}" text-anchor="middle" font-size="12.5" font-weight="600" fill="#fff">${v}</text>`;
        }
        acc += v;
      });
      body += `<text x="${x + bw / 2}" y="${y(acc) - 8}" text-anchor="middle" font-size="13" font-weight="600" fill="#222426">${acc}</text>`;
      body += `<text x="${x + bw / 2}" y="${top + h + 22}" text-anchor="middle" font-size="14" font-weight="600" fill="#222426">${esc(g)}</text>`;
    });
    body += note(o, o.height - 6);
    document.querySelector(sel).innerHTML = svg(o, body);
  }

  window.LexoraCharts = { grouped, hbars, stacked };
})();
