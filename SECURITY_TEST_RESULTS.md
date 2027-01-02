# Security test results

Command: python -u test_site.py from the project root. Node v24.22.3, Python Playwright, local Chrome. Temporary loopback server using the same server.mjs as the start script. No hosted target.

Observed exit code 0. Response checks passed. Widths 390, 1440, 768 and 320 passed. git diff --check passed.

## Local policy checklist

Each line contributes ten points for passing across the tested responses. This is an implementation checklist with no weighting for real-world threat or impact.

- PASS — GET homepage 200
- PASS — HEAD menu.json 200, JSON type and empty body
- PASS — missing test page 404
- PASS — POST root 405
- PASS — CSP default, script, framing, base and form directives
- PASS — X-Frame-Options DENY
- PASS — X-Content-Type-Options nosniff
- PASS — Referrer-Policy no-referrer
- PASS — Permissions-Policy camera, microphone and geolocation disabled
- PASS — no Set-Cookie or Access-Control-Allow-Origin on tested responses

## Browser regression

Verified favorites render, homepage navigation, stored theme selection, category names and prices against menu data, menu photo mappings and image decoding, options expansion, search and empty results, viewport fit and absence of captured page or console errors. These tests check policy compatibility, not resistance to exploitation. Only local HTTP was exercised. No production or third-party results are implied.
