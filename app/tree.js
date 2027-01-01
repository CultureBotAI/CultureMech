/* Browse the normalized recipe catalogue. Only catalogue navigation metadata is requested. */
(() => {
  "use strict";
  const PAGE_SIZE = 50;
  let manifest;
  const requests = new Map();
  const recordsById = new Map();
  async function read(name) {
    const response = await fetch(name);
    if (!response.ok) throw new Error("The tree index could not be loaded.");
    return response.json();
  }
  function cached(name, decode = value => value) {
    if (!requests.has(name)) {
      requests.set(name, read(name).then(decode).catch(error => {
        requests.delete(name);
        throw error;
      }));
    }
    return requests.get(name);
  }
  function loadShard(index) {
    return cached("tree-rows-" + String(index).padStart(2, "0") + ".json", rows => {
      const records = rows.map(([id, label, path]) => ({id, label, url: "../pages/" + path, relations: []}));
      for (const record of records) recordsById.set(record.id, record);
      return records;
    });
  }
  const adapter = {
    title: "Normalized recipes",
    groupsPartitionRecords: true,
    relationshipsNote: "This view groups recipes by source catalogue. Open the recipe record for its annotations.",
    async groups() {
      manifest = await read("tree-groups.json");
      return [{id: "recipes", label: "Normalized recipes", count: manifest.count, children: manifest.categories}];
    },
    async records(group, category, requestedPage) {
      const match = manifest.categories.find(c => c.id === category);
      if (!match) return {items: [], page: 1, pages: 0, total: 0};
      const {start, count} = match;
      const pages = Math.ceil(count / PAGE_SIZE);
      const page = Math.max(1, Math.min(requestedPage, pages));
      const first = start + (page - 1) * PAGE_SIZE;
      const end = Math.min(first + PAGE_SIZE, start + count);
      const size = manifest.shardSize;
      const initial = Math.floor(first / size);
      const parts = [];
      for (let i = initial; i <= Math.floor((end - 1) / size); i++) parts.push(loadShard(i));
      const items = (await Promise.all(parts)).flat().slice(first - initial * size, end - initial * size);
      return {items, page, pages, total: count};
    },
    async record(id) {
      if (!recordsById.has(id)) {
        const locations = await cached("tree-lookup.json");
        if (!Object.hasOwn(locations, id)) return null;
        await loadShard(locations[id]);
      }
      return recordsById.get(id);
    },
  };
  MechTree.mount(document.getElementById("mech-tree"), adapter);
  document.querySelector(".mt-skip").addEventListener("click", event => {
    event.preventDefault();
    document.getElementById("main").focus();
  });
})();
