# Books Cost Calculator

Compares the yearly cost of QuickBooks Online or Desktop with Xero, Zoho Books and Wave at published US list prices, with source links and check dates for every figure.

A free tool from [Diamond Ray Inc](mailto:support@liteflow.app). Questions and corrections: support@liteflow.app.

## Local Rules API

The rules data behind several Diamond Ray tools comes from **[Local Rules API](https://local-rules.vercel.app/)**, a citation-backed lookup of local business rules from official government sources (read-only public endpoint: `https://local-rules.vercel.app/v1/`). This repository links back to it so you can look up the same kind of records for your own city.

## Disclaimer: accuracy and no reliance

This tool gives general, informational estimates only. It is not financial, tax, legal or investment advice. Prices, rates and terms change and may be out of date or wrong. Verify with the official source and a qualified professional before making any decision.

Everything here is provided "as is", without warranty of any kind (see the LICENSE). Diamond Ray Inc and the contributors are not liable for decisions made using this software or its data.

## Trademarks and affiliation

Company, product and brand names are the property of their owners and are used only to identify the things being discussed. This project is not affiliated with, endorsed by or sponsored by Intuit, QuickBooks, Xero, Zoho and Wave. No third-party logos or trademarked artwork are included.

## Data and sources

| File | What it is |
|---|---|
| `src/prices.json` | US list prices for QuickBooks Online and Desktop, Xero, Zoho Books and Wave, each with a source link and a check date. |

Licensing of the data: Prices and terms are facts read from each company's public pages on the dates shown in the data. Descriptions are written in our own words. No company logos, images, screenshots or marketing copy are included.

## Run it

Needs Python 3.10+ and (for the tests only) Node 18+. The build uses the Python standard library only.

```bash
cd src && python3 build.py      # writes the static site to dist/
cd .. && python3 -m http.server 8000 --directory dist   # open http://127.0.0.1:8000
```

Optional:
- `cd src && python3 pdfgen.py` renders the PDF downloads and social image (needs `pip install playwright` and a Chrome/Chromium install).

## Tests

- browser checks such as `python3 tests/calc_check.py http://127.0.0.1:8000` or `tests/e2e_check.py` (need `pip install playwright`, a running local server, and the build above; each file's header shows its default port)
- `python3 tests/check.py http://127.0.0.1:PORT` crawls the built site (headers, SEO, links, banned-string scan). It expects Cloudflare Pages-style `_headers`, so run it against `npx wrangler pages dev dist --port PORT`; some checks also request third-party sites.

## Data refresh scripts

`scripts/` has manual helpers that re-read the cited public pages and report differences. Run them by hand; nothing here runs on a schedule.

## License

MIT. See [LICENSE](LICENSE). Copyright (c) 2026 Diamond Ray Inc.
