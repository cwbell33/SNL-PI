const fInt = d3.format(',');
const int = (v) => (v === '' || v == null || isNaN(+v)) ? '' : fInt(Math.round(+v));
const dec = (k) => (v) => (v === '' || v == null || isNaN(+v)) ? '' : (+v).toFixed(k);
const txt = (v) => (v == null ? '' : String(v));
const measure = (rows, m) => { const r = rows.find((x) => x.measure === m); return r ? +r.value : null; };
const VERSIONS = ['time only', 'time and densities', 'trip parts', 'trip parts and rail', 'time difference and trip parts', 'route characteristics'];
const TERMS = [['constant', 'Constant'], ['minutes_transit_minus_car', 'Transit minus driving (min)'], ['ride_minus_car_min', 'Riding minus driving (min)'], ['ride_min', 'Riding (min)'], ['wait_and_walk_min', 'Waiting and walking (min)'], ['boardings', 'Boardings'], ['car_min', 'Driving (min)'], ['rail_min', 'On rail (min, on top of riding)'], ['late_min', 'Expected minutes late'], ['crowded_min', 'Minutes on crowded stretches'], ['ln_job_density_work', 'ln(job density at work)'], ['ln_population_density_home', 'ln(population density at home)']];
const COST = {none: 'No travel cost (baseline)', car_min: 'Driving time', distance_km: 'Straight-line distance', transit_min: 'Transit time'};

dash.calc('g_params', {inputs: ['gravity_params'], title: 'Gravity model fits, 2024', description: 'Rows for 2024 fitted on 2024 data; CPC (commuters in the right tract pair) as a percent.', fn: (params) => params.filter((r) => r.year === '2024' && r.beta_from_year === '2024').map((r) => ({model: COST[r.cost] + (r.cost === 'none' ? '' : ', ' + r.deterrence + ' decay'), beta: +(+r.beta).toFixed(4), cpc_pct: +(100 * r.cpc).toFixed(1), km_model: +r.mean_km_model, km_observed: +r.mean_km_observed})).sort((a, b) => b.cpc_pct - a.cpc_pct)});

dash.calc('g_county', {inputs: ['county_flows'], title: 'Commuters between counties, 2024', description: 'Driving-time model with exponential decay; flows within a county left out.', fn: (flows) => flows.filter((r) => r.year === '2024' && r.cost === 'car_min' && r.deterrence === 'exponential' && r.home_county !== r.work_county).map((r) => ({pair: r.home_county + ' to ' + r.work_county, observed: Math.round(+r.observed), model: Math.round(+r.model)}))});

dash.calc('counts', {inputs: ['count_fit'], title: 'Fit to traffic counts', description: 'Daily commute car trips against counts: rank correlation, and commute trips as a percent of the count (median).', fn: (fit) => fit.filter((r) => ['WSDOT interstate', 'WSDOT other state route', 'SDOT arterial', 'All'].includes(r.group)).map((r) => ({group: r.group, matched: +r.matched, rank_corr: +r.spearman_rank_correlation, commute_share_pct: Math.round(100 * r.median_trips_to_count_ratio)}))});

dash.calc('capacity', {inputs: ['capacity_commute', 'capacity_bg'], title: 'Capacity used, commuters only and with background', description: 'Share of capacity used (percent) and road-direction km over capacity at equilibrium, 7-8 a.m.', fn: (commute, withbg) => commute.filter((r) => r.road_type !== 'Local streets').map((r) => { const b = withbg.find((x) => x.road_type === r.road_type) || {}; return {road_type: r.road_type, used_commute_pct: +(100 * r.share_of_capacity_used_equilibrium).toFixed(1), used_bg_pct: +(100 * b.share_of_capacity_used_equilibrium).toFixed(1), km_over_commute: +r.km_over_capacity_equilibrium, km_over_bg: +b.km_over_capacity_equilibrium}; })});

dash.calc('nhts_pct', {inputs: ['nhts'], title: 'Transit trips starting 6:45-8:44 a.m.', description: 'NHTS 2022 weighted shares as percents, with 95% intervals.', fn: (n) => n.map((r) => ({purpose: r.purpose, share_pct: +(100 * r.weighted_share).toFixed(1), low_pct: +(100 * r.ci95_low).toFixed(1), high_pct: +(100 * r.ci95_high).toFixed(1), trips: +r.unweighted_trips}))});

dash.calc('sens', {inputs: ['mc_sens'], title: 'Transit share under each change', description: 'Regional transit share of car and transit commutes between tracts, percent, and the change from as modelled.', fn: (s) => { const base = +(s.find((r) => r.case === 'as modelled') || {}).transit_share; return s.map((r) => ({case: r.case, share_pct: +(100 * r.transit_share).toFixed(2), change_pts: +(100 * (r.transit_share - base)).toFixed(2)})); }});

