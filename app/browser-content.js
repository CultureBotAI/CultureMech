// Bind the shared content facet component to CultureMech's native browser.
window.CultureMechContent = function (records, onChange) {
    const profile = window.culturemechContentProfile;
    const labels = window.culturemechContentStates;
    const shared = window.MechContentFacets;
    if (!profile || !labels || !shared) return null;

    const facets = shared.create(profile);
    const unknown = '?'.repeat(profile.features.length);
    const vector = record => record.content_vector ?? unknown;
    const counts = facets.counts(records.map(vector));
    const container = document.getElementById('contentControls');
    container.innerHTML = facets.controls(counts);
    container.hidden = false;
    document.getElementById('contentLegend').innerHTML = facets.legend();
    const controls = Array.from(container.querySelectorAll('[data-content-filter]'));
    controls.forEach(control => control.addEventListener('change', onChange));
    const strips = new Map();

    return {
        restore(params) {
            controls.forEach(control => {
                const state = params.get(control.name);
                if (Object.hasOwn(labels, state) && !Array.from(control.options).some(o => o.value === state)) {
                    control.add(new Option(labels[state] + ' (0)', state));
                }
                control.value = Object.hasOwn(labels, state) ? state : '';
            });
        },
        write(params) {
            controls.forEach(control => {
                if (control.value) params.set(control.name, control.value);
                else params.delete(control.name);
            });
        },
        clear() { controls.forEach(control => { control.value = ''; }); },
        matching() {
            const selected = Object.fromEntries(controls.map(c => [c.dataset.contentFilter, c.value]));
            const match = facets.matching(selected);
            return record => match(vector(record));
        },
        appendStrip(card, record) {
            const state = vector(record);
            if (!strips.has(state)) {
                const template = document.createElement('template');
                template.innerHTML = facets.strip(state);
                strips.set(state, template.content.firstElementChild);
            }
            card.appendChild(strips.get(state).cloneNode(true));
        }
    };
};
