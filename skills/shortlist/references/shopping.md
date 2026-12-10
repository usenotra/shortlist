# ChatGPT Shopping and product data

For stores. ChatGPT shows product cards for many buying questions; Google's shopping experiences,
including in AI Mode, draw on `Product` structured data and Merchant Center feeds.

## Read the data (Notra)

Needs `shoppingTracking` on in `get_geo_settings` (which needs the `openai/chatgpt` engine). Each
scan asks every tracked prompt 3 times per language for shopping, because products vary run to run.

1. **Trigger rate first.** `triggerRate` = runs that showed any product ÷ runs. Every shopping rate
   divides by all runs, so a low trigger rate caps everything. A prompt that rarely shows products is
   a content question, not a shopping one.
2. **Brands:** `get_geo_shopping_brands`: the brand's visibility rate and average slot against other
   brands, carded (product card) vs mentioned (named in text).
3. **Products:** `get_geo_shopping_products`: which of the brand's products appear, and who sells
   them.
4. **Merchants:** `get_geo_shopping_merchants`: merchant share = product cards linking to a merchant
   ÷ all cards. A brand shown mostly through resellers or marketplaces loses the click.
5. **Issues:** `get_geo_shopping_issues`: Notra opens every carded merchant link once per scan.
   `price` = page price differs from the card by more than 1%; `stock` = out of stock or
   discontinued. These are the quickest fixes in this whole skill.

## Fix

- Keep price, availability, currency and variants identical across the feed, the `Product` markup
  and the visible page. A mismatch is the most common reason product data gets ignored or
  disapproved.
- For Google merchant listings the markup needs at least `name`, `image` and an `Offer` with a
  `price` above zero and a `priceCurrency`. Provide both structured data and a Merchant Center feed.
- ChatGPT's product results aren't ads; merchant data comes from third-party providers and OpenAI's
  merchant feed program, and Shopify stores are included through Shopify Catalog. Promise
  eligibility, never placement. Check each engine's current merchant docs before recommending a
  program.
- Product facts must also be in the page's HTML text: other engines read the visible page.
- Reviews: only real customers through normal channels; no incentives conditioned on rating, no
  suppression (FTC 16 CFR Part 465; `off-site.md`).

## Report

Trigger rate (runs), brand visibility rate (runs) and average slot vs the top 3 brands, merchant
share, and the open price and stock issues with URLs. Re-measure after fixes on the same prompts.
