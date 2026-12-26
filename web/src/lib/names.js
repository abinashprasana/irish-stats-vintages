import { shortTitle } from "./format.js";

// What each series is called on the page. The sources' own titles run to a dozen words.
const NAMES = {
  cpi_all_items: "Consumer prices",
  residential_property_prices: "House prices",
  unemployment_rate: "Unemployment (CSO)",
  gdp_constant_prices: "GDP",
  modified_domestic_demand: "Domestic demand",
  goods_exports: "Goods exports",
  retail_sales_volume: "Retail sales",
  ecb_hicp_annual_rate: "Inflation (HICP)",
  oecd_unemployment_rate: "Unemployment (OECD)",
  oecd_gdp_growth: "GDP growth (OECD)",
  oecd_retail_volume_growth: "Retail growth (OECD)",
};

export const nameOf = (series) => NAMES[series.series_id] ?? shortTitle(series.title);
