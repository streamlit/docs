// Run with `npm test`. Tests netlify/edge-functions/markdown.mjs, which serves
// Markdown to requests that ask for it. The last test also checks the real .md
// copies in public/ when `make llms-full` has been run.

import assert from "node:assert/strict";
import fs from "node:fs";
import { test } from "node:test";
import { fileURLToPath } from "node:url";

import handler, {
  canonicalPath,
  config,
  markdownPath,
  prefersMarkdown,
} from "../netlify/edge-functions/markdown.mjs";

const BROWSER = "text/html,application/xhtml+xml,*/*;q=0.8";
const PREFERS_MARKDOWN = [
  "text/markdown",
  "text/markdown, text/html;q=0.9",
  "*/*, text/markdown",
];
const PREFERS_HTML = [BROWSER, "text/markdown;q=0.1, text/html", ""];

const PREVIEW = "https://deploy-preview-1--streamlit-docs.netlify.app";
const BUTTON = "/develop/api-reference/widgets/st.button";

function request(path, accept = "text/markdown", method = "GET") {
  return new Request(`${PREVIEW}${path}`, {
    method,
    headers: { accept },
  });
}

// Stubs fetch with the given files, keyed by path. Every other path is a 404.
function serveFiles(t, files) {
  return t.mock.method(globalThis, "fetch", async (url) => {
    const { pathname } = new URL(url);
    return pathname in files
      ? new Response(files[pathname], {
          headers: { "Content-Type": "text/markdown; charset=utf-8" },
        })
      : new Response("Not found", { status: 404 });
  });
}

// A Netlify context whose next() returns what the CDN would have served.
function context(response = new Response("<html></html>")) {
  const calls = [];
  return {
    calls,
    next: async () => {
      calls.push("next");
      return response;
    },
  };
}

test("a page's Markdown version is its URL plus .md, as python/mdx_to_markdown.py writes it", () => {
  const cases = {
    "/": "/llms.txt",
    "/develop": "/develop.md",
    "/develop/": "/develop.md",
    "/get-started/installation": "/get-started/installation.md",
    // A dot in the last segment doesn't make a page a file.
    [BUTTON]: `${BUTTON}.md`,
    "/develop/api-reference/configuration/config.toml":
      "/develop/api-reference/configuration/config.toml.md",
    "/develop/api-reference/text/st.html":
      "/develop/api-reference/text/st.html.md",
    // A Markdown copy has no Markdown copy of its own.
    "/develop.md": null,
  };
  for (const [pathname, expected] of Object.entries(cases))
    assert.equal(markdownPath(canonicalPath(pathname)), expected, pathname);
});

test("prefersMarkdown only when text/markdown ranks at least as high as HTML", () => {
  for (const accept of PREFERS_MARKDOWN)
    assert.equal(prefersMarkdown(accept), true, accept);
  for (const accept of PREFERS_HTML)
    assert.equal(prefersMarkdown(accept), false, accept);
});

test("the Accept prefilter lets every Markdown request through, and no browser request", () => {
  const prefilter = new RegExp(config.header.accept);
  for (const accept of PREFERS_MARKDOWN)
    assert.ok(prefilter.test(accept), accept);
  assert.ok(!prefilter.test(BROWSER));
});

test("the function isn't excluded for pages with a dot in their URL", () => {
  // Netlify's globs: "*" matches anything, slashes included. Excluding "/*.*",
  // as streamlit.io does for files, would drop a third of the docs.
  const excluded = (pathname) =>
    config.excludedPath.some((glob) =>
      new RegExp(`^${glob.replaceAll("*", ".*")}$`).test(pathname),
    );
  assert.ok(excluded("/_next/static/chunks/main.js"));
  for (const pathname of ["/", "/develop", BUTTON, "/a/config.toml"])
    assert.ok(!excluded(pathname), pathname);
});

test("a page with a Markdown version is served as Markdown at its own URL", async (t) => {
  const fetch = serveFiles(t, { "/develop.md": "# Develop\n" });
  const ctx = context();
  const response = await handler(request("/develop/"), ctx);

  assert.equal(response.status, 200);
  assert.equal(
    response.headers.get("content-type"),
    "text/markdown; charset=utf-8",
  );
  assert.equal(response.headers.get("vary"), "Accept");
  assert.equal(
    response.headers.get("link"),
    '<https://docs.streamlit.io/develop>; rel="canonical"',
  );
  assert.equal(
    response.headers.get("strict-transport-security"),
    "max-age=31536000; includeSubDomains",
  );
  assert.equal(response.headers.get("x-content-type-options"), "nosniff");
  assert.equal(response.headers.get("x-robots-tag"), null);
  assert.equal(await response.text(), "# Develop\n");
  assert.equal(
    String(fetch.mock.calls[0].arguments[0]),
    `${PREVIEW}/develop.md`,
  );
  assert.deepEqual(ctx.calls, []);
});

test("an API page with a dot in its URL is served as Markdown", async (t) => {
  const fetch = serveFiles(t, { [`${BUTTON}.md`]: "# st.button\n" });
  const response = await handler(request(BUTTON), context());
  assert.equal(response.status, 200);
  assert.equal(await response.text(), "# st.button\n");
  assert.equal(
    response.headers.get("link"),
    `<https://docs.streamlit.io${BUTTON}>; rel="canonical"`,
  );
  assert.equal(
    String(fetch.mock.calls[0].arguments[0]),
    `${PREVIEW}${BUTTON}.md`,
  );
});

