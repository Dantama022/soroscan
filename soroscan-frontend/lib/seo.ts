export const CANONICAL_SITE_URL =
  (process.env.NEXT_PUBLIC_SITE_URL || "https://soroscan.io").replace(/\/+$/, "");

export const PUBLIC_ROUTES = [
  "/",
  "/features",
  "/docs",
  "/developer-portal",
  "/login",
] as const;

export const PRIVATE_ROUTE_PREFIXES = [
  "/admin",
  "/settings",
  "/dashboard",
  "/organization",
  "/contracts",
  "/webhooks",
  "/live",
  "/performance",
  "/cost-analysis",
  "/alerts",
  "/reports",
  "/contract-dependencies",
  "/contract-upgrades",
  "/event-timeline",
  "/developer/api-explorer",
] as const;
