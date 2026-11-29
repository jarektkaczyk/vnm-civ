// National defence panel. Figures are read from web/data/defense.json, which is built from the
// World Bank API responses and the SIPRI workbook. A missing figure stays blank.
import { t, LANG, num, ROOT } from "../../../i18n.js";
import { esc } from "../core/util.js";

function line(series, color) {
  const pts = (series || []).filter((p) => p.value != null);
  if (pts.length < 2) return "";
  const ys = pts.map((p) => p.value);
  const lo = Math.min(...ys), hi = Math.max(...ys);
  const span = hi - lo || 1;
  const w = 420, h = 120, pad = 8;
  const x = (i) => pad + (i / (pts.length - 1)) * (w - pad * 2);
  const y = (v) => h - pad - ((v - lo) / span) * (h - pad * 2);
  const d = pts.map((p, i) => `${i ? "L" : "M"}${x(i).toFixed(1)},${y(p.value).toFixed(1)}`).join(" ");
  return `<svg viewBox="0 0 ${w} ${h}" class="def-chart" role="img" aria-label="${esc(t("Time series"))}">
    <path d="${d}" fill="none" stroke="${color}" stroke-width="2"/>
    <text x="${pad}" y="14" fill="#9fb0c4" font-size="11">${esc(String(pts[0].year))}</text>
    <text x="${w - pad}" y="14" fill="#9fb0c4" font-size="11" text-anchor="end">${esc(String(pts[pts.length - 1].year))}</text>
  </svg>`;
}

export async function mount(ctx) {
  const r = await fetch(`${ROOT}data/defense.json`);
  const doc = r.ok ? await r.json() : null;
  if (!doc) {
    ctx.el.innerHTML = `<p>${esc(t("No data"))}</p>`;
    return {};
  }
  const name = (row) => (LANG === "vi" ? row.name_vi : row.name_en);
  const unit = (row) => (LANG === "vi" ? row.unit_vi : row.unit_en);
  const note = (row) => (LANG === "vi" ? row.note_vi : row.note_en) || "";
  const cards = (doc.indicators || []).map((row) => `
    <section class="def-card">
      <h3>${esc(name(row))}</h3>
      <p class="def-value">${row.value == null ? esc(t("No data")) : esc(num(row.value, row.id === "mil_spend_gdp" ? 2 : 0))}
        <span>${esc(unit(row))}</span></p>
      <p class="muted">${esc(t("Year"))} ${esc(String(row.year))} · ${esc(row.indicator || "")}</p>
      ${note(row) ? `<p>${esc(note(row))}</p>` : ""}
      ${line(row.series, "#3dd6c6")}
    </section>`).join("");
  const sip = doc.sipri || {};
  const pk = doc.peacekeeping || {};
  const paper = doc.white_paper || {};
  ctx.el.innerHTML = `
    <div class="def-panel">
      <h2>${esc(t("Defence & Maritime Security"))}</h2>
      <p>${esc(t("National figures only. The map is not coloured by defence, and it shows no bases, no units and no weapons."))}</p>
      ${cards}
      <section class="def-card">
        <h3>${esc(name(sip))}</h3>
        <p>${esc(note(sip))}</p>
        ${line(sip.share_of_gdp_pct, "#7eb6ff")}
        <p class="muted">${esc(t("Share of GDP, percent. Gaps are years the workbook leaves blank."))}</p>
      </section>
      <section class="def-card">
        <h3>${esc(name(pk))}</h3>
        <p class="def-value">${pk.value == null ? esc(t("No data")) : esc(num(pk.value, 0))}</p>
        <p>${esc(note(pk))}</p>
        <p><a href="https://peacekeeping.un.org/en/troop-and-police-contributors" target="_blank" rel="noopener">${esc(t("UN peacekeeping contributors"))}</a></p>
        <p><a href="https://psdata.un.org/dataset/DPO-UCHISTORICAL" target="_blank" rel="noopener">DPO-UCHISTORICAL</a></p>
      </section>
      <section class="def-card">
        <h3>${esc(name(paper))}</h3>
        <p>${esc(note(paper))}</p>
        ${paper.url ? `<p><a href="${esc(paper.url)}" target="_blank" rel="noopener">${esc(t("Official page"))}</a></p>` : ""}
      </section>
    </div>`;
  return {};
}
