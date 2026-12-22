import sitemap from "@/app/sitemap";
import robots from "@/app/robots";
import {
  CANONICAL_SITE_URL,
  PRIVATE_ROUTE_PREFIXES,
  PUBLIC_ROUTES,
} from "@/lib/seo";

describe("SEO metadata routes", () => {
  it("generates an indexable, deduplicated sitemap of public routes", () => {
    const entries = sitemap();
    const urls = entries.map((entry) => entry.url);

    expect(urls).toEqual(
      PUBLIC_ROUTES.map((route) =>
        route === "/" ? CANONICAL_SITE_URL : `${CANONICAL_SITE_URL}${route}`,
      ),
    );
    expect(new Set(urls).size).toBe(urls.length);
    expect(urls.every((url) => /^https?:\/\//.test(url))).toBe(true);

    for (const prefix of PRIVATE_ROUTE_PREFIXES) {
      expect(urls.some((url) => url === `${CANONICAL_SITE_URL}${prefix}` ||
        url.startsWith(`${CANONICAL_SITE_URL}${prefix}/`))).toBe(false);
    }
  });

  it("blocks authenticated prefixes and points to the canonical sitemap", () => {
    const rules = robots().rules;
    const rule = Array.isArray(rules) ? rules[0] : rules;
    const disallow = rule?.disallow;

    expect(disallow).toBeDefined();
    for (const prefix of PRIVATE_ROUTE_PREFIXES) {
      expect(disallow).toContain(prefix);
      expect(disallow).toContain(`${prefix}/`);
    }
    expect(disallow).not.toContain("/");
    expect(robots().sitemap).toBe(`${CANONICAL_SITE_URL}/sitemap.xml`);

    for (const route of PUBLIC_ROUTES) {
      if (route !== "/") {
        expect(disallow).not.toContain(route);
        expect(disallow).not.toContain(`${route}/`);
      }
    }
  });

  it("normalizes a trailing slash in the canonical site URL", () => {
    expect(CANONICAL_SITE_URL).not.toMatch(/\/$/);
  });
});
