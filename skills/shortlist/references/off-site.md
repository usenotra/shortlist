# Off-site

Contents: why off-site matters · building the target list · consistent positioning · playbooks by
source type · lines not to cross

Third-party pages carry a lot of weight in AI answers. Academic comparisons show ChatGPT and similar
engines citing earned editorial sources far more often than brand-owned pages on product questions.
In industry data, the factor that tracks AI Overview brand visibility most closely is how often the
brand is mentioned across the web, ahead of backlinks. Both results are correlational and tilt
toward big brands. Still, they point the same way: much of what an engine says about a brand comes
from what other sites say about it.

## Building the target list

A generic list of "sites AI likes" is the wrong starting point, because global citation-share
numbers shift by study, by engine and by month. Build the list from the brand's own data instead:

1. Start with the **lost prompts**: unbranded, competitors present, brand absent.
2. Collect every URL cited for them, per engine. Notra's `list_cited_source_scores` classifies each
   domain (`sourceClass`) and scores it, and `list_geo_shelf_sources` shows who is listed on each
   page. Rank them with `scripts/analyze_geo.py outreach`.
3. Sort every URL the brand doesn't own into a type:
   - **Editorial / listicle:** "best X" roundups, reviews and comparisons on publisher or affiliate sites
   - **Review platforms:** G2, Capterra, TrustRadius, Trustpilot, app stores and category-specific sites
   - **UGC:** Reddit threads, forums, Quora, Stack Exchange, YouTube videos and LinkedIn posts
   - **Reference:** Wikipedia, Wikidata, industry directories and standards bodies
   - **Competitor-owned:** their docs, comparison pages and blogs
4. Rank the targets by **how many lost prompts and engines cite them**. One roundup cited for nine
   prompts on three engines matters more than ten pages cited once each.
5. Note for each target whether the brand is missing, listed but poorly described or listed
   accurately. Then choose the matching play below.

Cited sources turn over quickly, and a large share of cited URLs
changes from one run to the next.

Vendor roundups deserve a look of their own. In Notra's email API data (Nov 2026, 818 answers) four
of the top ten cited domains led with a vendor's "best email API" roundup, and an untracked vendor's
domain was the most cited at 21% of answers (D9 in `evidence.md`, "Notra data", *Measured*). When a
competitor's roundup is cited, its description of the brand is what engines repeat. Those hosts are
competitor-owned and not pitch targets, so the move is a correction request or an owned comparison
page.

Only pitch neutral parties: publishers, list authors, directories and communities. A company that
sells a competing product is never a target, so remove competitor-owned hosts before you build the
list. In one practitioner audit, nearly all of the top 40 cited hosts were rivals' blogs, and the
real asks sat in the independent hosts further down. For each target, record whether it already
lists the brand and where. If you can tell why it leaves the brand out, note that too (it was
written before a launch, or it only includes products with public pricing).

## Shelf space in Notra

Notra calls a third-party page that engines cited for tracked prompts a shelf. After every scan it
reads the most cited pages and records, for the brand and each tracked competitor, whether they
appear, at what position and whether there is a link. Treat it as a pipeline:

1. Call `list_cited_source_scores` with `opportunity: "outreach_target"` and
   `sort: "opportunity_score"` for editorial pages, and with `opportunity: "community"` for threads.
2. Open each page and confirm the placement yourself. `brandState` can be out of date, and pages
   marked `blocked` need a manual look.
3. The team opens a ticket on the shelf in the dashboard and moves it through Open, In progress,
   Won, Lost or Dismissed.
4. Once the brand is on the page, mark it On shelf and watch the prompts that cite that page.

## Drafts (never send)

- **Correction request** to a page that has a fact wrong. Say what's wrong, give the correct fact
  and a link that proves it, and add one line on why it matters to their readers. Keep it under 100
  words.
- **List inclusion request** to the author of a cited "best X" list. Explain why the brand meets
  their criteria, give one fact that sets it apart and include a link, all in under 100 words. Warn
  the user that most of these get ignored or answered with a price, and that paid placement must be
  labeled sponsored.
- **Community reply** in a thread engines cite. Write one only where the brand really answers the
  question, make it a useful answer and state the affiliation ("I work on X").
- **Profile text** for review sites, Crunchbase, LinkedIn and GitHub, so the one-line description is
  identical everywhere.

## Consistent positioning

