# D Chill Spot

The public site is in `site/`. It uses static HTML, CSS, JavaScript and JSON. There is no build step.

## Local preview

From the project root with Python 3 installed, run

```sh
python -m http.server 8080 --bind 127.0.0.1 --directory site
```

Open [the homepage](http://127.0.0.1:8080/) or [the menu](http://127.0.0.1:8080/#menu). Opening index.html directly from disk can block the menu fetch.

## Deployment

For the existing Render Web Service, use the repository root, build command `yarn` and start command `yarn start`. The Node server uses Render's `PORT` and serves only `site/`. To test locally with Node 24 or newer, run `node server.mjs` and open http://localhost:10000/.

Review MENU-DATA-VALIDATION.md with the restaurant first, especially hidden products and Honey Henny prices. Publish only the contents of site/ to an HTTPS static host with index.html as the default document. No rewrite rules are needed. Keep the export and reports private. Set menu.json to revalidate on each visit. Use the published address ending in /#menu for the table QR code. Scan a proof on a phone before printing.

## Maintenance

Edit site/menu.json for small changes. Prices are numeric dollars. Use a positive price or a sizes map. Group options are additional charges, with zero indicating no extra charge. A max of zero means no limit specified. An item can belong to several categories. The full menu repeats shared products under each category and counts unique names. Search is scoped to the selected category. Other holds entries with no category.

To regenerate from Clover v2, back up manual edits first. This overwrites the JSON and report. Run with Python assertions enabled.

```sh
python -m pip install openpyxl
python import_menu.py "path/to/inventory-export-v2 (1).xlsx"
```

Verify new group links and fees when changing exports. The import assumes the original column order and named continuation rows. It stops on unexpected category links or ambiguous size group counts.

Replace temporary images in site/images using the same filenames. Use a wide 2:1 hero with the subject on the right and 3:2 category photos. The pictures map in app.js pairs category keys with file stems. The header and favicon use the official logo in site/images/d-chill-spot.png.

## Browser tests

With Node 24 or newer and Google Chrome installed, run from the project root. The test starts the Node server on a temporary loopback port and checks response policies and menu behavior. Set `SAVE_PREVIEWS=1` to save four homepage screenshots.

```sh
python -m pip install playwright
python test_site.py
```

# D-CHILL-SPOT-MAIN
