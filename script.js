/* Trailnama Adventures: shared script for every page. Each block checks its elements exist. */
const WHATSAPP = "918003742763";
const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
const $ = s => document.querySelector(s);
const waLink = text => `https://wa.me/${WHATSAPP}?text=${encodeURIComponent(text)}`;

/* ---------- opened straight from a computer (file://): make page links open each page's index.html ---------- */
if (location.protocol === "file:") {
  document.querySelectorAll("a[href]").forEach(a => {
    const href = a.getAttribute("href");
    if (/^(https?:|mailto:|tel:|#)/.test(href)) return;
    const m = href.match(/^([^?#]*)(.*)$/);
    if (m[1] === "" || m[1].endsWith("/")) a.setAttribute("href", m[1] + "index.html" + m[2]);
  });
}

/* ---------- home hero: background video (poster first, video once the page has loaded) ---------- */
const heroVideo = $(".hero-video");
if (heroVideo) {
  const toggle = $(".video-toggle");
  const conn = navigator.connection || {};
  const lite = conn.saveData || /(^|-)2g$/.test(conn.effectiveType || "");
  let userPaused = false;
  const setBtn = playing => {
    toggle.classList.toggle("paused", !playing);
    toggle.setAttribute("aria-label", playing ? "Pause background video" : "Play background video");
  };
  if (!reduce && !lite) {
    const start = () => {
      heroVideo.src = innerWidth < 700 && heroVideo.dataset.srcSmall && conn.effectiveType === "3g" ? heroVideo.dataset.srcSmall : heroVideo.dataset.src;
      heroVideo.addEventListener("playing", () => { heroVideo.classList.add("on"); toggle.hidden = false; setBtn(true); }, { once: true });
      heroVideo.play().catch(() => {});
    };
    if (document.readyState === "complete") setTimeout(start, 200); else addEventListener("load", () => setTimeout(start, 200), { once: true });
    toggle.addEventListener("click", () => {
      userPaused = !heroVideo.paused;
      if (heroVideo.paused) heroVideo.play().catch(() => {}); else heroVideo.pause();
      setBtn(!heroVideo.paused);
    });
    // rest the video while it is off screen
    if ("IntersectionObserver" in window) new IntersectionObserver(es => es.forEach(e => {
      if (!heroVideo.src) return;
      if (e.isIntersecting && !userPaused) heroVideo.play().catch(() => {}); else heroVideo.pause();
    })).observe(heroVideo);
  }
}

/* ---------- contact banner: the jeep drives the road to the destination pin ---------- */
const drive = $(".ph-drive");
if (drive) {
  const road = drive.querySelector("#drive-path");
  const car = drive.querySelector(".ph-car");
  const banner = drive.closest(".page-hero");
  const L = road.getTotalLength();
  const DRIVE = 7200, REST = 1600;
  const ease = x => 1 - Math.pow(1 - x, 1.7);        // eases off as it nears the horizon
  const place = e => {
    const a = road.getPointAtLength(e * L), b = road.getPointAtLength(Math.min(e * L + 2, L));
    const tilt = Math.atan2(b.y - a.y, b.x - a.x) * 180 / Math.PI * 0.45;
    const size = 0.8 - 0.66 * Math.pow(e, 0.8);      // smaller with distance
    car.setAttribute("transform", `translate(${a.x.toFixed(1)} ${a.y.toFixed(1)}) scale(${size.toFixed(3)}) rotate(${tilt.toFixed(1)})`);
    car.style.opacity = e < 0.05 ? e / 0.05 : e > 0.86 ? Math.max(0, (1 - e) / 0.14) : 1;
  };
  if (reduce) place(0.3);
  else {
    let start = null;
    (function loop(ts) {
      if (banner.classList.contains("is-offscreen") || document.documentElement.classList.contains("loading")) start = null;
      else {
        if (start === null) start = ts;
        const t = (ts - start) % (DRIVE + REST);
        if (t < DRIVE) place(ease(t / DRIVE)); else car.style.opacity = 0;
      }
      requestAnimationFrame(loop);
    })(performance.now());
  }
}

/* ---------- mobile menu ---------- */
const menuBtn = $(".menu-btn");
const links = $("#links");
function setMenu(open) {
  links.classList.toggle("open", open);
  menuBtn.setAttribute("aria-expanded", open);
  document.body.classList.toggle("menu-open", open);
}
addEventListener("resize", () => { if (innerWidth > 860 && links.classList.contains("open")) setMenu(false); });
menuBtn.addEventListener("click", e => { e.stopPropagation(); setMenu(!links.classList.contains("open")); });
links.addEventListener("click", e => { if (e.target.closest("a")) setMenu(false); });
document.addEventListener("click", e => { if (links.classList.contains("open") && !links.contains(e.target)) setMenu(false); });

/* ---------- contact form -> WhatsApp ---------- */
const form = $("#enquiry");
if (form) {
  // arriving from "Send an enquiry" on a trip: pick that trip and highlight the form
  const wanted = new URLSearchParams(location.search).get("trip");
  const tripField = $("#trip-field");
  if (wanted && tripField && [...tripField.options].some(o => o.value === wanted || o.text === wanted)) {
    tripField.value = wanted;
    setTimeout(() => form.classList.add("flash"), 700);
    setTimeout(() => form.classList.remove("flash"), 2500);
  }
  const note = $("#form-note");
  form.addEventListener("submit", e => {
    e.preventDefault();
    const f = e.target;
    const name = f.name.value.trim();
    const phone = f.phone.value.trim();
    const phoneOk = phone.replace(/\D/g, "").length >= 10;
    f.name.setAttribute("aria-invalid", !name);
    f.phone.setAttribute("aria-invalid", !phoneOk);
    if (!name || !phoneOk) {
      note.textContent = !name ? "Please add your name." : "Please add a phone number with at least 10 digits.";
      note.classList.add("error");
      (!name ? f.name : f.phone).focus();
      return;
    }
    note.classList.remove("error");
    const lines = ["Hi Trailnama Adventures, I'd like to enquire about a trip.", "", `Name: ${name}`, `Phone: ${phone}`];
    if (f.email.value.trim()) lines.push(`Email: ${f.email.value.trim()}`);
    if (f.trip.value) lines.push(`Trip: ${f.trip.value}`);
    if (f.dates.value.trim()) lines.push(`When: ${f.dates.value.trim()}`);
    if (f.size.value) lines.push(`People: ${f.size.value}`);
    if (f.message.value.trim()) lines.push("", f.message.value.trim());
    note.textContent = "Opening WhatsApp…";
    location.href = waLink(lines.join("\n"));
  });
  form.addEventListener("input", e => {
    if (e.target.getAttribute("aria-invalid") === "true") e.target.removeAttribute("aria-invalid");
  });
}

/* ---------- home hero planner -> WhatsApp ---------- */
const planner = $("#planner");
if (planner) {
  const plDate = $("#pl-date");
  plDate.min = new Date().toISOString().slice(0, 10);
  planner.addEventListener("submit", e => {
    e.preventDefault();
    const trip = $("#pl-trip").value;
    const lines = ["Hi Trailnama Adventures, I'd like to check availability."];
    if (trip) lines.push(`Trip: ${trip}`);
    if (plDate.value) lines.push(`Preferred date: ${new Date(plDate.value + "T00:00").toLocaleDateString("en-IN", { day: "numeric", month: "long", year: "numeric" })}`);
    window.open(waLink(lines.join("\n")), "_blank", "noopener");
  });
}

/* ---------- back to top: the footer link and the floating button ---------- */
const topTarget = document.getElementById("top");
document.querySelectorAll('a[href="#top"]').forEach(a => a.addEventListener("click", e => {
  e.preventDefault();
  scrollTo({ top: 0, behavior: reduce ? "auto" : "smooth" });
  if (topTarget) topTarget.focus({ preventScroll: true });
  history.replaceState(null, "", location.pathname + location.search);
}));

/* ---------- lightbox: any [data-lb] photo inside a [data-lb-group]; arrows, keys and swipe ---------- */
const lb = $("#lightbox");
if (lb) {
  const stage = lb.querySelector(".lb-stage");
  let items = [], cur = 0, opener = null;
  const showAt = i => {
    cur = (i + items.length) % items.length;
    const b = items[cur], img = b.querySelector("img");
    stage.innerHTML = `<img src="${img.currentSrc || img.src}" alt="${img.alt.replace(/"/g, "&quot;")}"><p>${b.dataset.cap || ""}<span>${cur + 1} / ${items.length}</span></p>`;
    if (lb.hidden) {
      opener = document.activeElement;
      lb.hidden = false;
      document.body.style.overflow = "hidden";
      requestAnimationFrame(() => lb.classList.add("open"));
      lb.querySelector(".lb-close").focus();
    }
  };
  const close = () => {
    lb.classList.remove("open");
    lb.hidden = true; stage.innerHTML = ""; document.body.style.overflow = "";
    if (opener) opener.focus();
  };
  document.addEventListener("click", e => {
    const b = e.target.closest("[data-lb]");
    if (!b) return;
    const group = b.closest("[data-lb-group]") || document;
    items = [...group.querySelectorAll("[data-lb]")].filter(x => !x.hidden);
    showAt(items.indexOf(b));
  });
  lb.querySelector(".lb-close").onclick = close;
  lb.querySelector(".lb-prev").onclick = () => showAt(cur - 1);
  lb.querySelector(".lb-next").onclick = () => showAt(cur + 1);
  lb.addEventListener("click", e => { if (e.target === lb) close(); });
  addEventListener("keydown", e => {
    if (lb.hidden) return;
    if (e.key === "Escape") close();
    if (e.key === "ArrowLeft") showAt(cur - 1);
    if (e.key === "ArrowRight") showAt(cur + 1);
    if (e.key === "Tab") { // keep focus inside the viewer
      const f = [...lb.querySelectorAll("button")];
      if (e.shiftKey && document.activeElement === f[0]) { e.preventDefault(); f[f.length - 1].focus(); }
      else if (!e.shiftKey && document.activeElement === f[f.length - 1]) { e.preventDefault(); f[0].focus(); }
    }
  });
  let x0 = null;
  lb.addEventListener("touchstart", e => { x0 = e.touches[0].clientX; }, { passive: true });
  lb.addEventListener("touchend", e => {
    if (x0 === null) return;
    const dx = e.changedTouches[0].clientX - x0;
    if (Math.abs(dx) > 50) showAt(cur + (dx < 0 ? 1 : -1));
    x0 = null;
  });
}

/* ---------- gallery page: filter chips ---------- */
const gchips = document.querySelectorAll(".chip[data-gfilter]");
gchips.forEach(chip => chip.addEventListener("click", () => {
  gchips.forEach(c => { c.classList.toggle("active", c === chip); c.setAttribute("aria-pressed", c === chip); });
  const f = chip.dataset.gfilter;
  let shown = 0;
  document.querySelectorAll("#gallery-grid .g-item").forEach(g => {
    const on = f === "all" || g.dataset.tags.split(" ").includes(f);
    g.hidden = !on; if (on) shown++;
    if (on && !reduce && g.animate) g.animate([{ opacity: 0, transform: "scale(.94)" }, { opacity: 1, transform: "none" }], { duration: 500, easing: "cubic-bezier(.22,1,.36,1)" });
  });
  const empty = $(".gallery-empty");
  if (empty) empty.hidden = shown > 0;
}));

/* ---------- blog: copy link ---------- */
document.querySelectorAll("[data-copy]").forEach(b => b.addEventListener("click", () => {
  const done = () => { b.classList.add("copied"); b.setAttribute("aria-label", "Link copied"); setTimeout(() => { b.classList.remove("copied"); b.setAttribute("aria-label", "Copy link"); }, 1800); };
  if (navigator.clipboard) navigator.clipboard.writeText(b.dataset.copy).then(done, () => {}); else done();
}));

/* ---------- trips page: filter chips ---------- */
const chips = document.querySelectorAll(".chip[data-filter]");
chips.forEach(chip => chip.addEventListener("click", () => {
  chips.forEach(c => { c.classList.toggle("active", c === chip); c.setAttribute("aria-pressed", c === chip); });
  const f = chip.dataset.filter;
  document.querySelectorAll(".trip[data-kind]").forEach(t => { t.hidden = f !== "all" && t.dataset.kind !== f; });
}));

/* ---------- scroll effects: nav, progress bar, altitude, floating buttons, hero parallax ---------- */
const nav = $(".nav");
const bar = $(".progress i");
const altEl = $("#alt");
const altLabel = $("#alt-label");
const toTop = $(".to-top");
const homeHero = $(".hero");
const heroEl = $(".hero") || $(".page-hero");
const layers = [[".m1", 0.07], [".m2", 0.13], [".sun", 0.2], [".th-bg", 0.25], [".ph-collage", 0.12]].map(([s, k]) => [heroEl && heroEl.querySelector(s), k]);
const stages = [[0, "Base camp"], [0.2, "Forest trail"], [0.4, "Tree line"], [0.6, "High ridge"], [0.8, "Snow line"], [0.97, "Summit!"]];
const SUMMIT = 5364; // just for fun, not a real peak
let ticking = false, lastY = scrollY, idle;
function onScroll() {
  const y = scrollY;
  // floating buttons step aside while you scroll down, and come back when you pause or scroll up
  if (y > lastY + 4) document.body.classList.add("float-hide");
  else if (y < lastY - 4) document.body.classList.remove("float-hide");
  clearTimeout(idle);
  idle = setTimeout(() => document.body.classList.remove("float-hide"), 700);
  lastY = y;
  const max = document.documentElement.scrollHeight - innerHeight;
  const p = max > 0 ? Math.min(y / max, 1) : 0;
  nav.classList.toggle("scrolled", y > 20);
  document.body.classList.toggle("floats", y > 240);
  if (bar) bar.style.transform = `scaleX(${p})`;
  if (toTop) { toTop.classList.toggle("show", y > 700); toTop.style.setProperty("--p", p.toFixed(4)); }
  if (homeHero && !reduce) homeHero.style.setProperty("--hero-p", Math.min(y / homeHero.offsetHeight, 1).toFixed(4));
  if (altEl) {
    altEl.textContent = Math.round(p * SUMMIT).toLocaleString("en-IN");
    altLabel.textContent = stages.filter(s => p >= s[0]).pop()[1];
  }
  if (!reduce && heroEl && y < heroEl.offsetHeight) layers.forEach(([el, k]) => { if (el) el.style.transform = `translateY(${y * k}px)`; });
  ticking = false;
}
addEventListener("scroll", () => { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });
addEventListener("resize", onScroll);
onScroll();

/* ---------- hide floating buttons while a form is on screen (they would cover it on phones) ---------- */
if ("IntersectionObserver" in window) {
  const near = new Set();
  const formWatch = new IntersectionObserver(entries => {
    entries.forEach(en => en.isIntersecting ? near.add(en.target) : near.delete(en.target));
    document.body.classList.toggle("near-form", near.size > 0);
  }, { threshold: 0.15 });
  document.querySelectorAll("#enquiry, #planner").forEach(f => formWatch.observe(f));
}

/* ---------- pause banner animations while they are off screen (smoother scrolling, less battery) ---------- */
if ("IntersectionObserver" in window) {
  const rest = new IntersectionObserver(es => es.forEach(e => e.target.classList.toggle("is-offscreen", !e.isIntersecting)));
  document.querySelectorAll(".hero, .page-hero, .marquee").forEach(el => rest.observe(el));
}

/* ---------- founder card ---------- */
const fab = $("#founder-fab");
const pop = $("#founder-pop");
function setPop(open) {
  pop.hidden = !open;
  fab.setAttribute("aria-expanded", open);
  if (open) pop.querySelector("a").focus({ preventScroll: true });
}
if (fab && pop) {
  fab.addEventListener("click", e => { e.stopPropagation(); setPop(pop.hidden); });
  document.addEventListener("click", e => { if (!pop.hidden && !pop.contains(e.target)) setPop(false); });
}
addEventListener("keydown", e => {
  if (e.key !== "Escape") return;
  if (pop && !pop.hidden) { setPop(false); fab.focus(); }
  if (links.classList.contains("open")) { setMenu(false); menuBtn.focus(); }
});
