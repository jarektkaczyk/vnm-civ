export const BRAND = Object.freeze({
  midnight: "#101B2A",
  steel: "#243A50",
  paper: "#F4F7F2",
  mist: "#AABCCD",
  signal: "#D8F76C",
});

// A hex tile containing a V-shaped route and its endpoint.
export function drawBrandMark(ctx, x, y, size) {
  ctx.save();
  ctx.translate(x - size / 2, y - size / 2);
  ctx.scale(size / 64, size / 64);
  ctx.beginPath();
  ctx.moveTo(32, 2);
  ctx.lineTo(59, 17);
  ctx.lineTo(59, 47);
  ctx.lineTo(32, 62);
  ctx.lineTo(5, 47);
  ctx.lineTo(5, 17);
  ctx.closePath();
  ctx.fillStyle = BRAND.steel;
  ctx.fill();
  ctx.strokeStyle = "#54718C";
  ctx.lineWidth = 2;
  ctx.stroke();

  ctx.beginPath();
  ctx.moveTo(17, 23);
  ctx.lineTo(29, 43);
  ctx.lineTo(34, 43);
  ctx.lineTo(43, 28);
  ctx.strokeStyle = BRAND.signal;
  ctx.lineCap = "round";
  ctx.lineJoin = "round";
  ctx.lineWidth = 5.4;
  ctx.stroke();

  ctx.beginPath();
  ctx.arc(46, 21, 3.5, 0, 2 * Math.PI);
  ctx.fillStyle = BRAND.signal;
  ctx.fill();
  ctx.restore();
}
