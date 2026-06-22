export const en = {
  site_name: 'NorPetro',
  site_tagline: 'North America Gas Prices',
  meta_description: 'Compare weekly gas prices in Mexico, the United States, and Canada. Data from official government sources.',

  nav_dashboard: 'Dashboard',
  nav_overview: 'Overview',
  nav_mexico: 'Mexico',
  nav_usa: 'United States',
  nav_canada: 'Canada',

  hero_title: 'Gas Prices in North America',
  hero_subtitle: 'Weekly comparison from official government sources',
  compare_unit: 'Regular unleaded · USD per liter',

  cheapest: 'cheapest',
  most_expensive: 'most expensive',
  vs_last_week: 'vs last week',
  updated_on: 'Updated',
  updated_weekly: 'Prices updated every Monday from official government sources. All prices shown in USD/L for cross-country comparison.',

  cheapest_this_week: 'Cheapest this week',
  see_all: 'See all',

  country_mexico: 'Mexico',
  country_usa: 'United States',
  country_canada: 'Canada',

  mexico_title: 'Gas Prices in Mexico',
  mexico_desc: 'Weekly average prices by state from the CRE (Energy Regulatory Commission). Prices in Mexican pesos per liter.',
  mexico_source: 'Source: CRE · datos.gob.mx',
  mexico_grade: 'Magna (regular)',

  usa_title: 'Gas Prices in the United States',
  usa_desc: 'Weekly average prices by state from the EIA (Energy Information Administration). Prices in US dollars per gallon.',
  usa_source: 'Source: EIA · eia.gov',
  usa_grade: 'Regular unleaded',

  canada_title: 'Gas Prices in Canada',
  canada_desc: 'Weekly average prices by province from Natural Resources Canada. Prices in Canadian dollars per liter.',
  canada_source: 'Source: NRCan · nrcan.gc.ca',
  canada_grade: 'Regular unleaded',

  th_region: 'State / Province',
  th_price: 'Price',
  th_usd_equiv: 'USD/L',
  th_national_avg: 'National avg.',

  footer_desc: 'Data for informational purposes only. Not affiliated with any government agency.',
  footer_sources: 'Data sources: CRE (Mexico) · EIA (United States) · NRCan (Canada)',

  dashboard_title: 'Gas Station Map',
  dashboard_meta: 'Interactive map of gas station prices across North America.',
  dashboard_country: 'Country',
  dashboard_state: 'State / Province',
  dashboard_city: 'City',
  dashboard_detect: 'Detect my location',
  dashboard_regular: 'Regular',
  dashboard_premium: 'Premium',
  dashboard_diesel: 'Diesel',
  dashboard_my_location: 'My location',
  dashboard_cheapest: 'Cheapest',
  dashboard_expensive: 'Most expensive',
  dashboard_state_avg: 'State averages',
  dashboard_prov_avg: 'Province averages',
  dashboard_note_mx: 'stations · Source: CRE',
  dashboard_note_us: 'state averages · Source: EIA',
  dashboard_note_ca: 'province averages · Source: NRCan',
} as const;

export type TranslationKey = keyof typeof en;