dash.calc('regression', {inputs: ['mc_se'], title: 'Regression table', description: 'Coefficient (bootstrap standard error) by version; a dagger marks a 95% interval that includes zero.', fn: (se) => TERMS.map(([p, label]) => { const row = {term: label}; VERSIONS.forEach((v, i) => { const r = se.find((x) => x.version === v && x.parameter === p); const k = r && Math.abs(+r.estimate) >= 0.1 ? 3 : 4; row['v' + (i + 1)] = r ? (+r.estimate).toFixed(k) + ' (' + (+r.bootstrap_se).toFixed(k) + ')' + ((+r.ci95_low < 0 && +r.ci95_high > 0) ? ' †' : '') : ''; }); return row; })});

dash.calc('headline', {inputs: ['gravity_params', 'summary_bg', 'summary_commute', 'background_check', 'bottlenecks', 'bottlenecks_arterial', 'nhts', 'mc_sens'], title: 'Figures quoted in the text', description: 'Single values quoted in sentences, each taken from its source file.', fn: (params, sbg, scm, chk, bn, art, nhts, sens) => { const best = params.find((r) => r.year === '2024' && r.beta_from_year === '2024' && r.cost === 'car_min' && r.deterrence === 'exponential') || {}; const base = params.find((r) => r.year === '2024' && r.cost === 'none') || {}; const share = (c) => +(s => s ? 100 * s.transit_share : NaN)(sens.find((r) => r.case === c)); const nh = (p) => +(100 * (nhts.find((r) => r.purpose === p) || {}).weighted_share).toFixed(1); const delay = (rows) => Math.round(d3.sum(rows, (r) => +r.delay_vehicle_hours)); return [{cpc_pct: +(100 * best.cpc).toFixed(1), base_pct: +(100 * base.cpc).toFixed(1), commuters: +best.commuters_between_tracts, half_min: +(Math.LN2 / best.beta).toFixed(1), peak_cars: measure(sbg, 'peak_hour_car_trips'), trip_bg: measure(sbg, 'average_trip_minutes_equilibrium'), trip_commute: measure(scm, 'average_trip_minutes_equilibrium'), trip_free: measure(scm, 'average_trip_minutes_no_congestion'), bg_vkm_m: +(measure(sbg, 'background_vehicle_km') / 1e6).toFixed(1), peak_share_pct: +(100 * (chk[0] || {}).value).toFixed(1), sub_primary: +(chk[1] || {}).value, sub_secondary: +(chk[2] || {}).value, bn_count: bn.length, bn_delay: delay(bn), bn_top20: delay(bn.slice(0, 20)), art_count: art.length, art_delay: delay(art), nhts_other_pct: nh('other'), nhts_commute_pct: nh('commute (home-based work)'), mc_base_pct: +share('as modelled').toFixed(1), mc_wait_pct: +share('waits halved (frequency doubled), walking unchanged').toFixed(1), mc_ride_pct: +share('riding 10% faster on every transit trip').toFixed(1), mc_drive_pct: +share('every drive 10% slower').toFixed(1)}]; }});

function figure(name, field, fmt) {
  dash.draw(name, (el) => { const d = dash.data('headline'); const r = d.status === 'ok' && d.data && d.data[0]; el.textContent = r && r[field] != null && !isNaN(r[field]) ? (fmt ? fmt(r[field]) : String(r[field])) : '—'; });
}
[['h-cpc', 'cpc_pct'], ['h-base', 'base_pct'], ['h-half', 'half_min'], ['h-trip-bg', 'trip_bg'], ['h-trip-commute', 'trip_commute'], ['h-trip-free', 'trip_free'], ['h-bgvkm', 'bg_vkm_m'], ['h-peakshare', 'peak_share_pct'], ['h-subp', 'sub_primary'], ['h-subs', 'sub_secondary'], ['h-nhts-other', 'nhts_other_pct'], ['h-nhts-commute', 'nhts_commute_pct'], ['h-mc-base', 'mc_base_pct'], ['h-mc-wait', 'mc_wait_pct'], ['h-mc-ride', 'mc_ride_pct'], ['h-mc-drive', 'mc_drive_pct']].forEach(([n, f]) => figure(n, f, dec(1)));
[['h-commuters', 'commuters'], ['h-peakcars', 'peak_cars'], ['h-bn-count', 'bn_count'], ['h-bn-delay', 'bn_delay'], ['h-bn-top20', 'bn_top20'], ['h-art-count', 'art_count'], ['h-art-delay', 'art_delay']].forEach(([n, f]) => figure(n, f, int));

function cell(name, source, field, fmt) {
  dash.draw(name, (el) => { const d = dash.data(source); const r = d.status === 'ok' && d.data && d.data[0]; el.textContent = r ? (fmt ? fmt(r[field]) : txt(r[field])) : '—'; });
}
cell('h-worst-road', 'bottlenecks', 'road');
cell('h-worst-dir', 'bottlenecks', 'direction');
cell('h-worst-where', 'bottlenecks', 'where');
cell('h-worst-delay', 'bottlenecks', 'delay_vehicle_hours', int);
dash.draw('h-rid-ratio', (el) => { const d = dash.data('ridership_fit'); const r = d.status === 'ok' && d.data.find((x) => x.group === 'All matched'); el.textContent = r ? (+r.median_ratio).toFixed(3) : '—'; });

