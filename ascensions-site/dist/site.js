"use strict";

const get = (id) => document.getElementById(id);
const content = get("content");
const search = get("query");
const current = new URL(location.href);
const artifactsPage = current.searchParams.get("view") === "artifacts";
const data = window.EE_DATA;

function element(tag, text, className) {
  const node = document.createElement(tag);
  if (text) node.textContent = text;
  if (className) node.className = className;
  return node;
}

const keywordNames = new Map(Object.keys(data?.keywords ?? {}).map((name) => [name.toLowerCase(), name]));
for (const [alias, name] of [["violent strike", "Violent Strikes"], ["withered", "Wither"]]) {
  if (data?.keywords[name]) keywordNames.set(alias, name);
}
const keywords = new RegExp(`\\b(${[...keywordNames.keys()].sort((a, b) => b.length - a.length)
  .map((word) => word.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("|")})\\b`, "gi");
const richTags = new Set(["b", "br", "em", "i", "p", "span", "strong", "u"]);

function addRichText(target, html, linkKeywords = true) {
  const template = document.createElement("template");
  template.innerHTML = html;

  function append(source, parent) {
    if (source.nodeType === Node.TEXT_NODE) {
      const fragments = linkKeywords && keywordNames.size ? source.data.split(keywords) : [source.data];
      for (const [index, part] of fragments.entries()) {
        const name = index % 2 && keywordNames.get(part.toLowerCase());
        if (name) {
          const button = element("button", part, "keyword");
          button.type = "button";
          button.dataset.keyword = name;
          parent.append(button);
        } else {
          parent.append(part);
        }
      }
      return;
    }
    const tag = source.localName;
    if (tag === "font" || richTags.has(tag)) {
      const node = element(tag === "font" ? "span" : tag);
      const color = source.getAttribute("color");
      if (color && /^#?(?:[0-9a-f]{3}|[0-9a-f]{6})$/i.test(color)) {
        node.style.color = `#${color.replace(/^#/, "")}`;
      }
      parent.append(node);
      for (const child of source.childNodes) append(child, node);
    }
  }

  for (const child of template.content.childNodes) append(child, target);
  return target;
}

function createCluster(cluster) {
  const panel = element("article", "", "cluster");
  panel.id = cluster.id;
  const title = element("h3", cluster.name);
  title.append(element("span", `Tier ${cluster.tier}`, "tier"));
  const flavor = addRichText(element("p", "", "flavor"), cluster.description);
  const rewards = addRichText(element("p", "", "rewards"), cluster.rewards);
  panel.append(title, flavor, rewards);

  const table = element("table", "", "node-table");
  table.setAttribute("aria-label", `${cluster.name} nodes`);
  const header = table.createTHead().insertRow();
  for (const label of ["Node", "Epic Encounters"]) {
    const column = element("th", label);
    column.scope = "col";
    header.append(column);
  }
  const entries = [];
  for (const node of cluster.nodes) {
    const row = table.createTBody().insertRow();
    const number = element("th", node.id);
    number.scope = "row";
    row.append(number);
    const effects = row.insertCell();
    if (node.implicit) {
      const effect = addRichText(element("div", "", "effect implicit"), node.implicit);
      effects.append(effect);
      entries.push(effect);
    }
    for (const choice of node.choices) {
      const effect = addRichText(element("div", "", "effect"), choice.description);
      effects.append(effect);
      entries.push(effect);
    }
  }
  panel.append(table);
  return { panel, title: cluster.name, entries: [flavor, rewards, ...entries] };
}

function createArtifact(item) {
  const panel = element("article", "", "artifact");
  const image = element("img");
  image.src = `icons/${item.icon}.png`;
  image.alt = "";
  image.width = image.height = 64;
  image.loading = "lazy";
  const description = addRichText(element("div", "", "artifact-description"), item.description);
  panel.append(element("h2", item.name), image, description);
  return { panel, title: item.name, entries: [description] };
}

