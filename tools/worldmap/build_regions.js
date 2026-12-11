// Build the world map region outlines (web/map/regions.json).
//
// Source: world-atlas countries-50m.json (Natural Earth 1:50m, public domain).
// Countries are merged into the game's regions (data/regions.yaml) and projected
// with the Natural Earth projection, matching tools/worldmap/build_raster.py.
//
//   npm i topojson-client@3.1.0
//   node tools/worldmap/build_regions.js path/to/countries-50m.json web/map/regions.json
const fs = require('fs');
const topo = require('topojson-client');

const W = 1000, LAT_TOP = 84, LAT_BOTTOM = -58;
const fx = p => { const p2 = p * p, p4 = p2 * p2; return 0.870700 - 0.131979 * p2 + p4 * (-0.013791 + p4 * (0.003971 * p2 - 0.001529 * p4)); };
const fy = p => { const p2 = p * p, p4 = p2 * p2; return p * (1.007226 + p2 * (0.015085 + p4 * (-0.044475 + 0.028874 * p2 - 0.005916 * p4))); };
const rad = d => d * Math.PI / 180;
const K = W / (2 * Math.PI * fx(0)), Y0 = fy(rad(LAT_TOP)), H = K * (Y0 - fy(rad(LAT_BOTTOM)));
// the outline of the globe at the map's crop, for clipping
function outline() {
  const pts = [];
  for (let lat = LAT_TOP; lat >= LAT_BOTTOM; lat -= 1) pts.push(project([180, lat]));
  for (let lat = LAT_BOTTOM; lat <= LAT_TOP; lat += 1) pts.push(project([-180, lat]));
  return 'M' + pts.map(([x, y]) => `${r1(x)},${r1(y)}`).join('L') + 'Z';
}
const project = ([lon, lat]) => {
  lat = Math.max(LAT_BOTTOM, Math.min(LAT_TOP, lat));
  const p = rad(lat);
  return [W / 2 + K * rad(lon) * fx(p), K * (Y0 - fy(p))];
};

// Roughly the World Bank regions. Anything not listed is an error, so new data can't slip through.
const GROUPS = {
  north_america: ['United States of America', 'Canada', 'Greenland', 'Bermuda', 'St. Pierre and Miquelon'],
  latin_america: ['Mexico', 'Guatemala', 'Belize', 'Honduras', 'El Salvador', 'Nicaragua', 'Costa Rica', 'Panama',
    'Cuba', 'Jamaica', 'Haiti', 'Dominican Rep.', 'Puerto Rico', 'Bahamas', 'Turks and Caicos Is.', 'Cayman Is.',
    'British Virgin Is.', 'U.S. Virgin Is.', 'Anguilla', 'St-Martin', 'Sint Maarten', 'St-Barthélemy',
    'St. Kitts and Nevis', 'Antigua and Barb.', 'Montserrat', 'Dominica', 'Saint Lucia', 'St. Vin. and Gren.',
    'Barbados', 'Grenada', 'Trinidad and Tobago', 'Aruba', 'Curaçao', 'Colombia', 'Venezuela', 'Guyana', 'Suriname',
    'Ecuador', 'Peru', 'Brazil', 'Bolivia', 'Paraguay', 'Chile', 'Argentina', 'Uruguay', 'Falkland Is.',
    'S. Geo. and the Is.'],
  europe: ['Iceland', 'Faeroe Is.', 'Ireland', 'United Kingdom', 'Isle of Man', 'Guernsey', 'Jersey', 'Portugal', 'Spain',
    'Andorra', 'France', 'Monaco', 'Belgium', 'Netherlands', 'Luxembourg', 'Germany', 'Denmark', 'Norway', 'Sweden',
    'Finland', 'Åland', 'Estonia', 'Latvia', 'Lithuania', 'Poland', 'Czechia', 'Slovakia', 'Austria', 'Switzerland',
    'Liechtenstein', 'Italy', 'San Marino', 'Vatican', 'Malta', 'Slovenia', 'Croatia', 'Bosnia and Herz.', 'Serbia',
    'Montenegro', 'Kosovo', 'Albania', 'Macedonia', 'Greece', 'Bulgaria', 'Romania', 'Hungary', 'Moldova', 'Ukraine',
    'Belarus', 'Russia', 'Cyprus', 'Georgia', 'Armenia', 'Azerbaijan', 'Kazakhstan', 'Uzbekistan', 'Turkmenistan',
    'Kyrgyzstan', 'Tajikistan'],
  middle_east: ['Morocco', 'W. Sahara', 'Algeria', 'Tunisia', 'Libya', 'Egypt', 'Turkey', 'N. Cyprus', 'Syria', 'Lebanon',
    'Israel', 'Palestine', 'Jordan', 'Iraq', 'Iran', 'Kuwait', 'Saudi Arabia', 'Bahrain', 'Qatar',
    'United Arab Emirates', 'Oman', 'Yemen'],
  africa: ['Mauritania', 'Mali', 'Niger', 'Chad', 'Sudan', 'S. Sudan', 'Eritrea', 'Djibouti', 'Ethiopia', 'Somalia',
    'Somaliland', 'Senegal', 'Gambia', 'Guinea-Bissau', 'Guinea', 'Sierra Leone', 'Liberia', "Côte d'Ivoire",
    'Burkina Faso', 'Ghana', 'Togo', 'Benin', 'Nigeria', 'Cameroon', 'Central African Rep.', 'Eq. Guinea', 'Gabon',
    'Congo', 'Dem. Rep. Congo', 'Uganda', 'Kenya', 'Rwanda', 'Burundi', 'Tanzania', 'Angola', 'Zambia', 'Malawi',
    'Mozambique', 'Zimbabwe', 'Namibia', 'Botswana', 'South Africa', 'Lesotho', 'eSwatini', 'Madagascar', 'Comoros',
    'Mauritius', 'Seychelles', 'Cabo Verde', 'São Tomé and Principe', 'Saint Helena'],
  south_asia: ['Afghanistan', 'Pakistan', 'India', 'Nepal', 'Bhutan', 'Bangladesh', 'Sri Lanka', 'Maldives',
    'Siachen Glacier', 'Br. Indian Ocean Ter.'],
  east_asia: ['China', 'Hong Kong', 'Macao', 'Taiwan', 'Mongolia', 'North Korea', 'South Korea', 'Japan', 'Myanmar',
    'Thailand', 'Laos', 'Cambodia', 'Vietnam', 'Malaysia', 'Singapore', 'Brunei', 'Indonesia', 'Timor-Leste',
    'Philippines', 'Papua New Guinea', 'Australia', 'New Zealand', 'Solomon Is.', 'Vanuatu', 'New Caledonia', 'Fiji',
    'Palau', 'Micronesia', 'Guam', 'N. Mariana Is.', 'Marshall Is.', 'Nauru', 'Kiribati', 'Samoa', 'American Samoa',
    'Tonga', 'Niue', 'Cook Is.', 'Wallis and Futuna Is.', 'Fr. Polynesia', 'Pitcairn Is.', 'Norfolk Island',
    'Ashmore and Cartier Is.', 'Indian Ocean Ter.'],
};
const SKIP = new Set(['Antarctica', 'Fr. S. Antarctic Lands', 'Heard I. and McDonald Is.']);