Engines build a brand's description from many pages at the same time. If those pages agree on what
the brand is and who it serves, the answer repeats that. If they disagree, the answer hedges, goes
with the version repeated most or holds on to an old one. This is usually the reason a brand gets
mentioned without being recommended for the need it cares about (`measurement.md`, "The four-step
ladder"). The sources the engine reads don't link the brand to that need in the buyer's words.

1. **Write the canonical description.** Keep it to one short paragraph covering the category, the
   audience, the two or three things that set the brand apart and the pricing model. Use the
   category name buyers already use rather than a coined one. Every profile in the next step should
   be able to quote it.
2. **List every place the description appears.** Begin with the profiles engines cite for branded
   and lost prompts. Then go through the usual set: review platforms, Crunchbase, the LinkedIn
   company page, Wikidata, app marketplaces, partner and integration directories, social bios and
   the press boilerplate.
3. **Hold each one against the canonical description.** Look for a wrong category, an outdated
   segment ("for startups" after a move upmarket), old pricing, retired product names or a missing
   use case. Fix the profiles the brand controls first, then ask publishers to fix the rest (see
   Corrections below).
4. **Turn the use case into a third-party fact.** For the brand to be recommended "for agencies",
   pages it doesn't own have to say it works well for agencies. That means reviews from agency
   customers, case studies published by partners and roundups that list it in that category.
5. **Check branded answers again** once the changes are live. Old descriptions often linger for
   weeks.

A rebrand, merger or repositioning leaves the old description everywhere and the new one nowhere.
Redirect the old product URLs, update all profiles in a single pass, state plainly on the site what
the brand used to be called and start with the most-cited pages that still tell the old story.

## Playbooks by source type

**Editorial and listicles.** Find out who writes the page and how often it gets updated. Give them a
reason to add the brand: a genuine differentiator, original data, a free account to try or a fix for
an outdated description. Start with pages engines cite across several prompts. Affiliate lists do
sell placements. If the user goes that way, the placement has to be labeled sponsored on the page,
and it is advertising rather than earned coverage.

**Review platforms.** Claim the profiles and bring their facts (pricing, category, features,
screenshots) in line with the site. Ask real customers for reviews through the usual channels, and
never write or buy reviews. Answer negative reviews with facts, since engines quote them.

Review rules are law as well as platform policy. In the US, the FTC's Trade Regulation Rule on the
Use of Consumer Reviews and Testimonials (16 CFR Part 465, effective 21 Oct 2024) covers fake and
AI-generated reviews, incentives that depend on a positive review, undisclosed insider reviews and
review suppression. It also covers review and comparison sites the brand runs itself. 16 CFR 465.6,
"Company-controlled review websites or entities", reads: "It is an unfair or deceptive act or
practice and a violation of this part for a business to materially misrepresent, expressly or by
implication, that a website, organization, or entity that it controls, owns, or operates provides
independent reviews or opinions, other than consumer reviews, about a category of businesses,
products, or services including the business or one or more of the products or services it sells"
(<https://www.ecfr.gov/current/title-16/part-465/section-465.6>). So a self-ranked "best X" list or
an "independent" comparison site the brand owns has to say who runs it. Suppression means
hiding reviews because of their rating while presenting the remaining ones as representative.
Neutral moderation is fine when the criteria ignore sentiment and apply to all reviews (abuse,
personal data, spam, false content). Google Maps is stricter. Its content policy bans every
incentive for a review, disclosed or not, and bans asking only happy customers. On your own site,
review or rating markup about your own business (`LocalBusiness` or any `Organization`) can't earn
Google's review stars.

**Reddit, forums and communities.** Take part openly as a company representative. Answer questions
in the threads engines cite, help without selling and correct factual errors with a source. Never use
sock-puppet accounts, astroturfing, bought upvotes or aged accounts. Communities notice, moderators
delete it, and Google's spam policies define spam to include "attempting to manipulate generative
AI responses in Google Search".

**Discord.** Since 16 Nov 2026 Discoverable Discord servers get a public Server Web Page that search
engines can index and assistants can cite, and channel messages follow from mid-December 2026.
Neither includes content from before its launch. A public help channel becomes a community source
(<https://www.usenotra.com/blog/how-to-get-discord-help-channels-into-google-and-ai-search>).

**YouTube.** In industry data, video mentions correlate strongly with AI visibility, and engines
cite YouTube directly, though not equally: AI Overviews cited it in 44% to 70% of answers in Notra's
November panel and the ChatGPT app in none (D3). Publish demos, tutorials and comparisons with accurate titles, descriptions,
chapters and transcripts, because engines read the text rather than the video. Independent creator
reviews are earned media. Paid ones must be disclosed.

**Wikipedia and Wikidata.** Wikipedia enforces strict rules on notability and conflicts of interest,
so employees and agencies shouldn't write or edit the brand's article. They can suggest corrections
on the talk page, backed by independent sources and with the relationship disclosed. Notability
comes from independent coverage, which is the editorial play above. Wikidata entries for the
organization (official website, founding date, identifiers) are easier to keep accurate, and they
feed knowledge graphs.

**Press and original research.** Data that journalists and bloggers cite produces the third-party
mentions engines depend on. One credible study cited by twenty pages is worth more than twenty press
releases, and releases sent only over the wire rarely get cited. Keep keyword-rich anchor links out
of releases: Google's link spam policy lists "links with optimized anchor text in articles, guest
posts, or press releases distributed on other sites". Mark such links `rel="nofollow"` or
`rel="sponsored"`. Put the report's main findings in crawlable text as well, not only in a gated PDF
or an image.

**Awards, badges and "#1" press releases.** Agencies now sell these as AI shortcuts: an award the
agency itself runs ("Vancouver Dining Awards"), a badge for the winner's site, and a release that
calls the client "the #1 concrete contractor in Fort Worth", syndicated to hundreds of news sites.
The bet is that repetition gets the claim into AI Overviews. Treat them as follows:

- An award the brand or its agency created and gives out is not independent recognition. Calling it
  one is the inauthentic mention Google's AI guide warns about, and to buyers it can be a misleading
  claim. Don't recommend it. Real awards from bodies that judge entries are fine to show.
- A syndicated release repeats one claim from one source. It isn't independent coverage, its links
  fall under the link spam policy quoted above, and a "#1" or "best" claim needs evidence the brand
  can show. Releases with real news or data are fine; write them for the journalists who might cover
  them, not for the wire's syndication count.
- If the user is already doing either, say what the risk is in calibrated words: it "matches what
  Google calls inauthentic mentions" and "may need substantiation as an advertising claim; check
  with counsel". Practitioners report that it works for now in local search; that is anecdotal
  (*Published*, vendor claim), and so were self-ranked lists until they were demoted.

**Specialists and proof pages.** A narrow, explicit position gets recommended for specific requests
more easily than a do-everything one: "emergency plumbing in Montrose, 24/7" fits "emergency plumber
near me in Montrose" better than "plumbing services". Say who the service is for in plain words on
each service page. Put case studies, reviews and team bios with qualifications in the main
navigation, so an engine checking whether a recommendation will help can find the evidence. Keep up
with reviews on Yelp, Trustpilot or Google: engines read the bad ones too.

**Partners and integrations.** Partner directories, marketplace listings and integration docs on
other companies' sites are third-party pages that describe what the brand can do in concrete terms.
Keep them up to date.

**Corrections.** When a wrong fact comes from a third-party page, send the publisher the correct fact
with a source. Begin with the most cited pages. Old reviews and stale comparisons are the usual
source of the problem. The full sequence (own site, Knowledge Panel, entity profiles, Wikipedia
talk page, directories, cited pages, engine feedback, support tagging) is the correction playbook in
`diagnosis.md`, "Accuracy".

## Lines not to cross

- No fake reviews, sock puppets, seeded threads, undisclosed paid mentions or mention farms. No
  awards the brand or its agency invented, and no syndicated releases whose point is to repeat a
  "#1" claim across hundreds of sites.
- Employees, agencies and paid partners who recommend the product have to disclose the connection.
  The FTC's Endorsement Guides require disclosure of material connections. Reddit's rules forbid
  content and vote manipulation, and many communities ban undisclosed self-promotion.
- Paid list placements have to be labeled sponsored on the page, with their links marked
  `rel="sponsored"`. Google's guide "Optimizing your website for generative AI features on Google
  Search" says 'seeking inauthentic "mentions" across the web isn't as helpful as it might seem',
  and its spam policies define spam to include "attempting to manipulate generative AI responses in
  Google Search".
- No "parasite" content on high-authority domains the brand doesn't control. Google's site
  reputation policy (renamed from "site reputation abuse" on 28 Aug 2026) is aimed at exactly that.
- No mass pitching of every author on a list. Prioritize by how often a page is cited and pitch with
  substance.
- No wiki edits by paid editors who don't disclose it.
- No networks of sites, blogs, "independent" review or comparison sites or accounts that the brand
  controls or pays for while presenting them as unaffiliated. Don't spread the same claims across
  them so that one source looks like several that agree, and don't build or operate tools that do
  this. Anthropic's Usage Policy (anthropic.com/legal/aup, version effective 8 Dec 2026), under "Do
  Not Engage in Deceptive Campaigns or Artificial Activity", bars using Claude to "Manipulate the
  sources from which search engines or AI systems draw answers by seeding them with content that
  misrepresents its origin, authorship, or independence", and bars building tools for it. The FTC's
  16 CFR 465.6 covers company-controlled sites presented as independent reviewers. Google's spam
  policies cover the same ground.

When a user asks for any of these, decline that part and explain why in plain terms. Then offer the
approach that works: disclosed participation, earned coverage and pages the brand openly owns.

Besides the policy risk, these tactics tend to stop working as engines and platforms adapt. What
lasts is a brand that deserves to be mentioned, and making sure the people who write about the
category know it exists.
