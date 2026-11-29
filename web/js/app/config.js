// Site configuration, read by js/app/analytics.js.
// POSTHOG_KEY is the public project key of the PostHog EU project (it ships in the page by design). Empty = no analytics
// script loads. CF_BEACON_TOKEN is the public site token of Cloudflare Web Analytics (it ships in the page by design);
// empty = no beacon loads. analytics.js injects both scripts under the same guard.
// Analytics stays off until this map has its own project. Do not reuse another site's keys.
export const POSTHOG_KEY = "";
export const POSTHOG_HOST = "";
export const POSTHOG_ASSETS = "";
export const CF_BEACON_TOKEN = "";
export const CF_BEACON_SRC = "";
