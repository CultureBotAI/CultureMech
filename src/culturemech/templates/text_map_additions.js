// Search current records without adding coordinates to the saved projection.
const additions = $records.map(([id, name, page, stock]) =>
  ({id, name, page, stock, text: normalize(name + " " + id)}));
const pending = document.createElement("section");
pending.setAttribute("aria-live", "polite");
byId("count").before(pending);
function findAdditions() {
  const q = normalize(search.value);
  const found = q ? additions.filter(r => r.text.includes(q)) : [];
  pending.replaceChildren();
  byId("count").hidden = found.length > 0 && hits.length === 0;
  if (!found.length) return;
  const title = document.createElement("strong"), links = document.createElement("ul");
  title.textContent = "Not yet mapped (" + found.length + ")";
  for (const r of found) {
    const li = document.createElement("li");
    li.append(link(r));
    links.append(li);
  }
  pending.append(title, links);
}
search.addEventListener("input", findAdditions);
findAdditions();
