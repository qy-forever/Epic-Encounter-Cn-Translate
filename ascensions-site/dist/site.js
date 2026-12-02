"use strict";

const get = (id) => document.getElementById(id);
const content = get("content");
const search = get("query");
const current = new URL(location.href);
const requestedView = current.searchParams.get("view");
const view = ["artifacts", "skills"].includes(requestedView) ? requestedView : "ascensions";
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

function createSkill(skill, bindDetails) {
  const panel = element("button", "", "skill-tile");
  panel.type = "button";
  const name = addRichText(element("span", "", "skill-name"), skill.name, false);
  const symbol = element("span", "", skill.icon ? "skill-symbol" : "skill-symbol fallback-icon");
  symbol.setAttribute("aria-hidden", "true");
  const icon = skill.icon || data.schoolIcons?.[skill.school];
  if (icon) {
    const image = element("img");
    image.src = `icons/${icon}.png`;
    image.alt = "";
    image.width = image.height = 48;
    image.loading = "lazy";
    symbol.append(image);
  } else {
    symbol.textContent = skill.school.slice(0, 1);
  }
  panel.append(symbol, name);

  const details = element("div");
  const title = element("h3", name.textContent);
  title.id = "skill-detail-title";
  const subtitle = [skill.school, skill.kind, skill.source].filter(Boolean);
  const metadata = element("p", subtitle.join(" · "), "skill-meta");
  const description = addRichText(element("div", "", "skill-description"), skill.description);
  const statsText = addRichText(element("p", "", "skill-meta"), skill.statsText);
  const stats = element("dl", "", "skill-stats");
  for (const [label, value] of [["AP", skill.ap], ["Source", skill.sp], ["Cooldown", skill.cooldown], ["Memory", skill.memory]]) {
    if (!/^\d+$/.test(value)) continue;
    const item = element("div");
    item.append(element("dt", label), element("dd", value));
    stats.append(item);
  }
  const skillId = element("code", skill.id, "skill-id");
  details.append(title, metadata, stats, description, statsText, skillId);
  bindDetails(panel, details);
  return { panel, title: `${title.textContent} ${skill.id} ${subtitle.join(" ")}`, entries: [description, statsText], school: skill.school };
}

function skillDetailsController() {
  const details = get("skill-details");
  let active = null;
  let pinned = false;
  let hideTimer;

  function hide() {
    clearTimeout(hideTimer);
    active?.setAttribute("aria-expanded", "false");
    active = null;
    pinned = false;
    details.hidden = true;
  }

  function place() {
    if (!active) return;
    const tile = active.getBoundingClientRect();
    const { width, height } = details.getBoundingClientRect();
    const viewportWidth = document.documentElement.clientWidth;
    if (tile.bottom <= 0 || tile.top >= innerHeight) {
      hide();
      return;
    }
    const top = tile.bottom + 6 + height <= innerHeight - 8 ? tile.bottom + 6 : tile.top - height - 6;
    details.style.left = `${Math.max(8, Math.min(tile.left, viewportWidth - width - 8))}px`;
    details.style.top = `${Math.max(8, top)}px`;
  }

  function show(button, body) {
    clearTimeout(hideTimer);
    if (active !== button) {
      hide();
      active = button;
      active.setAttribute("aria-expanded", "true");
      details.replaceChildren(body);
      details.hidden = false;
    }
    place();
  }

  function scheduleHide() {
    clearTimeout(hideTimer);
    hideTimer = setTimeout(() => {
      if (!pinned && !active?.matches(":hover, :focus-visible") && !details.matches(":hover, :focus-within")) hide();
    }, 180);
  }

  details.addEventListener("pointerenter", () => clearTimeout(hideTimer));
  details.addEventListener("pointerleave", scheduleHide);
  details.addEventListener("focusout", scheduleHide);
  window.addEventListener("resize", place);
  window.addEventListener("scroll", place, { passive: true });
  document.addEventListener("pointerdown", (event) => {
    if (active && !active.contains(event.target) && !details.contains(event.target)) hide();
  });
  document.addEventListener("keydown", (event) => {
    if (event.key !== "Escape" || !active || get("keyword-dialog").open) return;
    if (details.contains(document.activeElement)) active.focus({ preventScroll: true });
    hide();
  });

  function bind(button, body) {
    button.setAttribute("aria-controls", details.id);
    button.setAttribute("aria-expanded", "false");
    button.addEventListener("pointerenter", (event) => {
      if (event.pointerType !== "touch") show(button, body);
    });
    button.addEventListener("pointerleave", scheduleHide);
    button.addEventListener("focus", () => {
      if (button.matches(":focus-visible")) show(button, body);
    });
    button.addEventListener("blur", scheduleHide);
    button.addEventListener("click", (event) => {
      if (active === button && pinned) {
        hide();
        return;
      }
      show(button, body);
      pinned = active === button;
      if (pinned && event.detail === 0) details.focus({ preventScroll: true });
    });
  }

  return { bind, hide };
}

