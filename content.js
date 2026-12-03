/* ============================================================
   EDIT ME: Instagram posts and reviews.
   Trips, photos and blog posts live in src/ (see tools/build.py).
   ============================================================ */

/* ---------- INSTAGRAM SECTION (home page) ----------
   Leave both empty to show the built-in preview tiles.
   A) LIVE FEED, updates by itself: create a free feed at https://behold.so (log in with the
      Instagram account), choose "JSON", and paste the feed URL here. Shows the latest posts
      and reels as light thumbnails, so the site stays fast.
   B) YOUR BEST REELS: paste reel/post links (open the reel > ... > Copy link). They show with
      Instagram's official player, which only loads when a visitor scrolls near it. */
const INSTAGRAM_FEED_URL = "";
const INSTAGRAM_POSTS = [
  // paste 4 to 8 reels here, most-viewed first, e.g.
  // "https://www.instagram.com/reel/XXXXXXXXXXX/",
];

// Add ONLY genuine reviews, with the traveller's permission. The section stays hidden until you add one.
const REVIEWS = [
  // { name: "Traveller name", trip: "Trip name", rating: 5, text: "Their own words." },
];

/* ---------------- rendering (no need to edit below) ---------------- */
(function () {
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

  // Instagram section
  const feedEl = document.getElementById("ig-feed");
  const igEl = document.getElementById("ig-embeds");
  const igIcon = `<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.3" cy="6.7" r="1" class="fill"/></svg>`;
  const tile = (href, img, label, isVideo) =>
    `<a class="ig-tile" href="${esc(href)}" target="_blank" rel="noopener" aria-label="${esc(label)}"><img src="${esc(img)}" alt="${esc(label)}" loading="lazy" decoding="async">${isVideo ? `<span class="ig-play" aria-hidden="true">▶</span>` : ""}<span class="ig-over" aria-hidden="true">${igIcon}</span></a>`;
  if (feedEl) {
    const igSection = feedEl.closest("section");
    const posts = INSTAGRAM_POSTS.map(u => String(u).split("?")[0])
      .filter(u => /^https:\/\/www\.instagram\.com\/(p|reel|tv)\/[\w-]+\/?$/.test(u));
    if (INSTAGRAM_FEED_URL) {
      // the preview tiles show instantly and are swapped for the live feed when it arrives
      fetch(INSTAGRAM_FEED_URL).then(r => r.json()).then(data => {
        const list = (Array.isArray(data) ? data : data.posts || []).slice(0, 6);
        if (!list.length) return;
        feedEl.classList.add("ig-live");
        feedEl.innerHTML = list.map(p => {
          const img = (p.sizes && p.sizes.medium && p.sizes.medium.mediaUrl) || p.thumbnailUrl || p.mediaUrl;
          const cap = (p.prunedCaption || p.caption || "Instagram post").slice(0, 90);
          return tile(p.permalink, img, cap, p.mediaType === "VIDEO");
        }).join("");
      }).catch(() => {});
    } else if (posts.length) {
      feedEl.hidden = true;
      igEl.hidden = false;
      const eb = igSection.querySelector(".eyebrow"), h2 = igSection.querySelector("h2");
      if (eb) eb.textContent = "Instagram reels";
      if (h2) h2.textContent = "Our most-watched reels";
      igEl.innerHTML = posts.map(u => `<blockquote class="instagram-media" data-instgrm-permalink="${esc(u.replace(/\/?$/, "/"))}" data-instgrm-version="14"><a href="${esc(u)}" target="_blank" rel="noopener">View this reel on Instagram</a></blockquote>`).join("");
      // load Instagram's player only when the section is close, so the page stays light
      const load = () => { if (document.getElementById("ig-js")) return; const sc = document.createElement("script"); sc.id = "ig-js"; sc.async = true; sc.src = "https://www.instagram.com/embed.js"; document.body.appendChild(sc); };
      if ("IntersectionObserver" in window) {
        const io = new IntersectionObserver(es => { if (es.some(e => e.isIntersecting)) { load(); io.disconnect(); } }, { rootMargin: "600px" });
        io.observe(igEl);
      } else load();
    }
  }

  // Reviews
  if (REVIEWS.length && document.getElementById("stories")) {
    document.getElementById("stories").hidden = false;
    document.getElementById("reviews-grid").innerHTML = REVIEWS.map(r =>
      `<figure class="review"><div class="stars" aria-label="${+r.rating || 5} out of 5">${"★".repeat(+r.rating || 5)}</div><blockquote>${esc(r.text)}</blockquote><figcaption><strong>${esc(r.name)}</strong>${r.trip ? `<span>${esc(r.trip)}</span>` : ""}</figcaption></figure>`
    ).join("");
  }
})();
