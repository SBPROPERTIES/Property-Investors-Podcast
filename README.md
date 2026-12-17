# Property Investors Podcast

This release targets https://propertyinvestorspodcast.com/ on GitHub Pages. The repository is https://github.com/foxyayt/Property-Podcast-Website. Publishing requires a GitHub account with write and workflow permissions and an administrator for the Pages source setting.

## Launch with automatic updates

1. In [Settings → Pages](https://github.com/foxyayt/Property-Podcast-Website/settings/pages), use **GitHub Actions** as the build and deployment source. Preserve the existing custom domain and HTTPS. Keep a copy of the previous branch and its Pages settings for rollback.
2. Clone the existing repository with GitHub Desktop and copy the contents of this release into the repository root. Include the hidden `.github/workflows/pages.yml` file. Leave the existing root CNAME and original files in place. Only the `dist` directory is published. Review the commit and push it to `main`. GitHub Desktop avoids the browser's file-count limit.
3. Open [Actions](https://github.com/foxyayt/Property-Podcast-Website/actions) and confirm the Pages job succeeds. The push uses the checked-in snapshot. Manual and scheduled runs request fresh videos. Check the first successful refresh and monitor the schedule. If all feeds fail, the current deployment stays up.
4. Test the homepage, a watch page, /directory/, /blog/ and /calculators/house-sale-proceeds/, then check the existing domain and analytics settings. The project does not change DNS. To roll back, switch the Pages source back to the original branch and folder, or redeploy a known-good build.

## Static-only option

Use the contents **inside** `dist` as your Pages publishing root. This copy is prebuilt and has no server dependencies. It keeps the included data until rebuilt. Never serve the source folder or the audit as the public site. For a different domain, adjust the production URL in build.py, the host assertion in check.py, the analytics hostname in dist/app.js and the CNAME setting.

## Maintain

Run `python3 build.py` then `python3 check.py` from the project root with Python 3.11+ and Node 20+ installed. No npm packages are required. Run `python3 feeds.py` before a build to refresh the checked-in snapshot. Test via HTTP so YouTube receives a valid referrer. Opening files directly from disk can cause embed errors.

- `content/channels.json` maps stable numeric channel positions to YouTube IDs. Append new entries, supply the matching numbered WebP avatar and refresh the feed. Preserve the order for existing followers.
- `content/featured.json` holds five editorial selections. Use unique IDs, correct channel indexes and existing cover basenames. Update this separately from the automatic feed.
- `content/companies.json` holds display name, unique HTTPS link, service, area and note. Keep SB first because its link uses campaign attribution. Verify scope and identity before editing.
- `guides.py` contains the guide copy and sources. `build.py` generates the pages, metadata and catalogue. The watch folder is generated and replaced on build.
- `dist/app.js`, `dist/style.css` and `dist/assets` are maintained directly. Other HTML and data files are generated. Cached snapshots are best effort and keyed by revision. A source push starts a fresh cache from the included snapshot. Review feed age after deployments. The workflow retains up to 60 entries per creator.
- Check the consent settings and GA4 property before launch. Events are disabled in preview. Visits and enquiries on SB Properties need measurement on the destination.
- The London illustration is newly generated. DM Sans is bundled with its OFL licence. Supporting images are from Unsplash. Video metadata and preview images are associated with the respective creators on YouTube. Recheck the continued availability and permitted use of third-party assets before publication.


## Search and video release

The first build of this release has 44 canonical URLs in the main sitemap. The video sitemap repeats the 20 reviewed watch pages in that set with player and thumbnail details. The other 24 include the home page, resource collections, guides and calculators. This replaces the earlier 748-URL release. All 735 videos remain available to visitors. Standard watch pages, per-creator archives and the saved library carry noindex. New arrivals work immediately on the dashboard after the next successful feed build. They do not automatically enter search. This editorial choice is reversible and does not guarantee rankings.

The job reads the 49 public feeds at scheduled runs every six hours. Actual execution and feed availability vary. When entries age out of the rolling archive, selected episodes and carousel choices are preserved separately. The feed does not reliably include durations. Unmeasured uploads stay out of duration filters. Check for removed videos, blocked embedding and outdated claims regularly. For unavailable videos, remove outdated selections and editorial entries, update any related featured choices, then rebuild.

### Growing the reviewed collection

1. Read the candidate list in each Actions job summary or run `python3 review.py` after building. It selects up to three suggestions per tool across distinct creators. Topic matches use titles and can be wrong. Prioritise search queries with impressions, relevant questions from sellers and real investor case studies.
2. Confirm the original publication date, working embed, public thumbnail and description, then review the episode and linked claims. The initial 20 sets of notes use published creator descriptions and chapter information where available. They are not transcripts. Clearly qualify claims and double-check examples.
3. Keep a copy of the video record with chapters in `content/selected.json`. Add a corresponding key in `editorial.py` with the calculator type, summary, two checks, question and worked answer. Do not paste promotional descriptions into the notes. Check sources and local jurisdiction. Update any manually reviewed dates only when the content changes.
4. Rebuild and run checks. The notes filter, watch page, topic collections, internal navigation, metadata and both sitemaps are generated together. A page can enter the main sitemap only once. Timestamp links use the episode URL with a t parameter and share one canonical page.

### After the public launch

1. Confirm the production domain, HTTPS and legacy links. Check [robots.txt](https://propertyinvestorspodcast.com/robots.txt) and submit [sitemap.xml](https://propertyinvestorspodcast.com/sitemap.xml) and [video-sitemap.xml](https://propertyinvestorspodcast.com/video-sitemap.xml) in the verified [Google Search Console](https://search.google.com/search-console/) property. Never submit the private preview.
2. Inspect the home page, [Scottish selling directory](https://propertyinvestorspodcast.com/directory/scotland/), [sale proceeds calculator](https://propertyinvestorspodcast.com/calculators/house-sale-proceeds/) and [a chaptered episode](https://propertyinvestorspodcast.com/watch/T0aYRggLPV4/) in URL Inspection. Compare the rendered page, declared canonical and Google-selected canonical. Check video discovery, captions and playback on mobile. Run the [Rich Results Test](https://search.google.com/test/rich-results) and [PageSpeed Insights](https://pagespeed.web.dev/) against production.
3. Record a 28-day baseline. Review impressions, clicks, click-through rate, indexed videos and top queries by landing page. Compare with the next 28 days and check for indexing errors after deployments. Use search terms to improve specific answers, headlines and related links. Expand the strongest topics first.
4. With analytics permission on production, check GA4 events `video_selected`, `chapter_selected`, `episode_to_calculator` and `sb_referral`. The last event measures outbound clicks with a placement label. On SB Properties compare campaign `scotland_property` with completed forms and qualified enquiries. Outbound clicks alone cannot confirm a sale. No calculator inputs are sent with the links.
5. Share useful tools and relevant episode pages with the featured creators and Scottish property organisations where there is a genuine editorial connection. Keep promotional relationships visible. Avoid paid ranking links and mass-produced location pages.

[Google video guidance](https://developers.google.com/search/docs/appearance/video) · [Video sitemaps](https://developers.google.com/search/docs/crawling-indexing/sitemaps/video-sitemaps) · [Structured video data](https://developers.google.com/search/docs/appearance/structured-data/video)

## Compact GitHub upload and text formats

For the compact folder, keep `assets.zip` intact in the repository root. The build extracts those fonts, images and icons into `dist/assets`. The full backup already contains the expanded assets and all generated HTML. The compact folder needs the included GitHub Actions workflow. A branch that only serves the compact source files will not build the site.

Each build runs `discovery.py` from the site generator. It creates a plain-text index at `/llms.txt` and an extended reading copy at `/llms-full.txt` using the same records as the HTML pages. The two files are supplementary formats. Search visibility also relies on the HTML, structured data, internal links and crawler access. Article sections have addressable headings, public sources and publisher details. Checks compare the index against the XML sitemap and validate section references. Use the canonical HTML URLs when linking to the site.