function initialize() {
  if (!data) {
    content.append(element("p", "Run py -3 ascensions-site/export.py to generate the local data."));
    return;
  }
  get("version").textContent = `Core Systems ${data.version}`;
  const pages = { ascensions: get("ascensions-link"), artifacts: get("artifacts-link"), skills: get("skills-link") };
  pages[view].setAttribute("aria-current", "page");
  const school = get("school");
  const skillDetails = view === "skills" ? skillDetailsController() : null;
  get("search-form").addEventListener("submit", (event) => event.preventDefault());
  search.value = current.searchParams.get("query") ?? "";

  const records = [];
  const sections = new Map();
  const skillSections = new Map();
  const shortcuts = [];
  if (view !== "ascensions") {
    const isSkills = view === "skills";
    get("layout").classList.add(isSkills ? "skills-layout" : "list-layout");
    const items = isSkills ? data.skills ?? [] : data.artifacts;
    if (isSkills) {
      get("skill-filters").hidden = false;
      get("skill-credit").hidden = false;
      const schoolOrder = ["Warfare", "Hydrosophist", "Geomancer", "Necromancer", "Scoundrel", "Huntsman",
        "Pyrokinetic", "Summoning", "Aerotheurge", "Polymorph", "Source", "Other"];
      const available = new Set(items.map((skill) => skill.school));
      for (const name of new Set([...schoolOrder, ...available])) {
        if (!available.has(name)) continue;
        school.append(new Option(name, name));
        const section = element("section", "", "skill-school");
        const grid = element("div", "", "skill-grid");
        section.append(element("h2", name), grid);
        content.append(section);
        skillSections.set(name, { section, grid });
      }
    }
    for (const item of items) {
      const record = isSkills ? createSkill(item, skillDetails.bind) : createArtifact(item);
      records.push(record);
      const container = isSkills ? skillSections.get(item.school).grid : content;
      container.append(record.panel);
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
    skillDetails?.hide();
    const query = search.value.trim().toLowerCase();
    let count = 0;
    for (const { panel, title, entries, school: skillSchool } of records) {
      const titleMatch = title.includes(query);
      const matches = (!school.value || school.value === skillSchool) &&
        (titleMatch || entries.some(({ text }) => text.includes(query)));
      panel.hidden = !matches;
      if (matches) count++;
      for (const { entry, text } of entries) {
        entry.classList.toggle("unmatched", matches && !titleMatch && !text.includes(query));
      }
    }
    for (const { section } of sections.values()) section.hidden = !section.querySelector(".cluster:not([hidden])");
    for (const { section, grid } of skillSections.values()) section.hidden = !grid.querySelector(".skill-tile:not([hidden])");
    get("empty").hidden = count > 0;
    const noun = { ascensions: "cluster", artifacts: "artifact", skills: "skill" }[view];
    get("results").textContent = `${count} ${noun}${count === 1 ? "" : "s"}`;

    const url = new URL(location.href);
    if (query) url.searchParams.set("query", search.value.trim());
    else url.searchParams.delete("query");
    // Browsers restrict rewriting the query string of file:// pages.
    if (location.protocol !== "file:" && url.href !== location.href) history.replaceState(null, "", url.href);
    url.hash = "";
    for (const [name, link] of Object.entries(pages)) {
      if (name === "ascensions") url.searchParams.delete("view");
      else url.searchParams.set("view", name);
      link.href = url.href;
    }
  }

  search.addEventListener("input", filter);
  school.addEventListener("change", filter);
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