const [src, dst] = process.argv.slice(2);
const t = JSON.parse(fs.readFileSync(src, 'utf8'));
const geoms = t.objects.countries.geometries;
const where = {};
for (const [r, names] of Object.entries(GROUPS)) for (const n of names) where[n] = r;
const missing = geoms.map(g => g.properties.name).filter(n => !where[n] && !SKIP.has(n));
if (missing.length) throw new Error('countries without a region: ' + missing.join(', '));

const r1 = v => Math.round(v * 10) / 10;
// Drop rings too small to see, and points closer than `tol` to the last one kept.
function ringPath(ring, tol = 0.6, minArea = 0.8) {
  const pts = ring.map(project);
  let a = 0;
  for (let i = 0; i < pts.length; i++) { const [x1, y1] = pts[i], [x2, y2] = pts[(i + 1) % pts.length]; a += x1 * y2 - x2 * y1; }
  if (Math.abs(a / 2) < minArea) return '';
  const kept = [pts[0]];
  for (const p of pts.slice(1)) { const q = kept[kept.length - 1]; if (Math.hypot(p[0] - q[0], p[1] - q[1]) >= tol) kept.push(p); }
  if (kept.length < 3) return '';
  return 'M' + kept.map(([x, y]) => `${r1(x)},${r1(y)}`).join('L') + 'Z';
}
// A ring that crosses the antimeridian (Chukotka, Fiji) is drawn twice, unwrapped east and west;
// the map clips everything to the globe outline.
const crosses = ring => ring.some((p, i) => i && Math.abs(p[0] - ring[i - 1][0]) > 180);
function ringPaths(ring) {
  if (!crosses(ring)) return ringPath(ring);
  const u = [ring[0]];      // unwrap: keep each longitude within 180 degrees of the previous one
  for (const [x, y] of ring.slice(1)) { const px = u[u.length - 1][0]; u.push([x + 360 * Math.round((px - x) / 360), y]); }
  const lo = Math.min(...u.map(p => p[0])), hi = Math.max(...u.map(p => p[0]));
  return ringPath(u) + (hi > 180 ? ringPath(u.map(([x, y]) => [x - 360, y])) : '') + (lo < -180 ? ringPath(u.map(([x, y]) => [x + 360, y])) : '');
}
const geoPath = g => (g.type === 'Polygon' ? [g.coordinates] : g.coordinates)
  .map(poly => poly.map(ringPaths).join('')).join('');

const out = { width: W, height: r1(H), outline: outline(), regions: {}, borders: '' };
for (const r of Object.keys(GROUPS)) {
  out.regions[r] = geoPath(topo.merge(t, geoms.filter(g => where[g.properties.name] === r)));
}
// country borders inside a region (faint lines) — arcs shared by two countries of the same region
out.borders = topo.mesh(t, t.objects.countries, (a, b) => a !== b && where[a.properties.name] === where[b.properties.name]
  && where[a.properties.name]).coordinates.filter(line => !crosses(line)).map(line => {
  const pts = line.map(project), kept = [pts[0]];
  for (const p of pts.slice(1)) { const q = kept[kept.length - 1]; if (Math.hypot(p[0] - q[0], p[1] - q[1]) >= 0.6) kept.push(p); }
  if (kept[kept.length - 1] !== pts[pts.length - 1]) kept.push(pts[pts.length - 1]);
  return 'M' + kept.map(([x, y]) => `${r1(x)},${r1(y)}`).join('L');
}).join('');
fs.writeFileSync(dst, JSON.stringify(out));
console.log(dst, Object.fromEntries(Object.entries(out.regions).map(([k, v]) => [k, v.length])), 'borders', out.borders.length);
