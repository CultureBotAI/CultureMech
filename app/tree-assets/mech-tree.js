/* A category tree with separately navigable, directed record relationships. */
(() => {
  "use strict";
  const number = new Intl.NumberFormat();
  const fmt = n => number.format(n);
  const quantity = (n, singular, plural) => fmt(n) + " " + (n === 1 ? singular : plural);

  function element(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  }

  function treeURL({group, category, page, record} = {}) {
    const params = new URLSearchParams();
    if (group) params.set("group", group);
    if (category) params.set("category", category);
    if (page > 1) params.set("page", page);
    if (record) params.set("record", record);
    return "#" + params.toString();
  }

  function routeLink(text, destination, className) {
    const anchor = element("a", className, text);
    anchor.href = treeURL(destination);
    anchor.dataset.mtRoute = "";
    return anchor;
  }

  function sourceLink(text, url) {
    if (!url) return null;
    let target;
    try { target = new URL(url, document.baseURI); }
    catch { return null; }
    if (!["https:", "http:"].includes(target.protocol)) return null;
    const anchor = element("a", "mt-source", text);
    anchor.href = target.href;
    return anchor;
  }

  function mount(container, adapter) {
    let groups = [];
    let request = 0;
    const branches = [];
    const nav = element("nav", "mt-nav");
    nav.setAttribute("aria-label", "Category tree");
    const pane = element("section", "mt-pane");
    pane.setAttribute("aria-label", "Tree selection");
    const announcement = element("p", "mt-sr");
    announcement.setAttribute("role", "status");
    const layout = element("div", "mt-layout");
    layout.append(nav, pane);
    container.classList.add("mech-tree");
    container.replaceChildren(layout, announcement);
    function navigate(hash) {
      if (hash !== (location.hash || "#")) {
        history.pushState({mechTreeFrom: location.hash || "#"}, "", hash);
      }
      route(true);
    }
    container.addEventListener("click", event => {
      if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      const link = event.target.closest("a[data-mt-route]");
      if (link) {
        event.preventDefault();
        navigate(link.getAttribute("href"));
      }
    });

    function heading(title) {
      const h = element("h2", "mt-heading", title);
      h.tabIndex = -1;
      return h;
    }

    function show(...nodes) {
      pane.replaceChildren(...nodes.filter(Boolean));
    }

    function failure(message, retry) {
      const block = element("div", "mt-error");
      const p = element("p", "", message);
      p.setAttribute("role", "alert");
      const button = element("button", "mt-button", "Retry");
      button.type = "button";
      button.addEventListener("click", retry);
      block.append(p, button);
      return block;
    }

    function buildNavigation() {
      const tree = element("div", "mt-branches");
      const shortBranch = groups.find(group => group.children.length > 0 && group.children.length <= 2);
      for (const group of groups) {
        const branch = element("details", "mt-branch");
        branch.open = groups.length === 1 || group === shortBranch;
        const summary = element("summary", "mt-group");
        summary.append(element("span", "mt-group-label", group.label),
          element("span", "mt-count", fmt(group.count)));
        const children = element("ul", "mt-children");
        const links = new Map();
        for (const category of group.children) {
          const link = routeLink("", {group: group.id, category: category.id}, "mt-category");
          link.append(element("span", "", category.label), element("span", "mt-count", fmt(category.count)));
          const item = element("li");
          item.append(link);
          children.append(item);
          links.set(category.id, link);
        }
        branch.append(summary, children);
        tree.append(branch);
        branches.push({id: group.id, branch, links});
      }
      const form = element("form", "mt-lookup");
      const label = element("label", "", "Open a record by ID");
      const field = element("input");
      field.type = "text";
      field.required = true;
      field.spellcheck = false;
      label.append(field);
      const go = element("button", "mt-button", "Open");
      go.type = "submit";
      form.append(label, go);
      form.addEventListener("submit", event => {
        event.preventDefault();
        if (field.value.trim()) navigate(treeURL({record: field.value.trim()}));
      });
      nav.replaceChildren(element("h2", "mt-nav-title", "Classification"),
        routeLink(adapter.title, {}, "mt-root"), tree, form);
    }

    function categoryChart(group) {
      const categories = (group ? [group] : groups).flatMap(g =>
        g.children.map(c => ({group: g, category: c})));
      categories.sort((a, b) => b.category.count - a.category.count ||
        a.category.label.localeCompare(b.category.label) || a.category.id.localeCompare(b.category.id));
      const rows = group ? categories : categories.slice(0, 8);
      const chart = element("ol", "mt-chart");
      for (const {group: g, category: c} of rows) {
        const link = routeLink("", {group: g.id, category: c.id}, "mt-chart-link");
        const labels = element("span", "mt-chart-name");
        labels.append(element("strong", "", c.label));
        if (!group) labels.append(element("small", "", g.label));
        const line = element("span", "mt-track");
        line.setAttribute("aria-hidden", "true");
        const bar = element("i", "mt-bar");
        bar.style.width = (100 * c.count / (rows[0].category.count || 1)) + "%";
        line.append(bar);
        link.append(labels, line, element("span", "mt-count", fmt(c.count)));
        const li = element("li");
        li.append(link);
        chart.append(li);
      }
      return chart;
    }

    function pager(state, data, position) {
      if (!position) return null;
      const row = element("nav", "mt-pager");
      row.setAttribute("aria-label", "Record pages");
      if (data.page > 1) row.append(routeLink("Previous", {...state, page: data.page - 1}, "mt-button"));
      row.append(element("span", "", position));
      if (data.page < data.pages) row.append(routeLink("Next", {...state, page: data.page + 1}, "mt-button"));
      return row;
    }

    function recordContext(state) {
      const context = element("div", "mt-context");
      if (history.state?.mechTreeFrom) {
        const back = element("button", "mt-back", "← Back");
        back.type = "button";
        back.addEventListener("click", () => history.back());
        context.append(back);
      }
      context.append(routeLink(state.category ? "Return to category" : "Category overview", {...state, record: ""}));
      return context;
    }

    function recordDetail(record, state) {
      const items = element("ul", "mt-edges");
      for (const relation of record.relations) {
        const item = element("li", "mt-edge");
        const predicate = element("code", "mt-predicate", relation.predicate);
        const label = relation.label || relation.target;
        const local = relation.targetLocal !== false;
        const external = sourceLink(local ? "Source" : label, relation.url);
        const target = local ? routeLink(label, {...state, record: relation.target}, "mt-target")
          : (external || element("span", "mt-target", label));
        if (!local && external) external.className = "mt-target";
        if (relation.label && relation.label !== relation.target)
          target.append(element("small", "mt-id", relation.target));
        item.append(predicate, target);
        if (local && external) item.append(external);
        items.append(item);
      }
      const name = heading(record.label || record.id);
      const recordURL = sourceLink("Open full record", record.url);
      const relationships = element("h3", "", "Outgoing relationships");
      const note = adapter.relationshipsNote || "No outgoing relationships are listed for this record.";
      return [recordContext(state), name, element("p", "mt-id mt-primary-id", record.id), recordURL,
        relationships, record.relations.length ? items : element("p", "mt-muted", note)];
    }

    async function route(focus = false) {
      const active = ++request;
      const params = new URLSearchParams(location.hash.slice(1));
      const group = groups.find(g => g.id === params.get("group"));
      const category = group?.children.find(c => c.id === params.get("category"));
      const page = Number(params.get("page")) || 1;
      const state = {group: group?.id, category: category?.id, page: Number.isSafeInteger(page) && page >= 1 ? page : 1};
      for (const b of branches) {
        if (b.id === group?.id) b.branch.open = true;
        for (const [id, link] of b.links) {
          if (b.id === group?.id && id === category?.id) link.setAttribute("aria-current", "true");
          else link.removeAttribute("aria-current");
        }
      }
      pane.setAttribute("aria-busy", "true");
      try {
        const id = params.get("record");
        if (id) {
          show(element("p", "mt-muted", "Loading record…"));
          const record = await adapter.record(id);
          if (active !== request) return;
          if (record) show(...recordDetail(record, state));
          else show(heading(id), element("p", "mt-muted", "This identifier has no local record."), recordContext(state));
        } else if ((params.has("group") && !group) || (params.has("category") && !category)) {
          show(heading("Unknown classification"), routeLink("Return to overview", {}));
        } else if (category) {
          show(element("p", "mt-muted", "Loading records…"));
          const data = await adapter.records(group.id, category.id, state.page);
          if (active !== request) return;
          const list = element("ul", "mt-records");
          for (const item of data.items) {
            const li = element("li");
            const link = routeLink(item.label || item.id, {...state, page: data.page, record: item.id}, "mt-record");
            link.append(element("small", "mt-id", item.id));
            li.append(link);
            list.append(li);
          }
          const context = element("div", "mt-context");
          context.append(routeLink(group.label, {group: group.id}));
          const meta = element("div", "mt-meta");
          meta.append(element("span", "", quantity(data.total, "record", "records")));
          const full = sourceLink("Browse category", adapter.browse?.(group.id, category.id));
          if (full) meta.append(full);
          const position = data.pages > 1 ? "Page " + fmt(data.page) + " of " + fmt(data.pages) : "";
          const title = heading(category.label);
          if (position) title.append(element("span", "mt-sr", " · " + position));
          show(context, title, meta, list, pager(state, data, position));
        } else {
          const n = group ? group.children.length : groups.reduce((sum, g) => sum + g.children.length, 0);
          let summary = group ? quantity(group.count, "record", "records") + " · " + quantity(n, "category", "categories")
            : quantity(n, "category", "categories") + " across " + quantity(groups.length, "group", "groups");
          if (!group && adapter.groupsPartitionRecords === true) {
            summary = quantity(groups.reduce((sum, g) => sum + g.count, 0), "record", "records") + " · " + summary;
          }
          show(heading(group ? group.label : "Largest categories"), element("p", "mt-muted", summary), categoryChart(group));
        }
      } catch {
        if (active === request) show(failure("This selection could not be loaded.", () => route(true)));
      } finally {
        if (active === request) {
          pane.setAttribute("aria-busy", "false");
          const title = pane.querySelector("h2");
          announcement.textContent = title?.textContent || "";
          if (focus) (title || pane.querySelector("button"))?.focus();
        }
      }
    }

    async function start() {
      nav.replaceChildren();
      show(element("p", "mt-muted", "Loading categories…"));
      try {
        groups = await adapter.groups();
        buildNavigation();
      } catch {
        show(failure("The category tree could not be loaded.", start));
        return;
      }
      window.addEventListener("hashchange", () => route(true));
      route();
    }
    start();
  }

  globalThis.MechTree = {mount};
})();
