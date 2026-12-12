/* Classic script for native result cards, table rows and sharded search indexes. */
(() => {
  "use strict";
  const states = new Map([
    ["+", {name: "present", mark: "+", label: "Recorded"}],
    ["-", {name: "missing", mark: "−", label: "Not recorded"}],
    ["?", {name: "unassessed", mark: "?", label: "Not assessed"}],
    ["/", {name: "inapplicable", mark: "/", label: "Inapplicable"}],
  ]);
  const codes = new Map(Array.from(states, ([code, state]) => [state.name, code]));
  const entities = {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#x27;"};
  const escape = text => text.replace(/[&<>"']/g, character => entities[character]);

  function create(profile) {
    if (profile?.version !== 1 || !Array.isArray(profile.features) || !profile.features.length) {
      throw new TypeError("Expected a version 1 profile with a nonempty feature list");
    }
    const positions = new Map();
    const shorts = new Set();
    const features = profile.features.map(({key, short, label}, index) => {
      if (typeof key !== "string" || !/^[a-z][a-z0-9-]*$/.test(key) || positions.has(key)) {
        throw new TypeError("Invalid or repeated record-content feature key");
      }
      if (![short, label].every(value => typeof value === "string" && value.trim())) {
        throw new TypeError("Expected a short label and full label for " + key);
      }
      if (shorts.has(short)) throw new TypeError("Ambiguous record-content short label: " + short);
      shorts.add(short);
      positions.set(key, index);
      return {key, short: escape(short), label: escape(label)};
    });
    function check(vector) {
      if (typeof vector !== "string" || vector.length !== features.length || /[^+?/-]/.test(vector)) {
        throw new TypeError("Invalid record-content vector for this profile");
      }
    }
    function strip(vector) {
      check(vector);
      const descriptions = [];
      const cells = features.map(({key, short, label}, index) => {
        const state = states.get(vector[index]);
        const description = label + ": " + state.label;
        descriptions.push(description);
        return '<span data-feature="' + key + '" data-state="' + state.name +
          '" aria-hidden="true" title="' + description + '"><span class="mech-content-mark">' +
          state.mark + '</span>' + short + '</span>';
      });
      return '<span class="mech-content-strip" role="img" aria-label="' +
        descriptions.join(". ") + '">' + cells.join("") + '</span>';
    }
    function legend() {
      const labels = features.map(({short, label}) => short + " = " + label).join(" · ");
      const symbols = Array.from(states.values(), state => state.mark + " " + state.label).join(" · ");
      return '<div class="mech-content-legend"><p>' + labels + '</p><p>' + symbols + '</p></div>';
    }
    function counts(vectors) {
      const totals = Object.fromEntries(features.map(({key}) => [
        key, Object.fromEntries(Array.from(codes.keys(), name => [name, 0])),
      ]));
      for (const vector of vectors) {
        check(vector);
        features.forEach(({key}, i) => { totals[key][states.get(vector[i]).name]++; });
      }
      return totals;
    }
    function controls(totals, keys) {
      const included = new Set(keys ?? positions.keys());
      for (const key of included) {
        if (!positions.has(key)) throw new TypeError("Unknown record-content control key: " + key);
      }
      const selects = [];
      for (const {key, label} of features) {
        if (!included.has(key)) continue;
        const options = ['<option value="">Any</option>'];
        for (const {name, label: text} of states.values()) {
          const n = totals[key][name];
          if (!Number.isSafeInteger(n) || n < 0) throw new TypeError("Invalid record count for " + key);
          if (n || name === "present" || name === "missing") {
            options.push('<option value="' + name + '">' + text + ' (' + n + ')</option>');
          }
        }
        selects.push('<label><span>' + label + '</span><select data-content-filter="' + key +
          '" name="content-' + key + '">' + options.join("") + '</select></label>');
      }
      return '<fieldset class="mech-content-filters"><legend>Record content</legend>' +
        selects.join("") + '</fieldset>';
    }
    function matching(selection) {
      if (selection === null || typeof selection !== "object") {
        throw new TypeError("Filter selection must be a plain object");
      }
      const prototype = Object.getPrototypeOf(selection);
      // An ordinary object's prototype is its realm's Object.prototype.
      if (prototype !== null &&
          (Object.getPrototypeOf(prototype) !== null || !Object.hasOwn(prototype, "constructor"))) {
        throw new TypeError("Filter selection must be a plain object");
      }
      const constraints = [];
      for (const key of Reflect.ownKeys(selection)) {
        if (!positions.has(key)) throw new TypeError("Unknown record-content filter key: " + String(key));
        const name = selection[key];
        if (name === "") continue;
        if (!codes.has(name)) throw new TypeError("Unknown filter state for " + key);
        constraints.push([positions.get(key), codes.get(name)]);
      }
      return vector => {
        check(vector);
        return constraints.every(([position, code]) => vector[position] === code);
      };
    }
    return {strip, legend, counts, controls, matching};
  }
  globalThis.MechContentFacets = {create};
})();
