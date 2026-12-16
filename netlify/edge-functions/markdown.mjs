// Markdown content negotiation for AI agents.
//
// A request that prefers `Accept: text/markdown` gets the page's Markdown version
// (written at build time by python/generate_llms_full_txt.py), or a Markdown 404 if
// the page doesn't exist. Netlify only runs this function when the Accept header
// mentions text/markdown (see `config` below), so browser requests never reach it.
//
// This file imports nothing and uses only web globals, so `node --test` can load
// it as is. Tests: scripts/markdown-edge.test.mjs.

// The production origin. Canonical URLs always point here, including on deploy
// previews. NEXT_PUBLIC_HOSTNAME is only set for builds, so edge functions can't
// read it at runtime.
export const SITE_URL = "https://docs.streamlit.io";

const MARKDOWN = "text/markdown; charset=utf-8";

// The docs home page is a hand-built tile page with no Markdown copy of its own, so
// agents get the documentation index, which is Markdown and links every page's copy.
export const HOME_MARKDOWN = "/llms.txt";

// Custom headers from netlify.toml don't apply to responses an edge function
// builds itself, so these repeat the ones from its "/*" rule that matter here.
const SECURITY_HEADERS = {
  "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
  "X-Content-Type-Options": "nosniff",
};

const NOT_FOUND = `# Page not found

There's no page at this address on docs.streamlit.io. These pages can help you find what you're looking for:

- [Documentation index for agents (llms.txt)](${SITE_URL}/llms.txt)
- [API reference](${SITE_URL}/develop/api-reference)
- [Streamlit documentation home page](${SITE_URL}/)
- [Streamlit home page](https://streamlit.io)
`;

// Quality value for each media range in an Accept header.
function parseAccept(header) {
  const ranges = new Map();
  for (const part of header.split(",")) {
    const [range, ...params] = part.trim().toLowerCase().split(";");
    if (!range) continue;
    const q = params.map((p) => p.trim()).find((p) => p.startsWith("q="));
    const quality = q ? Number.parseFloat(q.slice(2)) : 1;
    ranges.set(range.trim(), Number.isNaN(quality) ? 0 : quality);
  }
  return ranges;
}

// Markdown only when the client names text/markdown and doesn't rank HTML higher.
// Browsers never name text/markdown, so they always get HTML.
export function prefersMarkdown(header) {
  if (!header) return false;
  const ranges = parseAccept(header);
  const markdown = ranges.get("text/markdown") ?? 0;
  const html =
    ranges.get("text/html") ?? ranges.get("text/*") ?? ranges.get("*/*") ?? 0;
  return markdown > 0 && markdown >= html;
}

// "/develop/" -> "/develop". Pages are exported without a trailing slash.
export const canonicalPath = (pathname) => pathname.replace(/\/+$/, "") || "/";

// Where a page's Markdown version lives: "/develop" -> "/develop.md", as written by
// python/mdx_to_markdown.py's markdown_path(). A dot in the last segment doesn't
// make a path a file: "/develop/api-reference/widgets/st.button" is a page and
// becomes ".../st.button.md". Only a ".md" path has no Markdown version of its own.
export function markdownPath(path) {
  if (path === "/") return HOME_MARKDOWN;
  return path.endsWith(".md") ? null : `${path}.md`;
}

function markdownResponse(request, body, status, extraHeaders = {}) {
  return new Response(request.method === "HEAD" ? null : body, {
    status,
    headers: {
      "Content-Type": MARKDOWN,
      Vary: "Accept",
      "Cache-Control": "public, max-age=0, must-revalidate",
      ...SECURITY_HEADERS,
      ...extraHeaders,
    },
  });
}

export default async function handler(request, context) {
  if (request.method !== "GET" && request.method !== "HEAD") return;
  if (!prefersMarkdown(request.headers.get("accept"))) return;

  const url = new URL(request.url);
  const path = canonicalPath(url.pathname);
  const markdown = markdownPath(path);

  if (markdown) {
    // Don't follow redirects: public/_redirects moves pages, e.g. everything under
    // "/develop/api-reference/testing/", and a moved page must stay a redirect.
    const page = await fetch(new URL(markdown, url), {
      method: request.method,
      redirect: "manual",
    });
    if (page.ok) {
      return markdownResponse(request, page.body, 200, {
        Link: `<${SITE_URL}${path}>; rel="canonical"`,
      });
    }
    await page.body?.cancel();
  }

  // No Markdown version. Let Netlify answer so redirects and non-page files (images,
  // sitemap.xml) still work, and only turn a real 404 into Markdown.
  const response = await context.next();
  if (response.status !== 404) return response;
  await response.body?.cancel();
  return markdownResponse(request, NOT_FOUND, 404);
}

export const config = {
  path: "/*",
  // Next.js assets never have a Markdown version. Unlike on streamlit.io, files can't
  // be excluded with "/*.*": a third of the pages have a dot in their last segment
  // (st.button, config.toml), so every other request still looks for a Markdown copy.
  excludedPath: ["/_next/*"],
  // Only run when the Accept header mentions Markdown. prefersMarkdown() makes
  // the exact call, e.g. "text/markdown;q=0.1, text/html" still gets HTML.
  header: { accept: "text/markdown" },
  // If the function fails, serve the page as if it didn't exist.
  onError: "bypass",
};