test("the home page's Markdown version is the documentation index", async (t) => {
  const fetch = serveFiles(t, { "/llms.txt": "# Streamlit documentation\n" });
  const response = await handler(request("/"), context());
  assert.equal(response.status, 200);
  assert.equal(
    response.headers.get("content-type"),
    "text/markdown; charset=utf-8",
  );
  assert.equal(await response.text(), "# Streamlit documentation\n");
  assert.equal(
    response.headers.get("link"),
    '<https://docs.streamlit.io/>; rel="canonical"',
  );
  assert.equal(String(fetch.mock.calls[0].arguments[0]), `${PREVIEW}/llms.txt`);
});

test("without a Markdown version, Netlify's redirect still applies", async (t) => {
  serveFiles(t, {});
  const redirect = new Response(null, {
    status: 301,
    headers: { Location: "/develop/api-reference/app-testing/st.testing" },
  });
  const response = await handler(
    request("/develop/api-reference/testing/st.testing"),
    context(redirect),
  );
  assert.equal(response, redirect);
});

test("a redirected .md doesn't count as the page's Markdown version", async (t) => {
  // "/old/*" redirects, so "/old/x.md" would answer 301 too. fetch must not
  // follow it, or the old URL would serve the new page's Markdown as a 200.
  const fetch = t.mock.method(
    globalThis,
    "fetch",
    async () =>
      new Response(null, {
        status: 301,
        headers: { Location: "/new/x.md" },
      }),
  );
  const redirect = new Response(null, {
    status: 301,
    headers: { Location: "/new/x" },
  });
  const response = await handler(request("/old/x"), context(redirect));
  assert.equal(fetch.mock.calls[0].arguments[1].redirect, "manual");
  assert.equal(response, redirect);
});

test("a non-page file is left to Netlify", async (t) => {
  serveFiles(t, {});
  const file = new Response("User-agent: *\n", {
    headers: { "Content-Type": "text/plain" },
  });
  const response = await handler(request("/robots.txt"), context(file));
  assert.equal(response, file);
});

test("a missing page is a Markdown 404 that points agents somewhere useful", async (t) => {
  serveFiles(t, {});
  const response = await handler(
    request("/nope-xyz"),
    context(new Response("<html>404</html>", { status: 404 })),
  );
  const body = await response.text();

  assert.equal(response.status, 404);
  assert.equal(
    response.headers.get("content-type"),
    "text/markdown; charset=utf-8",
  );
  assert.equal(response.headers.get("vary"), "Accept");
  assert.equal(
    response.headers.get("strict-transport-security"),
    "max-age=31536000; includeSubDomains",
  );
  assert.ok(body.length >= 20);
  assert.match(body, /^# Page not found\n/);
  assert.ok(body.includes("https://docs.streamlit.io/llms.txt"));
  assert.ok(body.includes("https://docs.streamlit.io/develop/api-reference"));
  assert.ok(body.includes("https://streamlit.io"));
});

test("a Markdown copy isn't looked up as a page, and a missing one is a Markdown 404", async (t) => {
  const fetch = serveFiles(t, {});
  const found = new Response("# Develop\n", {
    headers: { "Content-Type": "text/markdown; charset=utf-8" },
  });
  assert.equal(await handler(request("/develop.md"), context(found)), found);

  const missing = await handler(
    request("/nope-xyz.md"),
    context(new Response("<html>404</html>", { status: 404 })),
  );
  assert.equal(missing.status, 404);
  assert.match(await missing.text(), /^# Page not found\n/);
  assert.equal(fetch.mock.callCount(), 0);
});

test("HEAD gets the Markdown headers and no body", async (t) => {
  const fetch = serveFiles(t, { "/develop.md": "# Develop\n" });
  const response = await handler(
    request("/develop", "text/markdown", "HEAD"),
    context(),
  );
  assert.equal(response.status, 200);
  assert.equal(
    response.headers.get("content-type"),
    "text/markdown; charset=utf-8",
  );
  assert.equal(response.body, null);
  assert.equal(fetch.mock.calls[0].arguments[1].method, "HEAD");

  const missing = await handler(
    request("/nope-xyz", "text/markdown", "HEAD"),
    context(new Response(null, { status: 404 })),
  );
  assert.equal(missing.status, 404);
  assert.equal(missing.body, null);
});

test("requests that don't prefer Markdown pass through untouched", async (t) => {
  const fetch = serveFiles(t, { "/develop.md": "# Develop\n" });
  for (const accept of PREFERS_HTML) {
    const ctx = context();
    assert.equal(await handler(request("/develop", accept), ctx), undefined);
    assert.deepEqual(ctx.calls, []);
  }
  assert.equal(
    await handler(request("/develop", "text/markdown", "POST"), context()),
    undefined,
  );
  assert.equal(fetch.mock.callCount(), 0);
});

const PUBLIC_DIR = fileURLToPath(new URL("../public", import.meta.url));
const COPIES = fs.existsSync(PUBLIC_DIR)
  ? fs
      .readdirSync(PUBLIC_DIR, { recursive: true })
      .filter((file) => file.endsWith(".md"))
      .map((file) => `/${file.split("\\").join("/")}`)
  : [];

test(
  "generated copies: every page's .md is where the edge function looks",
  { skip: COPIES.length === 0 && "run `make llms-full` first" },
  () => {
    for (const copy of COPIES) {
      const page = copy.slice(0, -".md".length);
      assert.equal(markdownPath(canonicalPath(page)), copy, copy);
    }
    assert.ok(fs.existsSync(`${PUBLIC_DIR}${markdownPath("/")}`));
  },
);
