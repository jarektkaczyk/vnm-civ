// Step-by-step map guide and keyboard reference.
import { icon } from "../ui/icon.js";
import { t } from "../i18n.js";
import { esc } from "../format.js";

const isMac = /Mac|iPhone|iPad/.test(navigator.platform || navigator.userAgent || "");
const MOD = isMac ? "Cmd" : "Ctrl";

const GUIDE = [
  [t("Move around the map"), t("Drag to move. Scroll or pinch to zoom. On a phone, swipe the bottom toolbar to see more tools.")],
  [t("Find a place"), t("Type a name such as Hà Nội in Search, or click a place name on the map. The map zooms in and opens its information panel.")],
  [t("Compare province and national figures"), t("Open a province panel and look for VN next to an indicator. The displayed year applies to both the province and the national figure.")],
  [t("Change the map layers"), t("Open the lens picker to compare income, population density or forest cover. In Map layers, turn on Cross-border rivers to trace the Red and Mekong rivers.")],
  [t("Play a time series"), t("Open Animations, switch on Typhoons, then use the timeline to play, pause or jump to a date.")],
  [t("Share a view or check its sources"), t("Use Share to copy the current view or save an image. Open the Almanac for definitions, years and sources.")],
];

const ROWS = [
  [t("Move"), [
    [[t("Drag"), t("Arrow keys"), "WASD"], t("Pan the map")],
    [[t("Scroll"), "+", "-"], t("Zoom in and out")],
    [[t("Double-click")], t("Zoom in on a spot")],
    [[t("Two fingers")], t("Pinch to zoom, drag to pan (touch)")],
    [[t("Minimap")], t("Click or drag to jump")],
  ]],
  [t("Explore"), [
    [[t("Click town")], t("Open the town screen")],
    [[t("Click land")], t("Open that province")],
    [["/", `${MOD} K`], t("Search towns and provinces")],
    [["L", "Shift L"], t("Next or previous lens")],
    [[t("Legend")], t("Hover or drag the scale to show only that range")],
    [["R"], t("Show or hide resources")],
  ]],
  [t("Panels"), [
    [["?"], t("This help")],
    [["Esc"], t("Close help, search, Almanac, then the panel")],
  ]],
];

export function initHelp() {
  const modal = document.getElementById("help");
  if (!modal) return { open() {}, close() {}, get isOpen() { return false; } };
  const card = modal.querySelector(".help-card");
  let restore = null;
  card.innerHTML = `
    <button class="icon-btn help-close" data-close aria-label="${esc(t("Close help"))}">${icon("close", "\u2715", { size: 13 })}</button>
    <h2 id="help-title">${icon("help", "?", { size: 22 })}<span>${esc(t("How to use the map"))}</span></h2>
    <ol class="map-guide">${GUIDE.map(([title, text]) =>
      `<li><strong>${esc(title)}</strong><p>${esc(text)}</p></li>`).join("")}</ol>
    <details class="help-shortcuts">
      <summary>${esc(t("Keyboard shortcuts"))}</summary>
      <div class="help-cols">${ROWS.map(([title, rows]) => `
      <section><h3>${esc(title)}</h3>${rows.map(([keys, what]) => `
        <div class="help-row"><span class="keys">${keys.map((k) => `<kbd>${esc(k)}</kbd>`).join("")}</span><span>${esc(what)}</span></div>`).join("")}
      </section>`).join("")}</div>
    </details>
    <p class="help-foot">${esc(t("The link in the address bar always reopens this exact view."))}
      ${esc(t("Open the {almanac} for what every number means.")).replace("{almanac}", `<b>${esc(t("Almanac"))}</b>`)}</p>`;

  const close = () => {
    if (modal.hidden) return;
    modal.hidden = true;
    if (restore && document.contains(restore)) restore.focus();
    restore = null;
  };
  modal.addEventListener("click", (e) => {
    if (e.target === modal || e.target.closest("[data-close]")) close();
  });
  modal.addEventListener("keydown", (e) => {
    if (e.key !== "Tab") return;
    const f = [...card.querySelectorAll("button, summary, a[href]")].filter((el) => el.getClientRects().length);
    const i = f.indexOf(document.activeElement);
    e.preventDefault();
    f[(i + (e.shiftKey ? f.length - 1 : 1)) % f.length]?.focus();
  });

  return {
    open() {
      if (!modal.hidden) return;
      restore = document.activeElement;
      modal.hidden = false;
      card.scrollTop = 0;
      card.querySelector("[data-close]").focus({ preventScroll: true });
    },
    close,
    toggle() { modal.hidden ? this.open() : close(); },
    get isOpen() { return !modal.hidden; },
  };
}
