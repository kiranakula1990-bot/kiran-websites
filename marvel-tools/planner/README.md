# Marvel plan-approval pages: generator and checks

These scripts are kept outside `marvelconsultants/` on purpose, so they are not served on the public site.

- `content.py`: all text for the 5 plan-approval pages (calculator page and 4 guides).
- `build_pages.py`: regenerates each page's `index.html` and `index.md` from `content.py`. It uses the `/real-estate/bbmp-plan-approval/` page as the header and footer template.
- `index_pages.py`: adds the pages to `sitemap.xml`, `llms.txt` and `llms-full.txt`.
- `check_pages.py`: checks JSON-LD, internal links, encoding and HTML tags.
- `funnel_links.py`: one-off script used to add calculator links to existing pages. Already applied.

Fee rates are not in these scripts. They live in `marvelconsultants/assets/js/plan-rates.js`, each with its source and date.

Run from the site folder:

    cd marvelconsultants
    python ../marvel-tools/planner/build_pages.py
    python ../marvel-tools/planner/check_pages.py

After that, commit and push to `main` to deploy.
