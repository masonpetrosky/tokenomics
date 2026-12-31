// Pure calculation shared by the explorer and cross-language regression tests.
function hourlyRecords(records) {
  return records.filter(r => r.hourCost != null).map(r => ({
    ...r, taskCost: r.usage.taskUSD, api_cost: r.hourCost, share: r.hourShare
  }));
}

function inView(r, active, isSub, extra) {
  return active.has(r.pgrp) && (!isSub || (r.plan && (!r.extra || extra)));
}

function rankMarket(records, active, isSub, extra, subs, slope, apiIntercept, tier) {
  if (isSub && !tier) throw new Error("A subscription tier is required");
  const rows = records.filter(r => inView(r, active, isSub, extra))
    .map(r => {
      const mult = isSub && r.fees[tier] !== null ? subs[r.family] : 1;
      const eff_cost = r.api_cost / mult;
      return { ...r, eff_cost, mult, value: r.score - slope * Math.log2(eff_cost) };
    });
  if (!rows.length) return {rows, efficient: [], paretoRows: [], intercept: null};
  for (const r of rows) {
    r.pareto = !rows.some(t =>
      (t.eff_cost < r.eff_cost && t.score >= r.score) ||
      (t.eff_cost === r.eff_cost && t.score > r.score));
  }
  const efficient = rows.filter(r => r.pareto).sort((a,b) => a.eff_cost-b.eff_cost);
  const paretoRows = efficient.filter((r,i) => !i || r.eff_cost !== efficient[i-1].eff_cost);
  const intercept = isSub ? efficient.reduce((a,r) => a+r.value,0)/efficient.length : apiIntercept;
  rows.sort((a,b) => b.value-a.value || b.score-a.score || a.model.localeCompare(b.model));
  rows.forEach((r,i) => {
    r.expected = intercept + slope * Math.log2(r.eff_cost);
    r.sae = r.value - intercept;
    r.rank = i && r.value === rows[i-1].value ? rows[i-1].rank : i+1;
  });
  return {rows, efficient, paretoRows, intercept};
}

function planCrossover(rows, slope, tier) {
  const leader = rows[0];
  if (!leader || slope <= 0 || leader.fees[tier] == null) return null;
  const rival = rows.find(r => r.family !== leader.family);
  if (!rival) return null;
  return {rival, threshold: leader.mult * 2 ** ((rival.value - leader.value) / slope)};
}
