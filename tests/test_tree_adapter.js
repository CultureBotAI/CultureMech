// Exercise the shipped adapter against the ordinary export, without a browser server.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const {test} = require("node:test");
const vm = require("node:vm");

function loadAdapter(failOnce) {
    let adapter;
    const requests = [];
    const element = {addEventListener() {}};
    vm.runInNewContext(fs.readFileSync("tree.js", "utf8"), {
        document: {getElementById: () => element, querySelector: () => element},
        MechTree: {mount(_, value) { adapter = value; }},
        async fetch(name) {
            requests.push(name);
            if (failOnce === name) {
                failOnce = null;
                return {ok: false};
            }
            return {ok: true, json: async () => JSON.parse(fs.readFileSync(name, "utf8"))};
        },
    });
    return {adapter, requests};
}

test("an obsolete category returns an empty first page without loading a shard", async () => {
    const {adapter, requests} = loadAdapter();
    const [group] = await adapter.groups();
    const page = await adapter.records(group.id, "retired", 3);
    assert.deepEqual({...page, items: [...page.items]}, {items: [], page: 1, pages: 0, total: 0});
    assert.deepEqual(requests, ["tree-groups.json"]);
    const first = await adapter.records(group.id, group.children[0].id, 1);
    assert.equal(first.items[0].url, "../pages/normalized/000042.html");
});

const id = "CultureMech:000042";
const lookup = "tree-lookup.json";
const shard = "tree-rows-00.json";

test("simultaneous navigation shares the lookup and the record shard", async () => {
    const {adapter, requests} = loadAdapter();
    const [first, second] = await Promise.all([adapter.record(id), adapter.record(id)]);
    assert.equal(first.id, id);
    assert.equal(second.id, id);
    assert.equal((await adapter.record(id)).id, id);
    assert.deepEqual(requests, [lookup, shard]);
});

for (const failed of [lookup, shard]) {
    test("a failed " + failed + " is shared, then retried", async () => {
        const {adapter, requests} = loadAdapter(failed);
        const results = await Promise.allSettled([adapter.record(id), adapter.record(id)]);
        assert.deepEqual(results.map(result => result.status), ["rejected", "rejected"]);
        assert.equal((await adapter.record(id)).id, id);
        assert.deepEqual(requests, failed === lookup ? [lookup, lookup, shard] : [lookup, shard, shard]);
    });
}
