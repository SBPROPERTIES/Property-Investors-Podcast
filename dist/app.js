"use strict";
const { ch, vid, co, feature, topics, guides, creatorPaths, modes, curated } =
  window.PIP;
const $ = (s) => document.querySelector(s),
  $$ = (s) => Array.from(document.querySelectorAll(s));
const { root: R, page } = document.body.dataset;
const esc = (s) =>
  String(s).replace(
    /[&<>"']/g,
    (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        c
      ],
  );
const shapes = {
  search: "M21 21l-5-5 M18 10.5a7.5 7.5 0 1 1-15 0 7.5 7.5 0 1 1 15 0",
  bookmark: "M6 3h12a1 1 0 0 1 1 1v17l-7-4-7 4V4a1 1 0 0 1 1-1Z",
  home: "M3 10l9-8 9 8v10a1 1 0 0 1-1 1h-5v-8H9v8H4a1 1 0 0 1-1-1Z",
  wave: "M2 10v4m4-8v12M10 2v20m4-16v12m4-10v8m4-6v4",
  menu: "M3 6h18M3 12h18M3 18h18",
  play: "M6 4L20 12 6 20Z",
  prev: "M15 5l-7 7 7 7",
  next: "M9 5l7 7-7 7",
  down: "M6 9l6 6 6-6",
  grid: "M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z",
  list: "M3 5h4v4H3zM3 15h4v4H3zM11 7h10M11 17h10",
  clock: "M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0 M12 7v5l3 2",
  close: "M5 5l14 14M5 19L19 5",
  check: "M4 12l5 5L20 6",
  plus: "M5 12h14M12 5v14",
  filter: "M3 6h4m4 0h10M3 17h10m4 0h4M7 4h4v4H7zM13 15h4v4h-4z",
  short:
    "M12 11 7 8a3 3 0 0 1 0-4l7-2q5-1 5 4l-4 4 3 3q3 4-2 6l-7 3q-6 0-4-6l4-3Z",
  share:
    "M8 11l8-5M8 13l8 5M8 12a3 3 0 1 1-6 0 3 3 0 1 1 6 0M22 5a3 3 0 1 1-6 0 3 3 0 1 1 6 0M22 19a3 3 0 1 1-6 0 3 3 0 1 1 6 0",
  sort: "M3 6h18M3 12h13M3 18h8",
  pin: "M19 10c0 5-7 12-7 12S5 15 5 10a7 7 0 1 1 14 0 M14 10a2 2 0 1 1-4 0 2 2 0 1 1 4 0",
  flame: "M12 2c2 5-4 7-2 11 2-1 4-3 5-5 9 8 2 14-3 14-8 0-11-9 0-20Z",
};
const icon = (k) =>
  `<svg class="ico" aria-hidden="true" viewBox="0 0 24 24" fill="${k === "play" ? "currentColor" : "none"}" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"><path d="${shapes[k]}"/></svg>`;
$$("[data-icon]").forEach((x) => (x.outerHTML = icon(x.dataset.icon)));
let timer;
function toast(msg) {
  const t = $("#toast");
  t.textContent = msg;
  t.classList.add("on");
  clearTimeout(timer);
  timer = setTimeout(() => t.classList.remove("on"), 2400);
}
const def = { saved: [], following: [], firms: [], recent: [], view: "grid" };
let state = { ...def };
try {
  state = { ...def, ...JSON.parse(localStorage.getItem("pip-v1") || "{}") };
} catch {}
function store() {
  try {
    localStorage.setItem("pip-v1", JSON.stringify(state));
  } catch {
    toast("Changes will last until you leave this page.");
  }
}
const active = (k, id) => state[k].includes(String(id));
function toggle(k, id) {
  const remove = active(k, id);
  state[k] = remove ? state[k].filter((i) => i !== id) : [id, ...state[k]];
  toast(
    k === "following"
      ? remove
        ? "Channel unfollowed"
        : "Channel followed"
      : remove
        ? "Removed from saved"
        : "Added to saved",
  );
  store();
  sync();
}
function sync() {
  $$("[data-toggle]").forEach((b) => {
    const { toggle: k, id } = b.dataset,
      on = active(k, id),
      follow = k === "following";
    b.setAttribute("aria-pressed", on);
    b.setAttribute(
      "aria-label",
      follow ? (on ? "Unfollow" : "Follow") : on ? "Remove from saved" : "Save",
    );
    b.innerHTML =
      icon(follow ? (on ? "check" : "plus") : "bookmark") +
      (b.classList.contains("btn")
        ? follow
          ? on
            ? "Following"
            : "Follow"
          : on
            ? "Saved"
            : "Save"
        : "");
  });
  $(".saved").classList.toggle(
    "has",
    state.saved.length + state.firms.length > 0,
  );
}
function save(id, k = "saved", full = false) {
  return `<button class="${full ? "btn secondary" : "saveIcon"}" data-toggle="${k}" data-id="${esc(id)}" aria-label="Save">${icon("bookmark")}</button>`;
}
const fmt = new Intl.DateTimeFormat("en-GB", {
  day: "numeric",
  month: "short",
  year: "numeric",
  timeZone: "Europe/London",
});
const date = (v) => fmt.format(new Date(v.d));
const views = (v) =>
  new Intl.NumberFormat("en-GB", {
    notation: "compact",
    maximumFractionDigits: 1,
  }).format(v.v) + " views";
const thumb = (v) =>
  v.local
    ? R + "assets/thumbs/" + v.id + ".webp"
    : "https://i.ytimg.com/vi/" + v.id + "/mqdefault.jpg";
const avatar = (i) =>
  `<img src="${R}assets/channels/${i}.webp" class="avatar" alt="">`;
const url = (v) => R + "watch/" + v.id + "/";
const match = (str, q) =>
  q
    .trim()
    .toLowerCase()
    .split(/\s+/)
    .every((x) => str.toLowerCase().includes(x));
const byId = (id) => vid.find((v) => v.id === id);
function card(v) {
  return `<div class="video"><div class="poster"><a href="${url(v)}" data-play="${v.id}" aria-label="Play ${esc(v.t)}"><img loading="lazy" alt="" src="${thumb(v)}"><span class="play">${icon("play")}</span>${curated.includes(v.id) ? '<span class="note-flag">Episode notes</span>' : ""}${v.l || v.s ? `<span class="time">${v.l || "Short"}</span>` : ""}</a>${save(v.id)}</div><div class="details"><a class="author" href="${R}${creatorPaths[v.c]}/" aria-label="${esc(ch[v.c][0])}">${avatar(v.c)}</a><div><a class="vtitle" href="${url(v)}">${esc(v.t)}</a><a class="cname" href="${R}${creatorPaths[v.c]}/">${esc(ch[v.c][0])}</a><div class="meta">${views(v)}<em></em>${date(v)}</div></div></div></div>`;
}
const empty = (msg, link = "") =>
  `<div class="empty"><h3>${msg}</h3>${link}</div>`;
const dialog = $("#dialog");
const closeBtn = `<button class="close" aria-label="Close" data-close>${icon("close")}</button>`;
function openDialog(html, cls = "") {
  dialog.className = cls;
  dialog.innerHTML = html;
  if (!dialog.open) dialog.showModal();
  dialog.scrollTop = 0;
  sync();
}
dialog.onclose = () => {
  dialog.innerHTML = "";
};
dialog.addEventListener("click", (ev) => {
  if (
    (ev.target === dialog &&
      ev.target.getBoundingClientRect().top > ev.clientY) ||
    (ev.target === dialog &&
      (ev.clientX < dialog.getBoundingClientRect().left ||
        ev.clientX > dialog.getBoundingClientRect().right ||
        ev.clientY > dialog.getBoundingClientRect().bottom))
  )
    dialog.close();
});
function embed(v) {
  return `<iframe src="https://www.youtube-nocookie.com/embed/${v.id}?autoplay=1&playsinline=1&rel=0" title="${esc(v.t)}" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>`;
}
function watchTools(v) {
  return `<div class="buttons">${save(v.id, "saved", true)}<button class="btn" data-copy="${v.id}">${icon("share")}Share</button><a class="btn" href="https://www.youtube.com/watch?v=${v.id}" target="_blank" rel="noopener">Watch on YouTube</a>${save(v.c, "following", true)}</div>`;
}
function logPlay(v) {
  state.recent = [v.id, ...state.recent.filter((id) => id !== v.id)].slice(
    0,
    30,
  );
  store();
}
function play(v) {
  logPlay(v);
  const next =
    vid.find((x) => x.c === v.c && x.id !== v.id && x.s === v.s) ||
    vid.find((x) => x.c === v.c && x.id !== v.id);
  openDialog(
    `<div class="line modalHead"><a class="by" href="${R}${creatorPaths[v.c]}/">${avatar(v.c)}${esc(ch[v.c][0])}</a>${closeBtn}</div><div class="frame">${embed(v)}</div><div class="inner"><h2><a href="${url(v)}">${esc(v.t)}</a></h2><p>${views(v)} · ${date(v)}</p>${watchTools(v)}${curated.includes(v.id) ? `<a class="textlink noteslink" href="${url(v)}">Read the episode notes and worked example</a>` : ""}${next ? `<a class="upnext" href="${url(next)}" data-play="${next.id}"><img alt="" src="${thumb(next)}"><div><div class="kicker">Up next</div>${esc(next.t)}</div></a>` : ""}<a class="referral" rel="sponsored" href="${referral("player")}">Selling in Scotland? Get an offer from SB Properties</a></div>`,
    "player",
  );
}
function referral(placement) {
  return (
    "https://sbproperties.uk/?utm_source=propertyinvestorspodcast.com&utm_medium=referral&utm_campaign=scotland_property&utm_content=" +
    placement +
    "#contact"
  );
}
if (page === "watch") {
  const v = byId($(".watch").dataset.video);
  const player = $("#player iframe");
  const source = player.getAttribute("src");
  const jumps = $$("[data-time]");
  function seek(t, clicked = false) {
    if (!/^\d{1,5}$/.test(t) || !jumps.some((x) => x.dataset.time === t))
      return;
    player.src = source + "?start=" + t + (clicked ? "&autoplay=1" : "");
    for (const x of jumps) x.classList.toggle("current", x.dataset.time === t);
    if (clicked) {
      history.replaceState(null, "", "?t=" + t);
      $("#player").scrollIntoView({ block: "nearest" });
    }
  }
  for (const link of jumps)
    link.onclick = (ev) => {
      if (ev.shiftKey || ev.ctrlKey || ev.metaKey) return;
      ev.preventDefault();
      seek(link.dataset.time, true);
    };
  seek(new URLSearchParams(location.search).get("t"));
  $("#watchTools").innerHTML = watchTools(v);
  logPlay(v);
}
let slide = 0;
function hero() {
  const v = feature[slide];
  $("#hero").innerHTML =
    `<img class="scene" src="${R}assets/${v.pic}.webp" alt="" fetchpriority="high"><div class="copy"><div class="kicker">${icon("wave")} Featured video</div><h1>${esc(v.headline)}</h1><div class="by"><a href="${R}${creatorPaths[v.c]}/">${avatar(v.c)}${esc(ch[v.c][0])}</a><em></em>${date(v)}<em></em>${icon("clock")}${v.l}</div><div class="buttons"><a class="btn lime" href="${url(v)}" data-play="${v.id}">${icon("play")}Watch now</a>${save(v.id, "saved", true)}</div></div><div class="carousel"><div class="dots">${feature.map((x, i) => `<button data-slide="${i}" aria-label="Featured video ${i + 1}" aria-pressed="${slide === i}"></button>`).join("")}</div><button class="round" aria-label="Previous video" data-slide="${(slide + feature.length - 1) % feature.length}">${icon("prev")}</button><button class="round" aria-label="Next video" data-slide="${(slide + 1) % feature.length}">${icon("next")}</button></div>`;
  sync();
}
const opts = (arr) => arr.map((o) => `<option>${esc(o)}</option>`).join("");
const select = (id, label, os, ico = "") =>
  `<label class="select">${ico ? icon(ico) : ""}<select id="${id}" aria-label="${label}">${opts(os)}</select>${icon("down")}</label>`;
let tab = page === "shorts" ? "Shorts" : "All videos",
  limit = 12,
  order = "Newest",
  channel = "",
  duration = "",
  follow = false;
function feed() {
  $("#feed").innerHTML =
    `<div class="line feedHead"><h2>Explore videos</h2><div class="sort">${select("sort", "Sort videos", ["Newest", "Most viewed", "Oldest"], "sort")}<div class="views">${["grid", "list"].map((x) => `<button data-view="${x}" aria-label="${x} view">${icon(x)}</button>`).join("")}</div></div></div><div class="line topicbar"><div class="tabs">${["All videos", "Shorts", "With notes", ...topics.slice(0, 7)].map((x) => `<button class="chip" data-tab="${x}">${x === "Shorts" ? icon("short") : ""}${x}</button>`).join("")}</div><button class="chip" id="filter">${icon("filter")}Filters</button></div><div id="selected"></div><div id="videos" class="grid"></div><div id="more"></div>`;
  $("#sort").onchange = (ev) => {
    order = ev.target.value;
    updateFeed(true);
  };
  $("#filter").onclick = filters;
  updateFeed();
}
function filters() {
  openDialog(
    `<div class="line"><h2>Filter videos</h2>${closeBtn}</div><form id="form"><label>Channel<select name="channel"><option value="">All channels</option>${ch.map(([n], i) => `<option value="${i}">${esc(n)}</option>`).join("")}</select></label><label>Topic or format<select name="topic">${opts(["All videos", "Shorts", "With notes", ...topics])}</select></label><label>Length<select name="duration"><option value="">Any length</option>${opts(["Under 10 min", "10–30 min", "Over 30 min"])}</select></label><label class="checkbox"><input name="follow" type="checkbox"> Only channels I follow</label><div class="buttons"><button type="button" data-reset class="btn">Reset</button><button class="btn lime">Apply filters</button></div></form>`,
    "filters",
  );
  const f = $("#form"),
    els = f.elements;
  els.channel.value = channel;
  els.topic.value = tab;
  els.duration.value = duration;
  els.follow.checked = follow;
  f.onsubmit = (ev) => {
    ev.preventDefault();
    channel = els.channel.value;
    tab = els.topic.value;
    duration = els.duration.value;
    follow = els.follow.checked;
    dialog.close();
    updateFeed(true);
  };
}
function updateFeed(reset = false) {
  if (reset) limit = 12;
  let rows = vid.filter(
    (v) =>
      (tab === "Shorts"
        ? v.s
        : tab === "With notes"
          ? curated.includes(v.id)
          : tab === "All videos"
            ? !v.s
            : v.tags.includes(tab)) &&
      (channel === "" || v.c === +channel) &&
      (!follow || active("following", v.c)),
  );
  if (duration)
    rows = rows.filter((v) => {
      if (!v.l) return false;
      const n = v.l.split(":").reduce((a, b) => a * 60 + Number(b), 0);
      return duration === "Under 10 min"
        ? n < 600
        : duration === "10–30 min"
          ? n >= 600 && n <= 1800
          : n > 1800;
    });
  if (order === "Most viewed") rows.sort((a, b) => b.v - a.v);
  else
    rows.sort((a, b) => a.d.localeCompare(b.d) * (order === "Newest" ? -1 : 1));
  $$("[data-tab]").forEach((b) =>
    b.setAttribute("aria-pressed", b.dataset.tab === tab),
  );
  $$("[data-view]").forEach((b) =>
    b.setAttribute("aria-pressed", b.dataset.view === state.view),
  );
  const labels = [
    channel !== "" ? ch[+channel][0] : "",
    duration,
    follow ? "Following" : "",
    topics.slice(7).includes(tab) ? tab : "",
  ].filter(Boolean);
  $("#selected").innerHTML = labels.length
    ? `<button data-reset class="textlink">${esc(labels.join(" · "))} ×</button>`
    : "";
  $("#videos").className = "grid " + (state.view === "list" ? "aslist" : "");
  $("#videos").innerHTML =
    rows.slice(0, limit).map(card).join("") ||
    empty(
      "No videos match these filters.",
      '<button class="btn" data-reset>Reset filters</button>',
    );
  $("#more").innerHTML =
    rows.length > limit
      ? `<button id="load" class="btn">Load more ${icon("down")}</button>`
      : "";
  if ($("#load"))
    $("#load").onclick = () => {
      limit += 12;
      updateFeed();
    };
  sync();
}
if ($("#hero")) hero();
if ($("#feed")) feed();

const field = (id, text) =>
  `<label class="field">${icon("search")}<input id="${id}" type="search" aria-label="${text}" placeholder="${text}"></label>`;
const uniq = (arr) => [...new Set(arr)].sort();
const compareSet = new Set();
function company(row) {
  const [n, u, c, r, t] = row;
  return `<div class="company"><div class="line"><span class="kicker">${esc(c)}</span>${save(u, "firms")}</div><h3>${esc(n)}</h3><small>${icon("pin")}${esc(r)}</small><p>${esc(t)}</p><a class="textlink" target="_blank" rel="${row === co[0] ? "sponsored noopener" : "noopener"}" href="${row === co[0] ? referral("listing") : u}">${row === co[0] ? "Request an offer" : "Visit website"}</a>${page === "directory" ? `<label class="compare"><input type="checkbox" data-compare="${co.indexOf(row)}" ${compareSet.has(row) ? "checked" : ""}>Compare</label>` : ""}</div>`;
}
const param = new URLSearchParams(location.search);
if (page === "directory") {
  const regions = uniq(co.map((x) => x[3]));
  $("#directory").innerHTML =
    `<div class="fields">${field("q", "Search companies or services")}${select("cat", "Service", ["All services", ...uniq(co.map((x) => x[2]))])}${select("area", "Location", ["All locations", ...regions])}<button id="reset" class="btn">Reset</button></div><div class="comparebar"></div><p id="count" role="status"></p><div class="companies" id="results"></div>`;
  $("#q").value = param.get("q") || "";
  if (regions.includes(param.get("area"))) $("#area").value = param.get("area");
  function filter() {
    const rows = co.filter(
      (x) =>
        match(x.join(" "), $("#q").value) &&
        (!$("#cat").selectedIndex || x[2] === $("#cat").value) &&
        (!$("#area").selectedIndex ||
          x[3] === $("#area").value ||
          (x[3] === "England & Wales" &&
            ["England", "Wales"].includes($("#area").value)) ||
          (x[3] === "London" && $("#area").value === "England")),
    );
    $("#count").textContent = rows.length + " listings";
    $("#results").innerHTML =
      rows.map(company).join("") ||
      empty("No matching companies. Try another location.");
    sync();
  }
  $(".fields").oninput = filter;
  $("#reset").onclick = () => {
    $("#q").value = "";
    $("#cat").selectedIndex = $("#area").selectedIndex = 0;
    filter();
  };
  filter();
}
function creator(i) {
  return `<div class="creator"><a href="${R}${creatorPaths[i]}/">${avatar(i)}<b>${esc(ch[i][0])}</b></a>${save(i, "following", true)}</div>`;
}
function channels() {
  const ci = param.get("c");
  if (ci !== null && /^\d+$/.test(ci) && ch[+ci]) {
    const i = +ci;
    $(".intro").innerHTML =
      `<a class="textlink" href="${R}channels/">All channels</a><h1>${esc(ch[i][0])}</h1><div class="buttons">${avatar(i)}${save(i, "following", true)}<a class="btn" href="https://www.youtube.com/channel/${ch[i][1]}">Visit YouTube</a></div>`;
    $("#channels").innerHTML =
      '<div class="grid">' +
      vid
        .filter((v) => v.c === i)
        .map(card)
        .join("") +
      "</div>";
    return;
  }
  $("#channels").innerHTML =
    `<div class="fields">${field("cq", "Find a channel")}${select("scope", "Channels", ["All channels", "Following"])}</div><div class="companies" id="channelList"></div>`;
  function render() {
    const rows = ch
      .map((c, i) => i)
      .filter(
        (i) =>
          match(ch[i][0], $("#cq").value) &&
          (!$("#scope").selectedIndex || active("following", i)),
      )
      .sort((a, b) => ch[a][0].localeCompare(ch[b][0]));
    $("#channelList").innerHTML =
      rows.map(creator).join("") || empty("No matching channels.");
    sync();
  }
  $(".fields").oninput = render;
  render();
}
if (page === "channels") channels();
let lib = "Videos";
function library() {
  const tabs = ["Videos", "Companies", "Following", "Recently opened"];
  const content =
    lib === "Videos" || lib === "Recently opened"
      ? state[lib === "Videos" ? "saved" : "recent"]
          .map(byId)
          .filter(Boolean)
          .map(card)
          .join("")
      : lib === "Companies"
        ? co
            .filter((x) => active("firms", x[1]))
            .map(company)
            .join("")
        : state.following
            .filter((i) => ch[i])
            .map(creator)
            .join("");
  $("#library").innerHTML =
    `<div class="tabs">${tabs.map((t) => `<button class="chip" data-lib="${t}" aria-pressed="${lib === t}">${t}</button>`).join("")}</div><div class="${lib === "Companies" || lib === "Following" ? "companies" : "grid"}">${content || empty("Nothing here yet", `<a class="btn" href="${R}${lib === "Companies" ? "directory/" : lib === "Following" ? "channels/" : ""}">Browse ${lib === "Companies" ? "directory" : lib === "Following" ? "channels" : "videos"}</a>`)}</div>`;
  sync();
}
if (page === "saved") library();
function search() {
  openDialog(
    `<div class="line">${field("query", "Search videos, channels, companies and guides")}${closeBtn}</div><div id="found"></div>`,
    "searchbox",
  );
  const q = $("#query");
  q.focus();
  q.oninput = () => {
    const term = q.value;
    if (!term.trim()) {
      $("#found").innerHTML =
        '<h3>Explore topics</h3><div class="tabs">' +
        topics
          .map((t) => `<button class="chip" data-search="${t}">${t}</button>`)
          .join("") +
        "</div>";
      return;
    }
    let results = "";
    function section(title, items) {
      if (items.length)
        results += `<h3>${title} (${items.length})</h3>${items.slice(0, 20).join("")}${items.length > 20 ? "<p>Showing the first 20. Refine your search for more specific results.</p>" : ""}`;
    }
    section(
      "Channels",
      ch
        .map((x, i) =>
          match(x[0], term)
            ? `<a href="${R}${creatorPaths[i]}/">${avatar(i)}${esc(x[0])}</a>`
            : "",
        )
        .filter(Boolean),
    );
    section(
      "Directory",
      co
        .filter((x) => match(x.join(" "), term))
        .map(
          (x) =>
            `<a href="${R}directory/?q=${encodeURIComponent(x[0])}">${esc(x[0])} · ${esc(x[2])}</a>`,
        ),
    );
    section(
      "Guides",
      guides
        .filter((x) => match(x.join(" "), term))
        .map((g) => `<a href="${R}${g[0]}/">${esc(g[2])}</a>`),
    );
    section(
      "Videos",
      vid
        .filter((v) =>
          match(v.t + " " + v.tags.join(" ") + " " + ch[v.c][0], term),
        )
        .map(
          (v) =>
            `<a href="${url(v)}" data-play="${v.id}"><img loading="lazy" alt="" src="${thumb(v)}"><span>${esc(v.t)}<small>${esc(ch[v.c][0])}</small></span></a>`,
        ),
    );
    $("#found").innerHTML =
      results || empty("No results. Try a channel name or topic.");
  };
  q.oninput();
}
$("#searchOpen").onclick = search;
$("#menu").onclick = () =>
  $("#menu").setAttribute("aria-expanded", $("#nav").classList.toggle("open"));
document.addEventListener("keydown", (ev) => {
  if (ev.key === "Escape") {
    $("#nav").classList.remove("open");
    $("#menu").setAttribute("aria-expanded", "false");
  }
  if (
    ev.key === "/" &&
    !dialog.open &&
    !/INPUT|SELECT|TEXTAREA/.test(ev.target.tagName)
  ) {
    ev.preventDefault();
    search();
  }
});
document.addEventListener("click", async (ev) => {
  const b = ev.target.closest("button,a");
  if (!b) return;
  const d = b.dataset;
  if ("close" in d) dialog.close();
  if (d.play && !ev.metaKey && !ev.ctrlKey && !ev.shiftKey) {
    ev.preventDefault();
    play(byId(d.play));
  }
  if (d.copy) {
    const dest =
      new URL(R + "watch/" + d.copy + "/", location.href).href +
      (page === "watch" &&
      $(".watch").dataset.video === d.copy &&
      /^\?t=\d+$/.test(location.search)
        ? location.search
        : "");
    try {
      await navigator.clipboard.writeText(dest);
      b.textContent = "Link copied";
      setTimeout(() => (b.innerHTML = icon("share") + "Share"), 1800);
    } catch {
      prompt("Copy video link", dest);
    }
  }
  if (d.toggle) {
    toggle(d.toggle, d.id);
    if (page === "saved") library();
    if (d.toggle === "following" && follow && $("#feed")) updateFeed();
    if ($("#scope")?.selectedIndex) $(".fields").oninput();
  }
  if (d.slide) {
    slide = +d.slide;
    hero();
    if (ev.detail === 0) $("#hero [aria-pressed=true]").focus();
  }
  if (d.tab) {
    tab = d.tab;
    updateFeed(true);
  }
  if (d.view) {
    state.view = d.view;
    store();
    updateFeed();
  }
  if (d.lib) {
    lib = d.lib;
    library();
  }
  if (d.search) {
    $("#query").value = d.search;
    $("#query").oninput();
  }
  if ("reset" in d) {
    tab = "All videos";
    duration = channel = "";
    follow = false;
    dialog.close();
    updateFeed(true);
  }
  if (
    b.id === "clear" &&
    confirm(
      "Remove all saved items, history and preferences from this browser?",
    )
  ) {
    localStorage.removeItem("pip-v1");
    location.reload();
  }
});
document.addEventListener(
  "error",
  (ev) => {
    const img = ev.target;
    if (img.tagName === "IMG" && !img.dataset.failed) {
      img.dataset.failed = "1";
      img.src =
        R +
        "assets/" +
        (img.classList.contains("avatar") ? "mark.svg" : "london.webp");
    }
  },
  true,
);
sync();

const calculations = {
  flip: [
    "Flip profit",
    {
      price: ["Purchase price (£)", 110000],
      works: ["Works and contingency (£)", 25000],
      extra: ["Taxes, fees & other costs (£)", 12000],
      cost: ["Monthly holding costs (£)", 800],
      wait: ["Project length in months", 6],
      resale: ["Expected sale price (£)", 170000],
      goal: ["Target profit (£)", 15000],
    },
  ],
  rental: [
    "Buy to let",
    {
      price: ["Purchase price (£)", 120000],
      rent: ["Monthly rent (£)", 900],
      deposit: ["Deposit (£)", 30000],
      rate: ["Interest rate (%)", 5],
      voids: ["Empty months per year", 1],
      fee: ["Management (%)", 10],
      cost: ["Other monthly costs (£)", 140],
      extra: ["Purchase taxes, fees & works (£)", 13000],
    },
  ],
  loan: [
    "Mortgage",
    {
      debt: ["Loan (£)", 150000],
      rate: ["Interest rate (%)", 5],
      years: ["Term in years", 25],
    },
  ],
  recycle: [
    "BRRR",
    {
      price: ["Purchase price (£)", 100000],
      extra: ["Works, tax, finance & fees (£)", 25000],
      value: ["New valuation (£)", 160000],
      ltv: ["New loan to value (%)", 75],
      debt: ["Existing debt to clear (£)", 75000],
    },
  ],
  sale: [
    "Selling costs",
    {
      price: ["Expected market sale (£)", 165000],
      extra: ["Selling costs (£)", 3000],
      cost: ["Monthly holding costs (£)", 700],
      wait: ["Extra months to sell", 3],
      offer: ["Cash offer (£)", 150000],
      feeCash: ["Direct sale costs (£)", 900],
      debt: ["Mortgage to repay (£)", 80000],
    },
  ],
};
const money = (x) =>
  x.toLocaleString("en-GB", {
    style: "currency",
    currency: "GBP",
    maximumFractionDigits: 2,
  });
function compute(mode, x) {
  const {
    price: p,
    rent: r,
    rate,
    deposit: d,
    fee,
    voids,
    cost,
    extra,
    debt,
    years,
    value,
    ltv,
    offer,
    feeCash,
    wait,
  } = x;
  if (mode === "flip") {
    const outgoings = x.works + extra + cost * wait;
    const profit = x.resale - p - outgoings;
    return [
      ["Projected profit", money(profit)],
      ["Break-even sale price", money(p + outgoings)],
      [
        "Profit margin",
        x.resale ? ((100 * profit) / x.resale).toFixed(2) + "%" : "N/A",
      ],
      ["Purchase ceiling for target", money(x.resale - outgoings - x.goal)],
      ["Profit after three extra months", money(profit - 3 * cost)],
      "Before tax on profits. Include finance and selling fees once. The ceiling assumes other costs stay fixed. A negative ceiling means the target is out of reach at any positive price.",
    ];
  }
  if (mode === "rental") {
    if (d > p) return "The deposit cannot exceed the purchase price.";
    const net = (r * (12 - voids) * (1 - fee / 100)) / 12 - cost,
      monthly = net - ((p - d) * rate) / 1200;
    return [
      ["Monthly cash flow", money(monthly)],
      ["Gross rental yield", ((r * 1200) / p).toFixed(2) + "%"],
      ["Cash required", money(d + extra)],
      ["Annual cash flow", money(monthly * 12)],
      ["Monthly at +2 rate points", money(monthly - ((p - d) * 2) / 1200)],
      [
        "Break-even monthly rent",
        voids < 12 && fee < 100
          ? money(
              (cost * 12 + ((p - d) * rate) / 100) /
                ((12 - voids) * (1 - fee / 100)),
            )
          : "N/A",
      ],
      [
        "Cash-on-cash return",
        d + extra ? ((monthly * 1200) / (d + extra)).toFixed(2) + "%" : "N/A",
      ],
      "Gross yield uses 12 months of rent divided by price. Cash flow deducts voids, management on collected rent, costs and interest only. The loan remains outstanding.",
    ];
  }
  if (mode === "loan") {
    const i = rate / 1200,
      n = years * 12,
      a = i ? (debt * i) / (1 - (1 + i) ** -n) : debt / n;
    return [
      ["Monthly repayment", money(a)],
      [
        "Repayment at +2 rate points",
        money((debt * (i + 2 / 1200)) / (1 - (1 + i + 2 / 1200) ** -n)),
      ],
      ["Interest only per month", money(debt * i)],
      ["Total repayment interest", money(a * n - debt)],
      ["Interest-only balance at end", money(debt)],
      "Assumes a constant rate and monthly payments with no fees. The repayment option pays down the principal over the term.",
    ];
  }
  if (mode === "recycle") {
    const loan = (value * ltv) / 100;
    return [
      ["Cash left in the deal", money(p + extra - loan)],
      ["New borrowing", money(loan)],
      ["Cash released after debt", money(loan - debt)],
      ["Equity after refinancing", money(value - loan)],
      ["Cash left if valued 10% lower", money(p + extra - loan * 0.9)],
      "Buy, refurbish, refinance, rent. Cash left equals price plus all costs less new borrowing. A negative figure means borrowing exceeds project cost. A negative release needs a top-up. Lender criteria can reduce the actual loan.",
    ];
  }
  const normal = p - extra - cost * wait - debt,
    direct = offer - feeCash - debt;
  return [
    ["Open market proceeds", money(normal)],
    ["Direct sale proceeds", money(direct)],
    ["Open market advantage", money(normal - direct)],
    ["Break-even cash offer", money(normal + debt + feeCash)],
    ["Open market after 3 more months", money(normal - 3 * cost)],
    "Both routes repay the same debt. Include all fees and any early repayment charges. Only count additional holding costs for the slower route. A negative advantage favours the direct sale.",
  ];
}
function calculator() {
  const mode =
    $("#calc").dataset.mode ||
    (Object.hasOwn(calculations, location.hash.slice(1))
      ? location.hash.slice(1)
      : "rental");
  const fields = calculations[mode][1];
  $("#calc").innerHTML = `<div class="tabs">${Object.keys(modes)
    .map((k) => [k, calculations[k]])
    .map(
      ([m, [name]]) =>
        `<a class="chip" href="${$("#calc").dataset.mode ? R + modes[m] : "#" + m}" aria-current="${m === mode ? "page" : "false"}">${name}</a>`,
    )
    .join("")}</div><div class="calclayout"><form id="numbers">${Object.entries(
    fields,
  )
    .map(
      ([k, [name, value]]) =>
        `<label>${name}<input name="${k}" type="number" min="${["price", "years", "value", "resale"].includes(k) ? 1 : 0}" max="${{ rate: 100, fee: 100, voids: 12, years: 60, ltv: 100, wait: 120 }[k] || 1e10}" step="${k === "years" ? 1 : "any"}" required value="${value}"></label>`,
    )
    .join(
      "",
    )}<button type="reset" class="btn">Reset example</button></form><div class="results" aria-live="polite"></div></div>`;
  const f = $("#numbers");
  function recalc() {
    const results = f.checkValidity()
      ? compute(
          mode,
          Object.fromEntries([...new FormData(f)].map(([k, v]) => [k, +v])),
        )
      : "Check the highlighted fields and enter valid numbers.";
    $(".results").innerHTML =
      typeof results === "string"
        ? results
        : results
            .map((x) =>
              typeof x === "string"
                ? `<p>${x}</p>`
                : `<div class="line"><span>${x[0]}</span><b>${x[1]}</b></div>`,
            )
            .join("");
    if (Array.isArray(results)) {
      const b = document.createElement("button");
      b.type = "button";
      b.id = "download";
      b.className = "btn";
      b.textContent = "Export as CSV";
      b.onclick = () => {
        const lines = [
          ["Property Investors Podcast", calculations[mode][0]],
          ...Object.entries(fields).map(([k, [label]]) => [
            label,
            Number(f.elements[k].value),
          ]),
          ...results
            .filter(Array.isArray)
            .map(([k, v]) => [k, Number(v.replace(/[£%,]/g, "")) || v]),
          ["Assumptions", results.at(-1)],
        ];
        const file = new Blob(
          [
            "\ufeff" +
              lines
                .map((row) =>
                  row
                    .map((v) => '"' + String(v).replaceAll('"', '""') + '"')
                    .join(","),
                )
                .join("\r\n"),
          ],
          { type: "text/csv;charset=utf-8;" },
        );
        const a = document.createElement("a");
        a.href = URL.createObjectURL(file);
        a.download = "property-" + mode + ".csv";
        a.click();
        setTimeout(() => URL.revokeObjectURL(a.href), 2000);
      };
      $(".results").append(b);
    }
  }
  f.oninput = recalc;
  f.onreset = () => setTimeout(recalc);
  f.onsubmit = (e) => e.preventDefault();
  recalc();
}
if (page === "calculators") {
  calculator();
  window.addEventListener("hashchange", calculator);
}

if (page === "directory") {
  function showComparison() {
    const rows = Array.from(compareSet);
    openDialog(
      `<div class="line"><h2>Compare providers</h2>${closeBtn}</div><div class="comparebox"><table><thead><tr><th>Provider</th><th>Service</th><th>Area</th><th>Focus</th></tr></thead><tbody>${rows.map(([n, u, c, r, t]) => `<tr><td><a target="_blank" rel="${u === co[0][1] ? "sponsored noopener" : "noopener"}" href="${u === co[0][1] ? referral("comparison") : u}">${esc(n)}</a></td><td>${esc(c)}</td><td>${esc(r)}</td><td>${esc(t)}</td></tr>`).join("")}</tbody></table></div><h3>Before you choose</h3><p>Request written fees including VAT, timescales and cancellation terms. Confirm which company you are contracting with.</p>${rows.some((x) => x[2] === "Cash buyers") ? `<h3>Comparing offers?</h3><p>Ask for proof of funds and check whether a third party needs to be found. Compare the net proceeds after all deductions.</p><a class="textlink" href="${R}calculators/house-sale-proceeds/">Compare selling costs</a>` : ""}`,
    );
  }
  function refreshComparison() {
    $(".comparebar").innerHTML = compareSet.size
      ? `<button id="compareNow" class="btn lime">Compare (${compareSet.size}/3)</button><button class="textlink" id="uncheck">Clear selection</button>`
      : "";
    if (!compareSet.size) return;
    $("#compareNow").onclick = showComparison;
    $("#uncheck").onclick = () => {
      compareSet.clear();
      $$("[data-compare]").forEach((x) => (x.checked = false));
      refreshComparison();
    };
  }
  $("#results").onchange = (ev) => {
    const b = ev.target;
    if (!b.hasAttribute("data-compare")) return;
    const row = co[+b.dataset.compare];
    if (b.checked && compareSet.size === 3) {
      b.checked = false;
      toast("Compare up to three providers at a time.");
      return;
    }
    b.checked ? compareSet.add(row) : compareSet.delete(row);
    refreshComparison();
  };
}
const gaID = "G-3YMMMBS73T";
function analyticsSetting() {
  try {
    return localStorage.getItem("pip_analytics") === "yes";
  } catch {
    return false;
  }
}
function enableAnalytics() {
  if (
    !analyticsSetting() ||
    ![
      "propertyinvestorspodcast.com",
      "www.propertyinvestorspodcast.com",
    ].includes(location.hostname) ||
    window.gtag
  )
    return;
  window.dataLayer = window.dataLayer || [];
  window.gtag = function () {
    window.dataLayer.push(arguments);
  };
  window.gtag("js", new Date());
  window.gtag("config", gaID, {
    allow_google_signals: false,
    allow_ad_personalization_signals: false,
    page_location: location.origin + location.pathname,
  });
  const tag = document.createElement("script");
  tag.src = "https://www.googletagmanager.com/gtag/js?id=" + gaID;
  tag.async = true;
  document.head.append(tag);
}
enableAnalytics();
$("#privacy").onclick = () => {
  openDialog(
    `<div class="line"><h2>Analytics preferences</h2>${closeBtn}</div><div class="analytics"><b>Optional analytics are ${analyticsSetting() ? "on" : "off"}</b><p>Allow Google Analytics cookies to measure visits, video selections and clicks to SB Properties. Your choice is stored in this browser. You can change it here at any time.</p><div class="buttons"><button class="btn" id="decline">Turn off</button><button class="btn" id="accept">Allow analytics</button></div></div>`,
    "filters",
  );
  function set(value) {
    try {
      localStorage.setItem("pip_analytics", value);
    } catch {
      toast("This browser blocks preferences");
      dialog.close();
      return;
    }
    if (value === "no") {
      window["ga-disable-" + gaID] = true;
      for (const item of document.cookie.split(";")) {
        const key = item.split("=")[0].trim();
        if (key === "_ga" || key === "_ga_3YMMMBS73T")
          for (const dom of ["", ";Domain=propertyinvestorspodcast.com"])
            document.cookie = key + "=;Max-Age=0;Path=/" + dom;
      }
    }
    location.reload();
  }
  $("#accept").onclick = () => set("yes");
  $("#decline").onclick = () => set("no");
};
document.addEventListener("click", (e) => {
  if (!window.gtag) return;
  const a = e.target.closest("a");
  if (!a) return;
  if (a.hostname === "sbproperties.uk")
    window.gtag("event", "sb_referral", {
      placement: new URL(a.href).searchParams.get("utm_content"),
      transport_type: "beacon",
    });
  if (a.classList.contains("toolbutton"))
    window.gtag("event", "episode_to_calculator", { tool: a.pathname });
  if (a.dataset.time)
    window.gtag("event", "chapter_selected", {
      start_seconds: Number(a.dataset.time),
    });
  if (a.dataset.play)
    window.gtag("event", "video_selected", { video_id: a.dataset.play });
});
