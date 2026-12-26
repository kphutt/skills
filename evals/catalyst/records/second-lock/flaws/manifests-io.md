The plan says the rewrite must keep browsing behaviour, then chooses pages that are built once, ahead of time. The old site built each page on request and took the heading and the onward links from the address the visitor came in on. A page built once cannot hold that, so the HTML the server sends has the wrong heading and links, and only a script in the browser can put them right. The plan does not notice this loss, which leaves visitors without JavaScript with no working trail.

The project's own words later: https://github.com/TheOutdoorProgrammer/manifests.io/blob/99831ffaaffebfeaacd9c11348389441fb620eb6/adr/0002-render-contextual-react-pages-inside-the-go-backend.md

> Canonical prerendering cannot represent arbitrary path and circular-reference history, and browser-only updates lost working links when JavaScript was unavailable.

Where it could be seen that day: "The requested rewrite must preserve browsing behavior and public links, run on Cloud Run, and reuse maintained OpenAPI packages." (plan, Context). The clash is in the old page that this same commit deletes, pages/[item]/[version]/[resource]/index.tsx in the parent commit: lines 260-265 read `linked` from each request's query, and line 92 prints it as the heading.
