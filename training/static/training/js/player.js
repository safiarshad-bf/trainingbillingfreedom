/* Watch tracking: counts only continuous playback at normal speed, blocks seeking past the furthest point watched,
   resumes where the employee left off, and reports progress to the server (which also caps it).
   Also keeps the employee's name watermark on the video, including in full screen. */
(function () {
  const v = document.getElementById("vid");
  if (!v) return;
  const api = v.dataset.api, moduleId = +v.dataset.module;
  const csrf = (document.querySelector('meta[name="csrf-token"]') || {}).content || "";
  const status = document.getElementById("vstatus"), posEl = document.getElementById("vpos");
  let furthest = parseFloat(v.dataset.max) || 0;
  let done = v.dataset.done === "1";
  let duration = parseFloat(v.dataset.duration) || 0;
  let lastSent = furthest, lastT = 0, sending = false, warnTimer = null;

  const fmt = s => { s = Math.max(0, Math.floor(s)); return Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0"); };
  const setStatus = html => { if (status) status.innerHTML = html; };
  const showPos = () => {
    if (!posEl || !duration) return;
    posEl.textContent = done ? fmt(duration) + " watched" : fmt(furthest) + " of " + fmt(duration) + " watched";
  };

  function send(final, opts) {
    if (sending && !final) return;
    const body = JSON.stringify(Object.assign({ module_id: moduleId, position: furthest, duration: duration }, opts || {}));
    sending = true;
    return fetch(api, {
      method: "POST", credentials: "same-origin", keepalive: !!final,
      headers: { "Content-Type": "application/json", "X-CSRFToken": csrf }, body
    }).then(r => r.ok ? r.json() : null).then(d => {
      sending = false;
      if (!d) return;
      lastSent = d.max_position;
      if (d.completed && !done) {
        done = true;
        setStatus('<span class="ok">✓ Watched</span> — this video is complete.');
        const nb = document.getElementById("nextbtn");
        if (nb) nb.classList.add("accent");
        const dot = document.querySelector(".side a.cur .dot");
        if (dot) { dot.classList.remove("cur"); dot.classList.add("done"); dot.textContent = "✓"; }
      }
      showPos();
    }).catch(() => { sending = false; });
  }

  v.addEventListener("loadedmetadata", () => {
    if (!duration && isFinite(v.duration)) duration = v.duration;
    if (!done && furthest > 5 && furthest < duration - 3) {
      v.currentTime = furthest;
      setStatus("Picked up where you left off at " + fmt(furthest) + ".");
    }
    showPos();
  });

  v.addEventListener("timeupdate", () => {
    const t = v.currentTime;
    if (!v.seeking && !v.paused && t > furthest && t - furthest < 2.5) furthest = t;   // continuous playback only
    lastT = t;
    showPos();
    if (!done && furthest - lastSent >= 10) send(false);
  });

  v.addEventListener("seeking", () => {
    if (done) return;
    if (v.currentTime > furthest + 1.5) {
      v.currentTime = furthest;
      setStatus('<span class="warn">You can rewind, but you can\'t skip ahead</span> until you\'ve watched this part.');
      clearTimeout(warnTimer);
      warnTimer = setTimeout(() => setStatus("Watch to the end to complete this video."), 4000);
    }
  });

  v.addEventListener("ratechange", () => { if (v.playbackRate !== 1) v.playbackRate = 1; });
  v.addEventListener("pause", () => { if (!done && furthest > lastSent) send(false); });
  v.addEventListener("ended", () => {
    if (!done && duration && furthest >= duration - 3) { furthest = duration; send(true); }
  });
  v.addEventListener("error", () => {
    setStatus('<span class="warn">The video didn\'t load.</span> Refresh the page. If it keeps happening, tell your admin.');
  }, true);
  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState === "hidden" && !done && furthest > lastSent) send(true);
  });
  window.addEventListener("pagehide", () => { if (!done && furthest > lastSent) send(true); });

  // ---- name watermark: drifts to a new spot every few seconds; the video pauses if it is hidden or removed
  const wrap = document.getElementById("vwrap"), wm = document.getElementById("wm");
  if (wrap && wm) {
    const original = wm.innerHTML;
    const move = () => {
      wm.style.left = (4 + Math.random() * 52).toFixed(1) + "%";
      wm.style.top = (6 + Math.random() * 64).toFixed(1) + "%";
    };
    move();
    setInterval(move, 7000);
    setInterval(() => {
      const cs = wm.isConnected ? getComputedStyle(wm) : null;
      const tampered = !cs || wm.parentNode !== wrap || cs.display === "none" || cs.visibility !== "visible" ||
        parseFloat(cs.opacity) < 0.5 || wm.innerHTML !== original || wm.offsetWidth < 40;
      if (tampered) {
        v.pause();
        wm.removeAttribute("style"); wm.className = "wm"; wm.innerHTML = original;
        if (wm.parentNode !== wrap) wrap.appendChild(wm);
        move();
        setStatus('<span class="warn">The video stopped because the name watermark was changed.</span> Reload the page.');
      }
    }, 1500);

    // full screen shows the wrapper (video + watermark), never the bare video
    const fsBtn = document.getElementById("fsbtn");
    const toggleFs = () => {
      if (document.fullscreenElement) document.exitFullscreen().catch(() => {});
      else if (wrap.requestFullscreen) wrap.requestFullscreen().catch(() => {});
    };
    if (fsBtn) {
      if (!wrap.requestFullscreen) fsBtn.hidden = true;
      fsBtn.addEventListener("click", toggleFs);
    }
    v.addEventListener("dblclick", e => { e.preventDefault(); toggleFs(); });
    document.addEventListener("fullscreenchange", () => {
      if (document.fullscreenElement === v) {          // e.g. a browser that ignores "nofullscreen": never show the bare video
        document.exitFullscreen().then(() => wrap.requestFullscreen())
          .catch(() => setStatus("Use the <b>Full screen</b> button under the video."));
      }
      if (fsBtn) fsBtn.textContent = document.fullscreenElement === wrap ? "Exit full screen" : "Full screen";
    });
    v.addEventListener("webkitbeginfullscreen", () => { try { v.webkitExitFullscreen(); } catch (_) {} });
  }
})();
