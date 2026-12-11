// Build the world map region outlines (an intermediate for build_raster.py).
//
// Source: world-atlas countries-50m.json (Natural Earth 1:50m, public domain).
// Countries are merged into the game's regions (data/regions.yaml). The output is an intermediate file
// for tools/worldmap/build_raster.py, which paints it into the map textures.
//
//   npm i topojson-client@3.1.0
//   node tools/worldmap/build_regions.js path/to/countries-50m.json regions.geo.json
const fs = require('fs');
const topo = require('topojson-client');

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

// Region outlines in longitude/latitude, in the order of GROUPS (region id 1, 2, ...), plus the borders
// between countries of the same region. Rings that cross the antimeridian are left for build_raster.py to unwrap.
const out = { regions: Object.keys(GROUPS), polygons: {}, other_land: [], borders: [] };
const rest = topo.merge(t, geoms.filter(g => SKIP.has(g.properties.name)));   // land outside the regions (Antarctica)
out.other_land = rest.type === 'Polygon' ? [rest.coordinates] : rest.coordinates;
for (const r of Object.keys(GROUPS)) {
  const g = topo.merge(t, geoms.filter(g => where[g.properties.name] === r));
  out.polygons[r] = g.type === 'Polygon' ? [g.coordinates] : g.coordinates;
}
out.borders = topo.mesh(t, t.objects.countries, (a, b) => a !== b && where[a.properties.name] === where[b.properties.name]
  && where[a.properties.name]).coordinates;
const r3 = v => Math.round(v * 1000) / 1000;
fs.writeFileSync(dst, JSON.stringify(out, (k, v) => typeof v === 'number' ? r3(v) : v));
console.log(dst, out.regions.join(', '));
