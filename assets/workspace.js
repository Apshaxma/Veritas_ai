const $ = (id) => document.getElementById(id);
const tabs = [...document.querySelectorAll("[data-tab]")];
let session = null,
  tab = "workspace",
  timer;
function el(tag, text, parent) {
  const n = document.createElement(tag);
  n.textContent = text;
  parent.append(n);
  return n;
}
function link(label, url, parent) {
  const a = el("a", label, parent);
  a.href = url;
  return a;
}
async function api(url, method = "GET", body) {
  const r = await fetch(url, {
    method,
    headers: { "Content-Type": "application/json" },
    body: body ? JSON.stringify(body) : undefined,
  });
  const data = await r.json();
  if (!r.ok)
    throw Error(
      typeof data.detail === "string"
        ? data.detail
        : "Check the required fields and limits.",
    );
  return data;
}
async function historyList() {
  const h = $("history");
  h.replaceChildren(new Option("New research", ""));
  for (const x of await api("/sessions")) h.add(new Option(x.question, x.id));
  h.value = session?.id || "";
}
function error(e) {
  $("status").textContent = e.message;
}
function route(t) {
  tab = t;
  render().catch(error);
}
function card(parent, title) {
  const a = el("article", "", parent);
  el("h2", title, a);
  return a;
}
function metric(p, label, value) {
  const n = el("div", "", p);
  n.className = "metric";
  el("small", label, n);
  el("strong", value, n);
}
async function render() {
  const s = session?.state,
    p = s?.plan,
    d = $("detail");
  d.replaceChildren();
  for (const b of tabs) {
    b.classList.toggle("active", b.dataset.tab === tab);
    b.setAttribute("aria-current", b.dataset.tab === tab ? "page" : "false");
  }
  $("title").textContent = tabs.find((b) => b.dataset.tab === tab).textContent;
  $("status").textContent = session
    ? session.status +
      " · " +
      (s.next_node === "__end__" ? "finished" : s.next_node)
    : "Ready to plan";
  $("workspace").hidden = tab !== "workspace";
  d.hidden = tab === "workspace";
  $("planbox").hidden = !s;
  if (tab === "workspace") {
    $("metrics").replaceChildren();
    if (!s) return;
    for (const id of ["requirements", "expected", "constraints"])
      $(id).value = p[id];
    $("objective").value = p.objective;
    $("subs").value = p.subquestions.join("\n");
    $("queries").value = p.queries.join("\n");
    const editable = ["draft", "approved"].includes(session.status);
    for (const id of [
      "objective",
      "subs",
      "queries",
      "requirements",
      "expected",
      "constraints",
    ])
      $(id).disabled = !editable;
    $("execute").disabled =
      !editable &&
      !["cancelled", "interrupted", "failed"].includes(session.status);
    $("execute").textContent = editable ? "Approve and run" : "Resume run";
    $("cancel").disabled = session.status !== "running";
    $("delete").disabled = session.status === "running";
    for (const [k, v] of [
      ["Search requests", s.searched.length],
      ["Model calls", s.model_calls],
      ["Captured sources", s.sources.length],
      ["Elapsed time", s.elapsed.toFixed(3) + " s"],
    ])
      metric($("metrics"), k, v);
    return;
  }
  if (tab === "evaluation") {
    for (const r of (await api("/evaluation")).filter(
      (x) => x.split === "final",
    )) {
      const a = card(
        d,
        {
          A: "Sequential proxy",
          B: "Structured research",
          C: "Bounded follow-up",
        }[r.config],
      );
      el("small", "Recorded final set · " + r.cases + " cases", a);
      const m = el("div", "", a);
      m.className = "metrics";
      for (const [k, v] of [
        ["Valid citations", r.valid + " / " + r.claims],
        ["Gold-supported claims", r.correct + " / " + r.claims],
        ["Required evidence", r.covered + " / " + r.required],
        ["Median latency", r.median_ms + " ms"],
      ])
        metric(m, k, v);
    }
    return;
  }
  if (!s) {
    el("p", "Select a session to inspect its research.", d);
    return;
  }
  if (tab === "sources") {
    for (const x of s.sources) {
      const a = card(d, x.title);
      a.id = "src-" + x.key;
      link("Original source", x.url, a);
      el(
        "p",
        [
          x.publisher || "Unknown publisher",
          x.published || "Undated",
          x.kind,
        ].join(" · "),
        a,
      );
      if (x.duplicate_of) el("p", "Duplicates " + x.duplicate_of, a);
      el("blockquote", x.content.slice(0, 600), a);
      const det = el("details", "", a);
      el("summary", "Source assessment", det);
      for (const [k, v] of Object.entries(x.assessment))
        el("p", k + " · " + (v || "Unknown"), det);
    }
  }
  if (tab === "evidence") {
    for (const e of s.evidence) {
      const a = card(d, e.subquestion);
      a.id = e.id;
      el("small", e.id + " · characters " + e.start + "–" + e.end, a);
      el("blockquote", e.excerpt, a);
      const c = s.claims.find((x) => x.evidence === e.id);
      el("p", c ? c.id + " · " + c.status : a.id, a);
      const b = el("button", "Inspect source", a);
      b.onclick = async () => {
        await show("sources");
        $("src-" + e.source)?.scrollIntoView();
      };
    }
    for (const q of s.missing) el("p", "Insufficient evidence · " + q, d);
    for (const g of s.disputes) el("p", "Disputed · " + g.join(" / "), d);
  }
  if (
    tab === "report" &&
    s.report.question &&
    ["complete", "partial"].includes(session.status)
  ) {
    const r = s.report,
      a = card(d, r.question);
    for (const [k, v] of [
      ["Executive summary", r.summary],
      ["Scope and methodology", r.methodology],
    ]) {
      el("h3", k, a);
      el("p", v, a);
    }
    el("h3", "Key findings", a);
    for (const c of r.findings) {
      el("blockquote", c.text, a);
      const b = el("button", c.evidence, a);
      b.onclick = async () => {
        await show("evidence");
        $(c.evidence)?.scrollIntoView();
      };
    }
    for (const [k, v] of [
      ["Analysis", r.analysis],
      [
        "Conflicting evidence",
        r.conflicts.map((x) => x.join(" / ")).join("\n") || "None detected",
      ],
      ["Limitations", r.limitations.join("\n")],
      ["Unanswered questions", r.unanswered.join("\n") || "None identified"],
      ["Conclusion", r.conclusion],
    ]) {
      el("h3", k, a);
      el("p", v, a);
    }
    el("h3", "References", a);
    for (const x of r.references) {
      const line = el("p", "", a);
      link(x.title, x.url, line);
      el("small", " · retrieved " + x.retrieved, line);
    }
    const actions = el("div", "", a);
    actions.className = "actions";
    for (const ext of ["md", "html", "json"])
      link(
        "Export " + ext.toUpperCase(),
        "/sessions/" + session.id + "/export/" + ext,
        actions,
      );
  }
  if (!d.childElementCount)
    el("p", "No records available for this session yet.", d);
}
async function show(t) {
  tab = t;
  await render();
}
async function select(id) {
  clearTimeout(timer);
  session = id ? await api("/sessions/" + id) : null;
  await render();
  if (session?.status === "running")
    timer = setTimeout(() => select(id).catch(error), 400);
}
tabs.forEach((b) => (b.onclick = () => route(b.dataset.tab)));
$("history").onchange = () => select($("history").value).catch(error);
$("create").onsubmit = async (e) => {
  e.preventDefault();
  try {
    session = await api("/sessions", "POST", {
      question: $("question").value,
      scope: $("scope").value,
      search: $("search").value,
      model: $("model").value,
      investigation: $("investigation").value,
      rounds: Number($("rounds").value),
      searches: Number($("budget").value),
    });
    await historyList();
    await select(session.id);
    $("planbox").scrollIntoView({ behavior: "smooth" });
  } catch (e) {
    error(e);
  }
};
$("execute").onclick = async () => {
  try {
    const base = "/sessions/" + session.id;
    if (["draft", "approved"].includes(session.status))
      await api(base + "/plan", "PUT", {
        ...session.state.plan,
        objective: $("objective").value,
        subquestions: $("subs").value.split("\n"),
        requirements: $("requirements").value,
        expected: $("expected").value,
        constraints: $("constraints").value,
        queries: $("queries").value.split("\n"),
      });
    await api(base + "/execute", "POST");
    await select(session.id);
  } catch (e) {
    error(e);
  }
};
$("cancel").onclick = async () => {
  try {
    await api("/sessions/" + session.id + "/cancel", "POST");
    await select(session.id);
  } catch (e) {
    error(e);
  }
};
$("delete").onclick = async () => {
  if (confirm("Delete this session and its evidence?"))
    try {
      await api("/sessions/" + session.id, "DELETE");
      await select("");
      await historyList();
    } catch (e) {
      error(e);
    }
};
historyList().then(render).catch(error);
