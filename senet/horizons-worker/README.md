# NASA/JPL Horizons proxy for the Senet research model

GitHub Pages is static hosting; it cannot run a server-side request. Browser JavaScript cannot read the JPL response when the API does not grant the site's origin CORS access. The previous public CORS relay returned HTTP 401 and has been removed.

This folder contains a minimal Cloudflare Worker that forwards requests only to the official JPL Horizons API and adds the CORS headers required by the browser. It does not need an API key and does not store observations.

## Deploy

1. Create a Cloudflare account and open Workers & Pages.
2. Create a Worker named, for example, senet-horizons.
3. Replace its starter code with the contents of worker.js, then deploy.
4. Copy the Worker URL, typically https://senet-horizons.YOUR-SUBDOMAIN.workers.dev.
5. In the Senet research model, paste that URL plus /horizons into the Your JPL proxy URL field.
6. Fetch an ephemeris. The page sends the encoded JPL request through your Worker.

## Security and limits

- The Worker allows only HTTPS requests to ssd.jpl.nasa.gov/api/horizons.api; it is not a general-purpose proxy.
- CORS is open because the endpoint returns public astronomical data and the static research page has no authenticated user session.
- This minimal Worker does not add rate limiting. Keep it for this research use, not as a general public proxy.
- The Worker forwards JPL's status and response body; JPL errors remain visible to the model.
- If you do not want to deploy a Worker, open the exact JPL request in a new tab or download CSV from the Horizons interface and use the model's CSV importer.
