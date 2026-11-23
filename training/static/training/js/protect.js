/* Content protection on training pages. A web page can't fully block screenshots or recordings (the company-PC
   policy does that); this makes casual copying hard and makes a leak traceable:
   - no right-click, text selection, copying, dragging, saving or printing (typing in form fields still works)
   - on course, video and quiz pages the content is covered and videos pause whenever the window loses focus,
     which is what happens when a screenshot or screen-recording tool opens
   - Print Screen covers the page and clears the clipboard (best effort)
   The employee's name is also tiled faintly over every page (see base.html) and moves across the video. */
(function () {
  const body = document.body;
  const editable = el => !!(el && el.closest && el.closest('input, textarea, select, [contenteditable="true"]'));
  const block = e => { e.preventDefault(); e.stopPropagation(); };

  document.addEventListener("contextmenu", e => { if (!editable(e.target)) block(e); }, true);
  ["copy", "cut"].forEach(t => document.addEventListener(t, e => { if (!editable(e.target)) block(e); }, true));
  document.addEventListener("selectstart", e => { if (!editable(e.target)) e.preventDefault(); }, true);
  document.addEventListener("dragstart", e => e.preventDefault(), true);
  document.addEventListener("keydown", e => {
    const k = (e.key || "").toLowerCase(), mod = e.ctrlKey || e.metaKey;
    if ((mod && ["s", "p", "u", "o"].includes(k)) ||
        (mod && ["c", "x", "a"].includes(k) && !editable(e.target)) ||
        (mod && e.shiftKey && ["i", "j", "c", "k", "s"].includes(k)) ||
        k === "f12") block(e);
  }, true);

  // ---- cover the content
  const veil = document.createElement("div");
  veil.className = "veil";
  veil.setAttribute("role", "dialog");
  veil.setAttribute("aria-label", "Training paused");
  veil.innerHTML = '<div><b>Training paused</b><span id="veilmsg">Click here to continue.</span></div>';
  body.appendChild(veil);
  const msg = veil.querySelector("#veilmsg");
  const pauseAll = () => document.querySelectorAll("video").forEach(v => { try { v.pause(); } catch (_) {} });

  function cover(text) {
    msg.textContent = text || "Click here to continue.";
    if (document.fullscreenElement) document.exitFullscreen().catch(() => {});
    pauseAll();
    body.classList.add("veiled");
  }
  function uncover() { body.classList.remove("veiled"); }
  veil.addEventListener("click", uncover);

  if (body.hasAttribute("data-veil")) {
    window.addEventListener("blur", () => cover());
    document.addEventListener("visibilitychange", () => { if (document.hidden) cover(); });
    window.addEventListener("focus", uncover);
  }

  document.addEventListener("keyup", e => {
    if (e.key === "PrintScreen" || e.keyCode === 44) {
      cover("Screenshots of training content aren't allowed. Click here to continue.");
      try { navigator.clipboard && navigator.clipboard.writeText(""); } catch (_) {}
    }
  }, true);
  window.addEventListener("beforeprint", () => cover("Printing training content isn't allowed. Click here to continue."));
})();