function table(name, source, cols, opts) {
  opts = opts || {};
  dash.draw(name, (tb) => {
    const d = dash.data(source);
    if (d.status !== 'ok') {
      const tr = document.createElement('tr'); const td = document.createElement('td'); td.colSpan = cols.length;
      td.textContent = d.status === 'error' ? 'This table could not load.' : '—'; tr.appendChild(td); tb.replaceChildren(tr); return;
    }
    let rows = d.data;
    if (opts.filter) rows = rows.filter(opts.filter);
    if (opts.limit) rows = rows.slice(0, opts.limit);
    tb.replaceChildren(...rows.map((r) => {
      const tr = document.createElement('tr');
      if (opts.key) tr.dataset.key = opts.key.map((k) => encodeURIComponent(r[k])).join(',');
      if (opts.hi && opts.hi(r)) tr.className = 'cm-hi';
      cols.forEach(([f, fmt, num]) => { const td = document.createElement('td'); td.textContent = fmt ? fmt(r[f], r) : txt(r[f]); if (num) td.className = 'n'; tr.appendChild(td); });
      return tr;
    }));
  });
}

table('t-gravity', 'g_params', [['model'], ['beta', txt, 1], ['cpc_pct', dec(1), 1], ['km_model', dec(1), 1], ['km_observed', dec(1), 1]], {key: ['model']});
table('t-county', 'g_county', [['pair'], ['observed', int, 1], ['model', int, 1]], {key: ['pair']});
table('t-counts', 'counts', [['group'], ['matched', int, 1], ['rank_corr', dec(3), 1], ['commute_share_pct', txt, 1]], {key: ['group']});
table('t-background', 'background', [['highway'], ['background_vehicles_per_lane_hour', dec(1), 1], ['source'], ['counts_used', int, 1], ['middle_half_low', dec(1), 1], ['middle_half_high', dec(1), 1]], {key: ['highway'], filter: (r) => +r.counts_used > 0});
table('t-capacity', 'capacity', [['road_type'], ['used_commute_pct', dec(1), 1], ['used_bg_pct', dec(1), 1], ['km_over_commute', int, 1], ['km_over_bg', int, 1]], {key: ['road_type']});
const BN = [['road'], ['direction'], ['where'], ['km', dec(1), 1], ['delay_vehicle_hours', int, 1], ['peak_volume', int, 1], ['of_which_background', int, 1], ['capacity_per_hour', int, 1], ['volume_capacity_ratio', dec(2), 1]];
table('t-bottlenecks', 'bottlenecks', [['rank', txt, 1]].concat(BN), {key: ['rank'], limit: 10});
table('t-arterial', 'bottlenecks_arterial', [['arterial_rank', txt, 1], ['rank', txt, 1]].concat(BN).concat([['possible_loading_artifact', (v) => (+v ? 'yes' : '')]]), {key: ['arterial_rank'], limit: 10});
table('t-ridership', 'ridership_fit', [['group'], ['routes', int, 1], ['spearman_rank_correlation', dec(3), 1], ['median_ratio', dec(3), 1], ['metro_rides', int, 1], ['model_boardings', int, 1]], {key: ['group'], filter: (r) => r.spearman_rank_correlation !== '' && r.spearman_rank_correlation != null});
const AGENCY = {king_county_metro: 'King County Metro', sound_transit: 'Sound Transit', community_transit: 'Community Transit', pierce_transit: 'Pierce Transit', everett_transit: 'Everett Transit', washington_state_ferries: 'Washington State Ferries', seattle_monorail: 'Seattle Monorail'};
table('t-routes', 'routes', [['agency_feed', (v) => AGENCY[v] || txt(v).replace(/_/g, ' ')], ['route'], ['mode'], ['peak_trips_per_hour', dec(1), 1], ['scheduled_speed_kmh', dec(1), 1], ['metro_weekday_pct_late', txt, 1], ['model_morning_boardings', int, 1], ['metro_scale_factor', txt, 1], ['share_of_passenger_km_over_capacity_with_other_metro_riders', txt, 1]], {key: ['agency_feed', 'route'], limit: 12});
table('t-nhts', 'nhts_pct', [['purpose'], ['share_pct', dec(1), 1], ['low_pct', dec(1), 1], ['high_pct', dec(1), 1], ['trips', int, 1]], {key: ['purpose']});
table('t-mcfit', 'mc_fit', [['version'], ['parameters', txt, 1], ['tract_share_correlation', dec(3), 1], ['weighted_rmse_points', dec(2), 1], ['held_out_weighted_rmse_points', dec(2), 1], ['rho_squared_vs_one_share', dec(3), 1]], {key: ['version'], hi: (r) => r.version === 'time difference and trip parts'});
table('t-regression', 'regression', [['term'], ['v1', txt, 1], ['v2', txt, 1], ['v3', txt, 1], ['v4', txt, 1], ['v5', txt, 1], ['v6', txt, 1]], {key: ['term']});
table('t-sens', 'sens', [['case'], ['share_pct', dec(2), 1], ['change_pts', (v) => (+v > 0 ? '+' : '') + (+v).toFixed(2), 1]], {key: ['case']});
