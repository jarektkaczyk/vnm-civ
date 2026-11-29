// Flat advisor marks: a rounded square and an initial. No medallion, no court object.
import { esc } from "./util.js";

/** A flat rounded mark. The letter is the advisor's initial. */
export function emblem(adv, size = 48, title = "") {
  const letter = String(adv.name || adv.id || "?").trim().slice(0, 1).toUpperCase();
  const gid = `advg-${adv.id}-${size}`;
  const a11y = title ? `role="img" aria-label="${esc(title)}"` : `aria-hidden="true" focusable="false"`;
  return `<svg class="adv-emblem" ${a11y} width="${size}" height="${size}" viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg">
    <defs>
      <linearGradient id="${gid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="${esc(adv.color)}"/><stop offset="1" stop-color="${esc(adv.dark || "#102033")}"/></linearGradient>
    </defs>
    <rect x="4" y="4" width="56" height="56" rx="16" fill="url(#${gid})"/>
    <rect x="4.5" y="4.5" width="55" height="55" rx="16" fill="none" stroke="rgba(255,255,255,.45)" stroke-width="1.2"/>
    <text x="32" y="40" text-anchor="middle" font-family="Myriad Pro, SVN-Product Sans, sans-serif" font-size="26" font-weight="700" fill="#f4fbff">${esc(letter)}</text>
  </svg>`;
}
