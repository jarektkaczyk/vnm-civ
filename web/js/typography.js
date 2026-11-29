export const UI_FONT = '"Myriad Pro", "SVN-Product Sans", sans-serif';

export async function readyFonts() {
  if (!document.fonts) return;
  const sample = "ệỗữƯ";
  await Promise.allSettled([400, 700].map((weight) => document.fonts.load(`${weight} 16px ${UI_FONT}`, sample)));
  await document.fonts.ready;
}

let labelSizes;
export function provinceLabelSizes() {
  if (labelSizes) return labelSizes;
  const css = getComputedStyle(document.documentElement);
  labelSizes = [4, 3, 2, 1].map((step) => parseFloat(css.getPropertyValue(`--fs-${step}`)));
  return labelSizes;
}
