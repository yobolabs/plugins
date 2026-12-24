# Audit and asset notes

Read in step 3 when a panel, the ads row or the phone cards look wrong, and in step 6 when a pack comes out with the wrong label.

- **"Ads open where you sell"**: fill `sell_dest` in `brands.csv` with `website` for a brand that sells through its own app or order page. Empty means no such row. Before you use the number, count `link_url` and `cta_text` in `ads_raw.json`; drop or replace the row when the two disagree.
- **A brand with several stores**: compare the street address too, not only name and city: Maps and Yelp must be the same store. Read `operationHours` in `yelp_raw.json`; a listing shown closed on most days is dropped from every panel. Name the store in the Maps panel's meta line.
- **Job mode, Chrome cannot start**: `run_audit.py` prints FAILED CalledProcessError after `facts.json` is saved. The audit is usable; do not retry Chrome. Draw the three `shots/phone_<key>.png` cards (594x1248, transparent corners) with PIL from the saved photos and the `facts.json` numbers, only with fields the audit read. The visual check of step 7 cannot run: say so in the verdict, so the reviewer opens the deck at laptop and phone width before Approve.
- **The pack is small in the brand's photo**: crop it out, enlarge it about 4x and send the crop as the first reference. Describe the logo layout in words (one line or stacked) and list the label text. A wide shelf photo as the only reference gives a wrong label.
