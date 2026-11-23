/* One question at a time. Answers are graded on the server; the correct answer is only revealed after answering. */
(function () {
  const root = document.getElementById("quiz");
  if (!root) return;
  const csrf = (document.querySelector('meta[name="csrf-token"]') || {}).content || "";
  const need = +root.dataset.need;
  let qs = [], i = 0, busy = false;
  const L = "ABCDEFGH";

  const el = (tag, attrs, ...kids) => {
    const n = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (k === "class") n.className = v; else if (k.startsWith("on")) n.addEventListener(k.slice(2), v); else n.setAttribute(k, v);
    }
    for (const k of kids) if (k != null) n.append(k);
    return n;
  };
  const post = (url, body) => fetch(url, {
    method: "POST", credentials: "same-origin",
    headers: { "Content-Type": "application/json", "X-CSRFToken": csrf }, body: JSON.stringify(body || {})
  }).then(r => r.json().then(d => ({ ok: r.ok, d })));
  const correctCount = () => qs.filter(q => q.is_correct).length;
  const answered = () => qs.filter(q => q.picked != null).length;

  function render() {
    const q = qs[i];
    const card = el("div", { class: "qcard" });
    const pct = Math.round(100 * answered() / qs.length);
    card.append(
      el("div", { class: "spread", style: "align-items:center" },
        el("span", { class: "kicker" }, `Question ${i + 1} of ${qs.length}` + (q.topic ? " · " + q.topic : "")),
        el("span", { class: "small muted num" }, `${correctCount()} correct so far`)),
      el("div", { class: "bar", "aria-hidden": "true" }, el("i", { style: `width:${pct}%` })),
      el("h2", { id: "qtext", tabindex: "-1" }, q.text));
    const opts = el("div", { class: "opts", role: "group", "aria-labelledby": "qtext" });
    q.choices.forEach((c, k) => {
      let cls = "opt";
      if (q.picked != null) {
        if (c.id === q.correct) cls += " right"; else if (c.id === q.picked) cls += " wrong";
      }
      const b = el("button", { class: cls, type: "button", onclick: () => answer(q, c.id) }, el("span", { class: "lt" }, L[k]), el("span", {}, c.text));
      if (q.picked != null) b.disabled = true;
      opts.append(b);
    });
    card.append(opts);
    if (q.picked != null) {
      card.append(el("div", { class: "fb " + (q.is_correct ? "ok" : "no"), role: "status" },
        el("b", { class: "h" }, q.is_correct ? "Correct" : "Not quite"),
        q.explanation ? el("span", {}, q.explanation) : null));
      const last = answered() === qs.length;
      const next = el("button", { class: "btn", type: "button", onclick: () => last ? finish(next) : go(nextOpen()) }, last ? "See my score" : "Next question →");
      card.append(el("div", { class: "row", style: "justify-content:flex-end" }, next));
      setTimeout(() => next.focus(), 30);
    }
    root.replaceChildren(card);
  }

  const nextOpen = () => { for (let k = 1; k <= qs.length; k++) { const j = (i + k) % qs.length; if (qs[j].picked == null) return j; } return i; };
  function go(j) { i = j; render(); const h = document.getElementById("qtext"); if (h) h.focus(); window.scrollTo({ top: root.offsetTop - 90, behavior: "smooth" }); }

  function answer(q, cid) {
    if (busy || q.picked != null) return;
    busy = true;
    post(root.dataset.answer, { question_id: q.id, choice_id: cid }).then(({ ok, d }) => {
      busy = false;
      if (!ok) { alertBox(d.error || "Couldn't save your answer. Check your connection and try again."); return; }
      Object.assign(q, d.question);
      render();
    }).catch(() => { busy = false; alertBox("Couldn't save your answer. Check your connection and try again."); });
  }

  function finish(btn) {
    if (busy) return;
    busy = true; btn.disabled = true; btn.textContent = "Scoring…";
    let tz = ""; try { tz = Intl.DateTimeFormat().resolvedOptions().timeZone || ""; } catch (e) {}
    post(root.dataset.finish, { tz, offset: -new Date().getTimezoneOffset() }).then(({ ok, d }) => {
      if (ok && d.redirect) { window.location.href = d.redirect; return; }
      busy = false; btn.disabled = false; btn.textContent = "See my score";
      alertBox(d.error || "Couldn't submit. Try again.");
    }).catch(() => { busy = false; btn.disabled = false; btn.textContent = "See my score"; alertBox("Couldn't submit. Check your connection and try again."); });
  }

  function alertBox(msg) {
    const card = root.querySelector(".qcard");
    let a = card && card.querySelector(".alert");
    if (!a && card) { a = el("p", { class: "alert", role: "alert" }); card.append(a); }
    if (a) a.textContent = msg;
  }

  fetch(root.dataset.state, { credentials: "same-origin" }).then(r => r.json()).then(d => {
    if (d.submitted) { window.location.reload(); return; }
    qs = d.questions;
    const first = qs.findIndex(q => q.picked == null);
    i = first === -1 ? qs.length - 1 : first;
    render();
  }).catch(() => root.replaceChildren(el("div", { class: "qcard" }, el("p", { class: "alert" }, "Couldn't load the quiz. Refresh the page."))));
})();
