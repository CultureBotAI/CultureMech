// Render the browser's own result cards from the staged export.
const fs = require("node:fs");
const vm = require("node:vm");
const html = fs.readFileSync("browser.html", "utf8");
function* mechLinks(element) {
    if (element.tag === "a" && (element.className === "cross-mech-chip" ||
        element.href?.includes("culturebotai.github.io/"))) yield element;
    for (const child of element.children || []) yield* mechLinks(child);
}
const context = vm.createContext({
    window: {},
    dispatchEvent() {},
    CustomEvent: class {},
    content: null,
    document: {
        createElement(tag) {
            return {tag, children: [], style: {}, appendChild(child) { this.children.push(child); }};
        },
        createTextNode: text => ({textContent: text}),
    },
});
vm.runInContext(fs.readFileSync("schema.js", "utf8"), context);
vm.runInContext(fs.readFileSync("data.js", "utf8"), context);
vm.runInContext(html.slice(html.indexOf("function createResultItem("), html.indexOf("function triggerDownload(")), context);
const links = {};
for (const recipe of context.window.culturemechData) {
    const anchors = [...mechLinks(context.createResultItem(recipe))];
    if (process.argv.includes("--all")) {
        links[recipe.id.split(":")[1]] = anchors.map(a => [a.href, a.textContent]);
        continue;
    }
    const link = anchors.find(a => a.href.includes("/TaxonMech/pages/"));
    if (link?.href.includes("browse.html?") && !link.textContent.includes("Search TaxonMech")) {
        throw new Error("TaxonMech search must be labelled as a search");
    }
    links[recipe.id.split(":")[1]] = link?.href ?? null;
}
console.log(JSON.stringify(links));
