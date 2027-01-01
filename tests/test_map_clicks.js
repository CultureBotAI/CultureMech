// Run each retained plot's point binding with real D3 listeners and the
// deployed navigation script. Only layout, network and the DOM are stand-ins.
const assert = require("node:assert/strict");
const {readFileSync} = require("node:fs");
const vm = require("node:vm");
const d3 = require("../app/d3.v7.min.js");
const html = readFileSync(process.argv[2], "utf8");
const inventory = JSON.parse(readFileSync(0, "utf8"));
const navigation = readFileSync("app/map-record-navigation.js", "utf8");
assert.ok(html.includes('<script src="map-record-navigation.js"></script>'));
assert.match(html, /historical coordinate snapshots.*generation date is not recorded/);

const notice = {appendChild(a) { this.link = a.href; }, scrollIntoView() {}};
const location = {};
const context = vm.createContext({
    location,
    window: {location, addEventListener() {}},
    document: {
        createElement: () => ({}),
        getElementById: id => id === "map-record-status" ? notice : {before() {}},
    },
    fetch: async url => ({ok: url === "map-record-links.json", json: () => inventory}),
    d3: {...d3, select: () => layout},
});
const layout = {
    attr() { return this; }, append() { return this; }, call() {}, remove() {}, html() {}, text() {},
    style() { return this; },
    selectAll(tag) {
        if (tag !== "circle") return this;
        return {data: points => ({join: () => d3.selectAll(points.map(point => {
            const circle = new EventTarget();
            circle.setAttribute = () => {};
            circle.style = {setProperty() {}};
            circle.__data__ = point;
            return circle;
        }))})};
    },
};
vm.runInContext(navigation, context);
const start = html.indexOf("const derivedData =");
const end = html.indexOf("const activeCategories =", start);
assert.ok(start >= 0 && end > start);
const panels = vm.runInContext(html.slice(start, end) + "\n[derivedComponents, directComponents]", context);

async function check() {
    assert.deepEqual(Array.from(panels, panel => panel.circles.size()), [14666, 8098]);
    let resolved = 0;
    let fallback = 0;
    for (const panel of panels) {
        for (const circle of panel.circles.nodes()) {
            const point = circle.__data__;
            const expected = inventory.links[point.category + "/" + point.id] || inventory.links["*/" + point.id];
            location.href = notice.link = notice.textContent = undefined;
            circle.dispatchEvent(new Event("click"));
            await new Promise(resolve => setImmediate(resolve));
            if (expected) {
                assert.match(expected, /^\.\.\/pages\/normalized\/\d{6}\.html$/);
                assert.equal(location.href, expected, point.id);
                resolved++;
            } else {
                assert.equal(location.href, undefined, point.id);
                assert.match(notice.textContent, /No verified current record/);
                assert.equal(notice.link, "browser.html");
                fallback++;
            }
        }
    }
    assert.ok(resolved > 0);
    // Keep testing the fallback even if every historical point becomes resolvable.
    const unknown = panels[0].circles.node();
    unknown.__data__ = {category: "missing", id: "retired", url: "pages/retired.html"};
    location.href = notice.link = undefined;
    unknown.dispatchEvent(new Event("click"));
    await new Promise(resolve => setImmediate(resolve));
    assert.equal(location.href, undefined);
    assert.equal(notice.link, "browser.html");
    console.log({resolved, fallback});
}
check().catch(error => { console.error(error); process.exitCode = 1; });
