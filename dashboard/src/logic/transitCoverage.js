// Whether the native v3 analysis measured at least one expected transit.
// An event counts as covered only with enough points before, during and after the
// expected transit (see event() in main/photometry_v3.py). Transits at sector edges are
// not listed as events, so partial points can still appear in the folded plot.
//   NOT_COVERED – no expected transit was covered well enough to be measured
//   COVERED     – at least one expected transit was measured
//   UNKNOWN     – details not loaded or no native analysis available
export function transitWindowCoverage(candidate) {
  const metrics = candidate?.analysisIntegration?.sources?.native_v3?.metrics;
  if (!metrics) return { status: "UNKNOWN", covered: null };
  const events = Array.isArray(metrics.events) ? metrics.events : [];
  const covered = Number.isFinite(Number(metrics.covered_events))
    ? Number(metrics.covered_events)
    : events.filter((event) => event?.status === "MEASURED").length;
  return { status: covered > 0 ? "COVERED" : "NOT_COVERED", covered };
}
