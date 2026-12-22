import type { MetadataRoute } from "next";

import { CANONICAL_SITE_URL, PRIVATE_ROUTE_PREFIXES } from "@/lib/seo";

export default function robots(): MetadataRoute.Robots {
  return {
    rules: {
      userAgent: "*",
      allow: "/",
      disallow: PRIVATE_ROUTE_PREFIXES.flatMap((prefix) => [prefix, `${prefix}/`]),
    },
    sitemap: `${CANONICAL_SITE_URL}/sitemap.xml`,
  };
}
