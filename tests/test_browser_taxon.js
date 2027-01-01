// Render the browser's own result cards from the staged export.
const fs = require("node:fs");
const vm = require("node:vm");
const html = fs.readFileSync("browser.html", "utf8");
function findTaxonLink(element) {
    if (element.tag === "a" && element.textContent?.startsWith("TaxonMech:")) return element;
    for (const child of element.children || []) {
        const link = findTaxonLink(child);
        if (link) return link;
    }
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
    const link = findTaxonLink(context.createResultItem(recipe));
    links[recipe.id.split(":")[1]] = link?.href;
}
console.log(JSON.stringify(links));