function initialize() {
  if (!data) {
    content.append(element("p", "Run py -3 ascensions-site/export.py to generate the local data."));
    return;
  }
  get("version").textContent = `Core Systems ${data.version}`;
  const pages = { ascensions: get("ascensions-link"), artifacts: get("artifacts-link") };
  pages[artifactsPage ? "artifacts" : "ascensions"].setAttribute("aria-current", "page");
  get("search-form").addEventListener("submit", (event) => event.preventDefault());
  search.value = current.searchParams.get("query") ?? "";

  const records = [];
  const sections = new Map();
  const shortcuts = [];
  if (artifactsPage) {
    get("layout").classList.add("artifacts-layout");
    for (const item of data.artifacts) {
      const record = createArtifact(item);
      records.push(record);
      content.append(record.panel);
    }
  } else {
    get("sidebar").hidden = false;
    for (const cluster of data.ascensions) {
      if (!sections.has(cluster.aspect)) {
        const section = element("section", "", `aspect ${cluster.aspect.toLowerCase()}`);
        section.append(element("h2", cluster.aspect));
        content.append(section);
        const index = element("div", "", `cluster-index ${cluster.aspect.toLowerCase()}`);
        index.append(element("h3", cluster.aspect));
        get("clusters").append(index);
        sections.set(cluster.aspect, { section, index });
      }
      const { section, index } = sections.get(cluster.aspect);
      const record = createCluster(cluster);
      records.push(record);
      section.append(record.panel);
      const link = element("a", cluster.name);
      link.href = `#${cluster.id}`;
      index.append(link);
      shortcuts.push(link);
    }
  }

  for (const record of records) {
    record.title = record.title.toLowerCase();
    record.entries = record.entries.map((entry) => ({ entry, text: entry.textContent.toLowerCase() }));
  }

  function filter() {
    const query = search.value.trim().toLowerCase();
    let count = 0;
    for (const { panel, title, entries } of records) {
      const titleMatch = title.includes(query);
      const matches = titleMatch || entries.some(({ text }) => text.includes(query));
      panel.hidden = !matches;
      if (matches) count++;
      for (const { entry, text } of entries) {
        entry.classList.toggle("unmatched", matches && !titleMatch && !text.includes(query));
      }
    }
    for (const { section } of sections.values()) section.hidden = !section.querySelector(".cluster:not([hidden])");
    get("empty").hidden = count > 0;
    const noun = artifactsPage ? "artifact" : "cluster";
    get("results").textContent = `${count} ${noun}${count === 1 ? "" : "s"}`;

    const url = new URL(location.href);
    if (query) url.searchParams.set("query", search.value.trim());
    else url.searchParams.delete("query");
    // Browsers restrict rewriting the query string of file:// pages.
    if (location.protocol !== "file:" && url.href !== location.href) history.replaceState(null, "", url.href);
    url.hash = "";
    url.searchParams.delete("view");
    pages.ascensions.href = url.href;
    url.searchParams.set("view", "artifacts");
    pages.artifacts.href = url.href;
  }

  search.addEventListener("input", filter);
  get("cluster-query").addEventListener("input", (event) => {
    const query = event.target.value.trim().toLowerCase();
    for (const link of shortcuts) link.hidden = !link.textContent.toLowerCase().includes(query);
    for (const { index } of sections.values()) index.hidden = !index.querySelector("a:not([hidden])");
  });
  get("clusters").addEventListener("click", (event) => {
    const link = event.target.closest("a");
    if (link && get(link.hash.slice(1)).hidden) {
      search.value = "";
      filter();
    }
  });
  content.addEventListener("click", (event) => {
    const button = event.target.closest("button[data-keyword]");
    if (!button) return;
    const name = button.dataset.keyword;
    get("keyword-name").textContent = name;
    const description = get("keyword-description");
    description.replaceChildren();
    addRichText(description, data.keywords[name], false);
    get("keyword-dialog").showModal();
  });
  filter();
  if (current.hash) get(current.hash.slice(1))?.scrollIntoView();
}

initialize();
