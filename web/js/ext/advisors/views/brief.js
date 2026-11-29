// Short notes for advisors that have no province ranking in this edition.
import { t } from "../../../i18n.js";
import { esc } from "../core/util.js";

const COPY = {
  energy: () => `
    <h2>${esc(t("Energy & Resources"))}</h2>
    <p>${esc(t("This edition does not colour the map by a provincial energy total. The electricity workbook we would have used did not answer, so no energy figure is invented."))}</p>
    <p>${esc(t("Power stations that are already on the map stay available from the resource layer. Their locations come from the plant catalogues cited in the encyclopedia."))}</p>`,
  infrastructure: () => `
    <h2>${esc(t("Infrastructure & Transport"))}</h2>
    <p>${esc(t("Roads, railways, seaports and airports are layers on the map, not a province score. Open the map menu to show or hide each one."))}</p>
    <p>${esc(t("A port or an airport is drawn where the source places it. Zoom in to read its name."))}</p>`,
};

export function makeBrief(id) {
  return {
    mount(ctx) {
      ctx.el.innerHTML = `<div class="adv-brief">${COPY[id]()}</div>`;
      return {};
    },
  };
}
