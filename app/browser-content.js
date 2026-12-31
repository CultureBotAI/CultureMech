// Bind the shared content facet component to CultureMech's native browser.
window.CultureMechContent = function (records, onChange) {
    const profile = window.culturemechContentProfile;
    const labels = window.culturemechContentStates;
    const shared = window.MechContentFacets;
    if (!profile || !labels || !shared) return null;

    const facets = shared.create(profile);
    const vector = record => record.content_vector;
    const counts = facets.counts(records.map(vector));
    const container = document.getElementById('contentControls');
    const legend = document.getElementById('contentLegend');
    if (!container || !legend || typeof facets.matching({}) !== 'function') return null;
    const template = document.createElement('template');
    template.innerHTML = facets.controls(counts);
    const legendHtml = facets.legend();
    const controls = Array.from(template.content.querySelectorAll('[data-content-filter]'));
    if (controls.length !== profile.features.length ||
        controls.some((control, i) => control.dataset.contentFilter !== profile.features[i].key)) return null;
    function pruneEmptyOptions() {
        container.querySelectorAll('option[data-empty-bookmark]:not(:checked)').forEach(option => option.remove());
    }
    controls.forEach(control => control.addEventListener('change', () => {
        pruneEmptyOptions();
        onChange();
    }));
    legend.innerHTML = legendHtml;
    container.replaceChildren(template.content);
    container.hidden = false;
    const strips = new Map();

    return {
        restore(params) {
            controls.forEach(control => {
                const state = params.get(control.name);
                if (Object.hasOwn(labels, state) && !Array.from(control.options).some(o => o.value === state)) {
                    const option = new Option(labels[state] + ' (0)', state);
                    option.dataset.emptyBookmark = '';
                    control.add(option);
                }
                control.value = Object.hasOwn(labels, state) ? state : '';
            });
            pruneEmptyOptions();
        },
        write(params) {
            controls.forEach(control => {
                if (control.value) params.set(control.name, control.value);
                else params.delete(control.name);
            });
        },
        clear() {
            controls.forEach(control => { control.value = ''; });
            pruneEmptyOptions();
        },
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
