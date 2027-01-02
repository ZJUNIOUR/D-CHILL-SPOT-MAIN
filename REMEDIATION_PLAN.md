# Remediation plan

1. Completed locally — server.mjs applies the browser policies before routing, including errors. site/index.html loads site/theme.js before CSS. Only dark and light are accepted as saved preferences. test_site.py runs the actual server on a temporary loopback port and shuts it down afterwards.
2. Before release — review the changes and run python test_site.py with Node, Python Playwright and Chrome installed. Check whether any legitimate site embeds the menu. Framing is disabled. For local preview use Node because the Python static preview does not apply these headers.
3. At an approved deployment — verify the effective HTTPS redirect, certificate, security headers, QR menu, theme, search and photo rendering through the hosting layer. Confirm the publish boundary excludes reports and backups. Review HTTPS coverage before enabling HSTS at the edge. No infrastructure configuration was changed here.
4. Maintenance — keep runtime and tooling versions supported, review dependency changes, restrict deployment permissions, and review public files before each release. Reassess authorization and data handling before introducing accounts, transactions or write APIs.

If a regression occurs, restore the previous server and homepage together. Retain the local reports and rerun tests before a new release.
