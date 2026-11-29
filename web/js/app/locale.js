(function () {
  var q = new URLSearchParams(location.search).get("lang");
  if (q === "en" || q === "vi") { try { localStorage.setItem("vnciv.lang", q); } catch (e) {} }
  var want = q;
  try { want = want || localStorage.getItem("vnciv.lang"); } catch (e) {}
  var inEn = /\/en(\/|$)/.test(location.pathname);
  if (want === "en" && !inEn) location.replace("en/" + location.hash);
  if (want === "vi" && inEn) location.replace("../" + location.hash);
})();
