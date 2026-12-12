# Record content in CultureMech

The normalized catalogue’s **Record content** controls select the same documentation shown by each card’s signed strip. Selections combine with native search and filters. The browser also links to the generated static index, where every record and its strip is available without JavaScript.

| Cell | Detail-page content | Recorded | Not recorded |
| --- | --- | ---: | ---: |
| ID | An external identifier in the Overview section | 10,592 | 5,323 |
| Name | An original name shown alongside a different current name | 10,686 | 5,229 |
| Tag | An explicit `PMID:` or `DOI:` publication identifier in the notes of a curation event | 7 | 15,908 |

The counts cover all 15,915 normalized source records at `13c710de`. The citation field is intentionally scoped to tagged identifiers in the provenance table. Each source can be assessed for all three fields. An explicit question mark denotes an unassessed field. An incomplete export takes the unavailable path and links to the static index. A bookmarked filter for a known but empty cohort returns zero results.

The local profile lives in `src/culturemech/record_content.py`. The copy of the shared CLAW viewer under `src/culturemech/claw_facets/` includes its pinned revision and checksums. To refresh it, run `python PATH_TO_CLAW/src/kg_microbe_browser/facets.py refresh --claw PATH_TO_CLAW --revision FULL_COMMIT_SHA --dest src/culturemech/claw_facets` and regenerate the catalogue.

The normalized Pages renderer passes `--content-facets` to include the same profile in its static index. A malformed history with no identifiable publication tag yields an unassessed tag cell. A readable matching tag records its presence even when another event is malformed.

Run `python scripts/adhoc/check_catalogue_facets.py --source-only` to repeat the source census. After the normal Pages export and render, `python scripts/adhoc/check_catalogue_facets.py` compares every source with the JSON export, the linked record’s detail sections and the static index. Add `--browser` in an environment with Playwright and Chrome to exercise combined queries, cold empty bookmarks, back navigation and the static fallback.
