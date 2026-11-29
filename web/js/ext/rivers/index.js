import { esc } from "../../format.js";
import { t } from "../../i18n.js";

const BASINS = [
  {
    id: "red", color: "#1863a3", name: t("Red River"),
    route: t("Yunnan (China) → Lào Cai → Red River Delta"),
    effect: t("Upstream flows and sediment affect seasonal flooding and water supply in the Red River Delta."),
  },
  {
    id: "mekong", color: "#00765d", name: t("Mekong River"),
    route: t("Tibetan Plateau → Lancang → Lower Mekong → Mekong Delta"),
    effect: t("Upstream flows and sediment influence flood seasons and freshwater availability in the Mekong Delta. Local rainfall, tides and water use also affect salinity."),
  },
];

function path(lines) {
  const result = new Path2D();
  for (const [[x, y], ...points] of lines) {
    result.moveTo(x, y);
    for (const [px, py] of points) result.lineTo(px, py);
  }
  return result;
}

function stroke(ctx, line, color, px) {
  ctx.lineCap = "round";
  ctx.lineJoin = "round";
  ctx.strokeStyle = "#fff";
  ctx.lineWidth = 5 * px;
  ctx.stroke(line);
  ctx.strokeStyle = color;
  ctx.lineWidth = 2.8 * px;
  ctx.stroke(line);
}

function drawFlow(ctx, lines, color, px) {
  const interval = Math.max(84 * px, 24);
  ctx.beginPath();
  for (const points of lines) {
    let remaining = interval / 2;
    for (let i = 1; i < points.length; i++) {
      const [x, y] = points[i - 1], [tx, ty] = points[i];
      const length = Math.hypot(tx - x, ty - y);
      if (!length) continue;
      const dx = (tx - x) / length, dy = (ty - y) / length;
      while (remaining <= length) {
        const ax = x + dx * remaining, ay = y + dy * remaining;
        const backX = ax - dx * 5 * px, backY = ay - dy * 5 * px;
        ctx.moveTo(backX - dy * 3 * px, backY + dx * 3 * px);
        ctx.lineTo(ax, ay);
        ctx.lineTo(backX + dy * 3 * px, backY - dx * 3 * px);
        remaining += interval;
      }
      remaining -= length;
    }
  }
  ctx.strokeStyle = "#fff";
  ctx.lineWidth = 3.4 * px;
  ctx.stroke();
  ctx.strokeStyle = color;
  ctx.lineWidth = 1.6 * px;
  ctx.stroke();
}

function overview(canvas, lines, line, color) {
  const points = lines.flat();
  const xs = points.map(([x]) => x), ys = points.map(([, y]) => y);
  const left = Math.min(...xs), right = Math.max(...xs), top = Math.min(...ys), bottom = Math.max(...ys);
  const { width, height } = canvas;
  const scale = Math.min((width - 24) / (right - left), (height - 20) / (bottom - top));
  const ctx = canvas.getContext("2d");
  ctx.setTransform(scale, 0, 0, scale, width / 2 - (left + right) * scale / 2, height / 2 - (top + bottom) * scale / 2);
  stroke(ctx, line, color, 1 / scale);
  drawFlow(ctx, lines, color, 1 / scale);
}

export function install(app) {
  let enabled = false;
  let data, key;
  const layers = new Map();
  const load = () => app.loadData("transboundary-rivers").then((doc) => {
    if (data || !doc?.courses) return;
    data = doc;
    for (const basin of BASINS) layers.set(basin.id, path(data.courses[basin.id]));
    key = document.createElement("details");
    key.className = "panel river-key";
    key.hidden = !enabled;
    key.innerHTML = `<summary>${esc(t("Upstream river overview"))}</summary>
      <div class="river-key-body">
        ${BASINS.map(({ id, color, name, route, effect }) => `
          <section>
            <h2><i style="--river-color:${color}" aria-hidden="true"></i>${esc(name)}</h2>
            <p><b>${esc(route)}</b></p>
            <canvas data-river="${id}" width="440" height="112" aria-hidden="true"></canvas>
            <p>${esc(effect)}</p>
          </section>`).join("")}
        <p class="muted">${esc(t("Generalized river courses. Line width does not represent discharge."))}</p>
        <a href="https://www.naturalearthdata.com/">${esc(t("River geometry: {source}", { source: data.source }))}</a>
      </div>`;
    document.body.append(key);
    for (const { id, color } of BASINS) {
      overview(key.querySelector(`[data-river="${id}"]`), data.courses[id], layers.get(id), color);
    }
    app.requestDraw();
  });

  app.registerStaticLayer({
    id: "transboundary-rivers",
    z: 83,
    visible: () => enabled && !!data,
    draw(ctx, vp) {
      ctx.beginPath();
      ctx.rect(0, 0, app.w.raw.width, app.w.raw.height);
      ctx.clip();
      const px = 1 / vp.s;
      for (const { id, color } of BASINS) {
        stroke(ctx, layers.get(id), color, px);
        drawFlow(ctx, data.courses[id], color, px);
      }
    },
  });

  app.ui.addMapToggle({
    id: "transboundary-rivers",
    label: t("Cross-border rivers"),
    title: t("Red River and Mekong River from upstream to their deltas"),
    icon: "≈",
    default: false,
    get: () => enabled,
    set(on) {
      enabled = on;
      if (key) key.hidden = !on;
      else if (on) load();
      app.requestDraw();
    },
  });
}
