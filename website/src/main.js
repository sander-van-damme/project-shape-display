import { marked } from "marked";
import DOMPurify from "dompurify";
const main = document.querySelector("main"),
  nav = document.querySelector("nav");
const source =
  "https://github.com/sander-van-damme/project-shape-display/blob/main/";
const esc = (s) =>
  String(s)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll('"', "&quot;");
const stem = (name) => name.split("/").pop().replace(/\.md$/, "");
const label = (name) => stem(name).replaceAll("-", " ");
const thumb = (name) => files[name].replace(/\.stl$/, ".webp");
const pathLink = (id, file = "") =>
  "#" + encodeURIComponent(id) + (file ? "|" + encodeURIComponent(file) : "");
let records, files, current, rows, parts, dispose;
const owners = new Map();
const categories = [
  "Designs",
  "Experiments",
  "Parts",
  "Print packs",
  "Engineering",
];
function groupFiles(r) {
  return [r.id, ...(r.related || [])]
    .flatMap((id) => [id, ...(records[id].packs || [])])
    .flatMap((id) => records[id].files);
}
function stls(r) {
  return groupFiles(r).filter((p) => p.endsWith(".stl"));
}
function preview(r) {
  const models = stls(r);
  return (
    models.find((p) => p.endsWith("/mechanical.stl")) ||
    models.find((p) => p.endsWith("/pin.stl")) ||
    models.find((p) => !p.includes("archive/")) ||
    models[0]
  );
}
function card(name, id) {
  return `<a class="card" href="${pathLink(id, name)}"><img loading="lazy" src="${thumb(name)}" alt=""><b>${esc(stem(name))}</b><small>${esc(id.startsWith("20") ? records[id].title : id)}</small></a>`;
}
function list(group, query) {
  const models = group === "Parts";
  main.innerHTML = `<section class="library"><div class="line"><h1>${group}</h1><input type="search" placeholder="Search title or ID" aria-label="Search"><span id="count"></span></div><div id="results"></div></section>`;
  const input = main.querySelector("input"),
    results = document.querySelector("#results");
  input.value = query;
  function update() {
    const q = input.value.toLowerCase().trim().replaceAll("-", " ");
    let data = models ? parts : rows.filter((r) => r.group === group);
    data = data.filter((r) =>
      [r.id, r.title, r.status, r.name || ""]
        .join(" ")
        .toLowerCase()
        .replaceAll("-", " ")
        .includes(q),
    );
    document.querySelector("#count").textContent = data.length;
    results.className = models ? "grid" : "";
    results.innerHTML =
      data
        .map((r) => {
          if (models) return card(r.name, r.id);
          const image = preview(r),
            id = group === "Print packs" ? r.id.slice(0, 10) : r.id;
          return `<a class="entry" href="${pathLink(r.id)}">
        <small>${esc(id.includes("-") && !/^[A-Z]|^20/.test(id) ? "Project" : id)}</small>
        <div><b>${esc(r.title)}</b>${group === "Designs" && r.summary ? "<p>" + esc(r.summary) + "</p>" : ""}</div>
        ${image ? '<img loading="lazy" alt="" src="' + thumb(image) + '">' : "<span></span>"}
        <small>${esc(r.id === current ? "Current" : r.status)}</small></a>`;
        })
        .join("") || "<p>No matches</p>";
  }
  input.oninput = () => {
    history.replaceState(null, "", pathLink(group, input.value));
    update();
  };
  update();
}
async function documentView(el, path, id) {
  el.textContent = "Loading…";
  try {
    const res = await fetch(files[path]);
    if (!res.ok) throw Error(path);
    const md = (await res.text()).replace(/^---\n[\s\S]*?\n---\n/, "");
    el.innerHTML = DOMPurify.sanitize(marked.parse(md), {
      USE_PROFILES: { html: true },
    });
    for (const node of el.querySelectorAll("a[href],img[src]")) {
      const attr = node.tagName === "A" ? "href" : "src",
        link = node.getAttribute(attr);
      if (/^(https?:|mailto:)/i.test(link)) continue;
      const u = new URL(link, "https://archive.invalid/" + path);
      const target = decodeURIComponent(u.pathname.slice(1));
      const owner = owners.get(target) || id;
      const local = files[target];
      let dest = local || source + target;
      if (local && /\.(md|stl)$/.test(target)) dest = pathLink(owner, target);
      node.setAttribute(attr, dest);
    }
  } catch {
    el.innerHTML =
      '<a href="' + source + path + '">Open original on GitHub ↗</a>';
  }
}
async function detail(r, selected) {
  const all = groupFiles(r),
    models = stls(r);
  const part =
    selected.endsWith(".stl") && models.includes(selected) ? selected : "";
  const mode = part ? "" : r.motion;
  const mesh = part || (!mode && preview(r));
  const docs = all.filter((p) => p.endsWith(".md") && !p.endsWith("AGENTS.md"));
  const doc = docs.includes(selected) ? selected : r.path;
  const packs = [
    ...(r.packs || []),
    ...(r.related || []).flatMap((k) => records[k].packs || []),
  ];
  const refs = [
    ...new Set([
      ...r.refs,
      ...(r.related || []),
      ...rows
        .filter((x) => x.refs.includes(r.id) && x.group !== "Print packs")
        .map((x) => x.id),
    ]),
  ];
  const packView = r.group === "Print packs";
  const id = packView ? r.id.slice(0, 10) : r.id;
  const context =
    r.summary ||
    (packView ? r.refs.map((k) => records[k].summary).find(Boolean) : "");
  const jobs = all.filter((p) => p.endsWith(".3mf"));
  const title = part ? stem(part) : r.title;
  const docName = (p) =>
    p === r.path
      ? r.title
      : (p.startsWith("owner-print-tests/") && packs.length > 1
          ? p.split("/")[1].slice(11) + " / "
          : "") + label(p);
  document.title = title + " · Shape Display";
  main.innerHTML = `
    <div class="title"><div><a class="meta" href="${pathLink(r.group)}">${r.group}</a> / <a class="meta" href="${pathLink(r.id)}">${esc(id)}</a>${r.status ? "　·　" + esc(r.id === current ? "Current" : r.status) : ""}</div>
    <a class="meta" href="${source + r.path}">Source ↗</a></div>
    <div class="${mesh || mode ? "feature" : ""}">
      ${mesh || mode ? '<section id="viewer"></section>' : ""}
      <section class="info"><h1>${esc(title)}</h1>
      ${part ? '<a href="' + pathLink(r.id) + '">← ' + esc(r.title) + "</a>" : ""}
      ${context ? "<p>" + esc(context) + "</p>" : ""}
      ${r.evidence ? '<p class="note">' + esc(r.evidence) + "</p>" : ""}
      ${mode === "bank" ? '<small>5.08 mm pitch　/　8 mm stroke</small><p class="fine">Ideal grip at −37 mm motor offset. Motor envelope shown with frame. Manual hardware and rails omitted.</p>' : ""}
      ${mesh ? '<a class="download" href="' + files[mesh] + '" download="' + stem(mesh) + '">↓ Download STL</a>' : ""}
      ${models.length ? '<select id="models" aria-label="Component"><option value="">' + (r.motion ? "Moving assembly" : "Browse " + models.length + " parts") + "</option>" + models.map((p) => '<option value="' + esc(p) + '" ' + (mesh === p ? "selected" : "") + ">" + esc(stem(p)) + " · " + esc(p.split("/")[1]) + "</option>").join("") + "</select>" : ""}
      ${packs.map((k) => '<a class="pack" href="' + pathLink(k) + '">' + esc(records[k].title) + " <small>" + records[k].status + " ↗</small></a>").join("")}
      ${r.archive ? '<a class="download" href="' + r.archive + '" download>↓ Complete pack (.zip)</a>' : ""}
      ${jobs.length ? "<details><summary>Print files (" + jobs.length + ")</summary>" + jobs.map((p) => '<a class="file" href="' + files[p] + '" download="' + stem(p) + '">' + esc(stem(p)) + " ↓</a>").join("") + "</details>" : ""}
      </section>
    </div>
    <div class="tabs"></div><section id="content"></section>`;
  const modelSelect = document.querySelector("#models");
  if (modelSelect)
    modelSelect.onchange = () =>
      (location.hash = pathLink(r.id, modelSelect.value));
  const content = document.querySelector("#content"),
    tabs = document.querySelector(".tabs");
  function tab(text, fn) {
    const button = document.createElement("button");
    button.textContent = text;
    tabs.append(button);
    button.onclick = () => {
      tabs
        .querySelectorAll("button")
        .forEach((b) => b.classList.toggle("on", b === button));
      content.replaceChildren();
      fn();
    };
    return button;
  }
  const notes = tab("Notes", () => {
    content.innerHTML =
      '<div class="reading"><aside></aside><article></article></div>';
    const aside = content.querySelector("aside");
    function open(p) {
      aside
        .querySelectorAll("button")
        .forEach((b) => b.classList.toggle("on", b.dataset.path === p));
      const el = document.createElement("article");
      content.querySelector("article").replaceWith(el);
      documentView(el, p, r.id);
    }
    for (const p of docs) {
      const b = document.createElement("button");
      b.textContent = docName(p);
      b.dataset.path = p;
      b.onclick = () => open(p);
      aside.append(b);
    }
    open(doc);
  });
  let gallery;
  if (models.length)
    gallery = tab("Parts · " + models.length, () => {
      content.innerHTML =
        '<div class="grid">' +
        models.map((p) => card(p, r.id)).join("") +
        "</div>";
    });
  if (refs.length)
    tab("Related · " + refs.length, () => {
      content.innerHTML = refs
        .map(
          (k) =>
            '<a class="file" href="' +
            pathLink(k) +
            '">' +
            esc(k) +
            "　" +
            esc(records[k].title) +
            "</a>",
        )
        .join("");
    });
  tab("Files", () => {
    content.innerHTML = all
      .map(
        (p) =>
          '<a class="file" href="' +
          (files[p] || source + p) +
          '">' +
          esc(p) +
          "</a>",
      )
      .join("");
  });
  (gallery && !selected.endsWith(".md") && (mode || part)
    ? gallery
    : notes
  ).click();
  if (selected.endsWith(".md") && selected !== r.path) tabs.scrollIntoView();
  if (mode || mesh) {
    const target = document.querySelector("#viewer");
    const { viewer } = await import("./viewer.js");
    if (!target.isConnected) return;
    const lookup = (n) =>
      files[
        models.find(
          (p) =>
            p.endsWith("/" + n + ".stl") &&
            p.includes(
              mode === "bank" ? "central-cone-bank" : "microstepper-screw-pin",
            ),
        )
      ];
    dispose = viewer(target, mode, lookup, files[mesh]);
  }
}
function route() {
  dispose?.();
  dispose = null;
  window.scrollTo(0, 0);
  const [key, arg = ""] = location.hash
    .slice(1)
    .split("|")
    .map(decodeURIComponent);
  const r = records[key] || records[current];
  nav.innerHTML = ["Current", ...categories]
    .map(
      (name) =>
        '<a class="' +
        ((
          name === "Current"
            ? !key || key === "home" || key === current
            : name === key ||
              (key !== current && key in records && name === r.group)
        )
          ? "active"
          : "") +
        '" href="' +
        pathLink(name === "Current" ? "home" : name) +
        '">' +
        name +
        "</a>",
    )
    .join("");
  if (categories.includes(key)) {
    document.title = key + " · Shape Display";
    list(key, arg);
  } else detail(r, arg);
}
fetch("./catalogue.json")
  .then((res) => res.json())
  .then((data) => {
    ({ records, files, current } = data);
    rows = Object.values(records).sort((a, b) => b.id.localeCompare(a.id));
    parts = [];
    for (const r of rows)
      for (const name of r.files) {
        owners.set(name, r.id);
        if (name.endsWith(".stl")) parts.push({ ...r, name });
      }
    route();
    window.addEventListener("hashchange", route);
  })
  .catch((e) => {
    main.textContent = "Unable to load the library.";
    console.error(e);
  });
