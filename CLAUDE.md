# naomischaefer.com: working notes for Claude

Read this whole file before making any change to the site. Naomi is the owner and a graphic designer, not a developer. Explain changes in plain language, without code jargon.

## How we work

- The repo is schaefernaomi/Naomi-Schaefer-Portfolio, and it is **public**. The site is static HTML on GitHub Pages, and branch `main` is the live site.
- Put every change on a test branch first (use `revision-1`, or a new branch). Merge to `main` only when Naomi says **"go live"**. "Go live after" means go live as soon as the change is done and tested.
- Small housekeeping changes (robots.txt, short links, this file) can go straight to `main`.
- Test before saying something works:
  - Local test scripts live only in the session scratchpad; recreate small Playwright checks as needed (regression: no sideways overflow, vault tabs, posters, modal, section jump, no console errors).
  - Use headless Chromium (Playwright) at 1920, 1440, 820 and 390 px.
  - Check for console errors, missing files and sideways overflow.
  - Check the card vault glide, turning a card by touch on a phone, the poster carousel, koi taps, project modals and section jumps.
  - Block `cloud.umami.is` in tests. Fonts are self-hosted, so screenshots show the real fonts.
- **Real Safari and iPhones can't be tested from the sandbox,** but Safari's engine can: install `gir1.2-webkit2-4.1` and `xvfb` with apt and open the page in a small WebKitGTK window (`/usr/bin/python3.12`). Always do this for foil, masks, 3D and canvas work (it showed the missing foilboard on 2026-12-29 that Chromium hid). It keeps old copies of pages, so use a new port each run. Still say it isn't a real iPhone, and ask Naomi to check on her phone. Most past bugs were Safari-only.
- Never claim a test passed if it wasn't run. Flag anything that is a guess.
- Show screenshots of visual changes before going live when the look is a judgment call.
- Push with `git -c push.negotiate=true push`.
- End every commit message with:
  ```
  Co-Authored-By: Claude <noreply@anthropic.com>
  ```

## Working in Claude Code on Naomi's Mac (from 2026-12-21)

- Work moved here from a long claude.ai chat. Everything that chat did is in this file, the git history and the branches below.
- **Branches:** `main` = live site. `revision-1` = test branch (keep it level with `main` after each go-live). `black-diamond` = where the Black Diamond set was built; it is now live on `main`, so the branch is only history. Other branches on GitHub (back-2-back, brush-test, koi-calm, vault-* and so on) are old experiments from earlier rounds; ignore them.
- **Preview locally:** run `python3 -m http.server 8777` in the repo, then open http://localhost:8777/?notrack in **Safari**. Ask Naomi to look in Safari (and on her iPhone via the live site after go-live); most past bugs were Safari-only.
- Tests from the old chat (Playwright scripts) weren't saved in the repo. Recreate small checks as needed, and keep them out of the published site (`tools/` is excluded in `_config.yml`).
- Images she sends: copy them into the right `assets/` folder; keep the right-click/drag protection.
- Keep images light: display posters at most 1600 px on the long side, JPG quality about 80. Card images used as CSS masks need `crossorigin="anonymous"` on their `<img>`/preload, or the browser downloads them twice.
- At the end of each session, add a line to the Log below and update "Current state".

## Hard rules

- **Ampersands must be the plain "&", never a fancy or decorative one.** Naomi dislikes the curly serif ampersand. The `AmpFix` font in the CSS swaps in a plain one wherever a serif font is used. Keep `AmpFix` first in any new serif font stack.
- **The letter "f" must be the plain one**, not Fraunces' curly one (her request, 2026-12-24). Two tiny Source Serif 4 files in `assets/fonts/` replace only the f (they and the "&" sit under the family 'Source Serif 4'). Keep 'Source Serif 4' before 'Fraunces' in every font stack.
- **Never show her email address** on the site or in any public file. The contact form (Formspree) is the only way to reach her. No copy-email button.
- **Trading cards:**
  - Never name confidential card production technology or processes; keep process talk generic. Naomi cleared these chip terms as industry terms that Upper Deck uses publicly (2026-12-21): PETG, Pantone, Silver Spectrum Light FX, (etched) deco foil, laser die-cut.
  - Never invent card info: no made-up chips, specs, stock or numbers.
  - Brand and legal limits apply to what she can show or say.
- **Chinese name 薛雯** (U+859B U+96EF): keep it **white with the holo effect**, never red. Double-check the characters; 薄 is a common wrong match for 薛.
- **Designs must not be easy to download.** Visitors can pinch-zoom images but can't right-click save or drag them. Keep that protection on any new image.
- **Light only:** the site declares `color-scheme: light only` (meta tag and `:root`) so Safari's Adaptive Dark Mode and similar features don't recolour it. Keep it on every page.
- Posters are called **displays / showpieces / commemorative pieces** in visible text. The section is **Brand Displays & Campaigns** (its id stays `campaigns`; analytics names unchanged).
- Don't redesign from scratch. Keep the current look: ink and paper colours, red dot accent (`--red` #d8463a), holo titles, brush strokes, koi.
- No new paid services or dependencies. No extra tracking beyond Umami.
- Don't invent project details or present personal or concept work as client work. Personal and concept pieces stay labelled as such.
- Keep content in `data/portfolio.json`. Don't hard-code projects in index.html.
- Her editable numbers and lines live in `data/site.json`: the stats strip, the Highlights picks and the card sets (tab order, label, released). Keep all such numbers and lines there.
- **Never use "released" or "published"** in the stats strip.
- The Collectibles and Brand Displays intro lines are back to her originals (2026-12-21); the 30+ / 160+ numbers appear only in the stats strip under Specialties.
- **Only released sets** get a collection tab (`released: true` in `data/site.json`). She decided against a sports-and-leagues stat and a Set · Role · Designs line (2026-12-21); don't add them back.

## Adding a new card set

- Slabs are built with `tools/make_slabs.py` (see `tools/black-diamond-cards.example.json`): it places each card into an existing slab template (MVP for landscape, PWHL for portrait), matching tone and glare, and writes the set name and card number on the label. Makes front, back and `-3d` turn images; front-only cards get no turn.
- Add the cards to `data/portfolio.json` with `collection` set to a key, then add that key under `sets` in `data/site.json` (its place there is its tab order). A background goes in `ARENA_BACKGROUNDS` in index.html.
- Then run `python3 tools/make_card_thumbs.py`: it makes the small picture for the "View all cards" grid (`assets/collectibles/thumbs/`) and the `thumb` size that sorts the card as vertical or horizontal.
- Chips (`specs`) only from what is printed on the card or what Naomi says. No guessed production details.

## Text rule: no orphans

- Naomi doesn't want one word alone on the last line of a sentence, anywhere on the site (2026-12-25). Short headlines are fine. `noOrphans` in index.html ties the last two words of every paragraph, list item and caption, also in text added later; the 404 and privacy pages use a non-breaking space before the last word.

## Site structure

- `index.html`: one large file (~4,800 lines) with all CSS and JS inline. The sections, in order, are `hero`, `specialties`, `work` (card vault), the logo strip, `campaigns` (posters), `branding`, `motion`, `about` and `contact`.
- `data/portfolio.json`: holds every project. Categories are `card`, `poster`, `archive` and `showcase`. Poster order comes from the `order` field.
- **Card vault:** a glide track (`.vt-track`) hands over to the turnable 3D slab. Hide 3D elements with `visibility`, never `opacity`, because Safari flattens 3D under opacity. The vault waits to load until a visitor scrolls near it (`whenNear`, `nsAfterVault`).
- **Live foil:** cards with a `foil` block in `data/portfolio.json` get moving foil in the vault (`mountFoil` in index.html, one shared WebGL canvas; without WebGL the plain card shows).
  - **The foil only adds light on top of the card** (white glint on deco foil, soft rainbow glow on foilboard). Never draw a copy of the card photo in it: Apple's Safari put that copy in the wrong place, so designs looked broken or see-through (2026-12-25). Naomi: a glow that feels metallic, without changing her designs.
  - It is for foilboard cards. On 2026-12-23 Naomi took it off 12 cards that aren't foilboard (Spotlight, NHL Firsts, Capturing a Champion, UD Portraits, Rookie Diamond Cutters, Breaking the Ice, Gemography, Signature Swatches, Diamond Might, Diamond Facet, Tickle the Twine); don't add rainbow foil back there. Sizzle Reel (deco foil only) keeps it.
  - Deco foil only (metal shine, no rainbow), at her request 2026-12-25: both Spotlights (gold title and Upper Deck logo), Diamond Facet (Black Diamond bar, outer PETG border, team logo, name; not the 'Diamond Facet' title), Breaking the Ice (silver ice cracks and Ice logo). Dazzlers: title is deco foil, not foilboard; player and team name plain, no foil.
  - `map` is a black-and-white picture in `assets/collectibles/foil/`, two halves stacked: top = foilboard (rainbow), bottom = deco foil (stamped metal). White = foil, black = plain print. Players and printed logos stay matte.
  - `x y w h` = where the printed card sits in the `-3d` slab picture. `look` = rainbow, speckle or pattern. `strength` (1 = normal) is lower on gold and red versions so they keep their colour.
  - Dialled back 2026-12-23 at her request (keep it subtle): The Slot, Fan Faves, Boomtown, Glow-Ups, Slaps, Vibing, Rookie Reflections, Trilogy. No foil on: The Slot's callout, player name and MVP logo; Paired Up's white design areas; the Trilogy logo panel at the top. Trilogy foil is fainter outside the circle; Boomtown fades out towards the player's legs.
  - The maps were traced from the card photos, so foil placement is a best reading. Naomi's own foil layers, if she sends them, replace them.
- **Foil on her name:** `NF` in "Card foil on the name" (index.html), one WebGL canvas over the header name. The letters are traced from the real text. Mostly white at rest with a quiet sweep every 9 s; a round, soft glow follows the cursor (her request 2026-12-25, it was a slanted band); letters light up where the koi pass (`nsHeroKoi`); a tap sends a ring. Six foil textures take turns (`surf` in the same script: fine grain, cracked ice, etched lines, halftone, prism, pixels): each sweep leaves the next one behind it, a tap spreads the next one out. Colours are her holo set, no hard green. 薛雯 stays close to white. The older soft holo layers are the backup when WebGL is missing.
- **Posters:** the `.gc-card` carousel with a sheen effect (no blend modes). On phones it uses the glide sweep.
- **Koi:** canvas ponds. A tap calls the fish (touch-friendly). Her own drawing (Procreate, Dec 2026): a white koi with red markings, and a dark one with two looks: on black sections white-to-grey with black patches and white lines (`koi-ink.webp`), on the light About section black with white spots and red lines (`koi-black.webp`). The dark koi's fins and tail fade out towards the tips (`melt` in `tools/make_koi.py`), at her request.
  - `tools/make_koi.py` cuts her .procreate file into moving parts and makes `assets/koi-white.webp`, `koi-black.webp` and `koi-ink.webp`; its printout is `KOI_PARTS` in index.html. Keep her source file out of this public repo.
  - `poseKoi` moves the parts (fins row, back fin and tail trail, whiskers sway), drawn with WebGL (triangles as a fallback). Size, strength and movement are set in `LOOK`. `LOOK.bend` caps how far the body may curve in a turn (she doesn't want them bending round in a full circle); called fish glide past the spot and sweep back (`passBy`), and `roam` picks spots ahead of them.
- **Analytics:**
  - Umami, through `nsTrack`/`nsOnce`/`nsView`.
  - Visiting `/?notrack` stops Naomi's own visits from being counted.
  - Short links `/li` (LinkedIn) and `/be` (Behance) add UTM tags.
- **Card case study:** its own page, `inside-the-card/index.html` (all CSS and JS inline, relative links), opened from the white panel under the vault (`.case-door` in index.html). Dark studio look, text from the concept she picked.
  - **Card design: her redesign of 2026-12-30** (notched die-cut that echoes the frame, PMS across the background with the dots knocked out, new window shape). Older notes about dots in PMS, rounded corners and light gray texture no longer apply.
  - The card is built live from her layers in `assets/case-study/`: `print-*` (the flat print per version: gray art times the PMS color, plus the photo; `print-base` = CMYK only), the foilboard (`board-*` cut by `board-mask`, multiplied with the same print), `player` / `player-auto`, `rookie`, `number-*`, `frame`, `foil`, `team`, `foil-window` and `window`. Also `opw` / `opw-auto` (white ink plan), `pms` and `middle` (color plate) and `window-die`. `tools/make_case_card.py card.ai card.psd [folder] [number font]` makes them from her files by layer name; the folder gets vector PDFs of the window die line and gold foil. Keep the source files out of this public repo.
  - The card's outline is written in the page itself: `--cut` in `.trim` and `CUT` / `SAFE` in the script, from her 'die cut' layer.
  - **White ink (OPW) is hers (2026-12-30, her picture):** solid under the dots and the player, 50% under the photo, none on the rest of the background. Everything left open is foilboard. Auto cards add a soft white area under the signature. This replaces the earlier plan with bare foil in the dots.
  - **Five versions, in this order (her request):** Gray (base), Blue (only one with the rookie callout), Red (signature, no window, 01/20), Gold (window, signature, 1/5), Black (window, signature, 1 of 1). No gold or black without auto. Gold uses gold deco foil (the silver shape in gold). `ON` sets the board per version (Claude's picks, she can change them). The numbers follow her '#ing' layer (2026-12-30): vertical on the photo under the logo, light gray Helvetica Neue Condensed Bold with a soft shadow; only the 1-of-1 is gold (Cochin italic). Her file carries only the characters 0 1 9 /, so the 2 and 5 are Nimbus Sans Narrow Bold, a near match.
  - **Page order (her refinement brief, 2026-12-30):** intro and disclaimer, project facts, composition and visual identity (lettered markers on the card), five-version comparison, Built for print (exploded view, then the layers), white ink and window diagrams, what a printer would confirm, closing.
  - **Finished card map (her brief, 2026-12-31):** at the top of Built for print, numbered pins on the finished Gold card match the exploded sheets and the layer steps. Choosing a number lights only that layer on the card (`lit-1..9.webp`, made by `tools/make_card_highlights.py` from the layers; rerun it if the card art changes). On a computer or tablet a small finished card sits beside each step with the same layer lit.
  - The five-version table is plain HTML (not filled by script), so every reader sees all rows. **No card back**: she decided it isn't needed; don't suggest it again.
  - **Layers are numbered 1 to 9 in three groups:** Printing (CMYK artwork, foilboard, white ink, spot color), Specialty finishing (decorative foil, outer die-cut, window cut), Personalization (signature, numbering), then the finished card. One layer at a time; decorative foil shows only the foil shapes, because the black is CMYK print. Layer names must be the same on the numbered card, in the steps and in the printer list. Each production view has a color legend (`key` in `STEPS`).
  - **Never present concept specs as confirmed:** 50% is a design target that needs proofing, no Pantone numbers exist in her files (the photo area on the spot plate is white, no ink: her decision 2026-12-30), foil method and window construction are not specified, and the window section is labelled illustrative. No invented process, no card back.
  - On screen only: TEAM NAME is shaded because silver foil on white disappears, the board is a little brighter than the flat print, the number shadows are stronger, and the bare board in the Foilboard step is deeper so the 50% behind the photo reads as half strength (the mask itself is exactly 50%).
  - **Window die line** as she sets it up: green on the opening, red 4.5 pt outside it for the insert. Position follows the Photoshop file.
  - **Foilboard:** pictures and masks only, no WebGL copies (they came out blank in Safari). `tools/make_foilboards.js` draws the boards. Depth, not foil flooding the card (her note).
  - The layer steps before the die-cut show the card uncut. The signature step hides the window. The White ink step shows only the bare board and the white.
  - **Phone and tablet (up to 1000 px):** the layers sit side by side; swipe the card or the text, or tap the arrows. On a computer the page scroll picks the layer.
  - Only show steps for layers that are really in her file. Player, team and logo stay neutral placeholders; the athlete is not named. The signature is a facsimile for the mockup, labelled that way, and only saved as part of the card picture.
  - Naomi decided (2026-12-29): no photo credit, just the note that it is a concept card. Don't ask her about permission or licensing for this card again.
- **Other files:**
  - `privacy-policy.html` describes analytics in general terms only; keep it short.
  - `robots.txt` blocks AI crawlers.
  - Icons: favicon, Apple touch icon, and `assets/share-card.jpg` for link previews.
  - The `/admin` editor was removed on purpose; don't add it back.

## Current state (December 2026)

**Done and live:**
- Phone fixes.
- Accessibility: real h1, keyboard nav, focus rings, contrast.
- Faster first load: about 1.1 MB on phone and laptop.
- Icons and share image.
- New About text: 7+ years, Upper Deck now, KnowledgeCity designer to creative team lead, Taiwan and Southern California. No résumé button or timeline yet.
- Scooby-Doo fan art and unused or duplicate files removed.
- The two notes around the logo strip removed.
- Brand Displays & Campaigns rename, specs strip, new hero line and tab title, Safari dark-mode opt-out (live 2026-12-19).
- Black Diamond set in the card vault: 8 cards in slabs, all turnable, first tab before Parkhurst, its own cave background (live 2026-12-21).
- Highlights tab first in the card vault (her 10 picks, plays on its own), stats strip under Specialties (editable in `data/site.json`); Black Diamond card info from her (live 2026-12-21). Collectibles and Brand Displays intros back to her original lines; Mascot Lenticular rebuilt as three moving layers (live 2026-12-23).
- Vault bar thinner, card count above the middle card with a red Highlights timer line, Highlights on its own background (now the red tunnel, 2026-12-22), Pictured in Time added (11 highlights) (live 2026-12-21, evening).
- Audit fixes, self-hosted fonts, accessibility 100, 404 page, first-person intros, magnetic buttons, glow dimming, framed displays without mat (live 2026-12-22/23).
- Live holographic foil on 19 vault cards (live 2026-12-23).
- Plain "f" in all serif text (live 2026-12-24).
- Design audit quick wins (live 2026-12-24); see the Log for what is still open from the audit.
- Design audit medium round and the "View all cards" grid (live 2026-12-24).
- Separate floating for cards and displays, athlete filter, new Displays intro line (live 2026-12-24).
- The Show and other very wide displays larger on every screen (live 2026-12-24).
- KnowledgeCity case study (live 2026-12-15). Videos don't play on the raw.githack preview in Safari; check videos on the live site instead.
- New koi from her own drawing, with her edits: white spots and red lines on the light section, fins fading to the tips, gentler turns (live 2026-12-25).
- CSUSM — Animated GIFs in Motion & 3D: her university GIFs (first live 2026-12-25). Made while she was design and media assistant at the Office of Communications, Cal State San Marcos; on Instagram they come up in the GIF section under "csusm" (her info). Only one Swipe Up (the paw ending): the version ending on the CSUSM logo looked like a duplicate to her.
- Koi taps work on the brush strips too: black side = header or contact fish, white side under the bio = bio fish. Called fish swim faster from far away and keep coming for 7 s (live 2026-12-25).
- CSUSM GIFs: 16 in all, with two process pieces below them, outfit tests and numbered poses (live 2026-12-25). She took out the five process steps and the Cougar Family lettering breakdown; don't add them back.

- Dancing 8-bit cougar as the moving CSUSM cover, larger red labels on project pages, no orphan words (live 2026-12-25).
- U.S. Soccer crest in the logo strip and a moving KnowledgeCity cover (live 2026-12-25).
- Card foil on her name with a round cursor glow and six textures; inventory scene as the KnowledgeCity cover; moving vending machine as the Personal Illustration cover (live 2026-12-25).
- Deco foil on Spotlight, Diamond Facet, Breaking the Ice and the Dazzlers title, new card tags, wider contact buttons gap, © 2027 (live 2026-12-25).
- Foil as light only on all 23 foil cards (Safari fix) and the Magnifique tag (live 2026-12-25).

**On a test branch, not live yet:** trading card case study, "Inside the card" (branch `claude/festive-goodall-sdretf`).

**Waiting on Naomi:**
- **Card case study, before go-live:** an iPhone/Safari check, then her "go live".
- **Safari/iPhone check of the light-only foil** (live 2026-12-25): designs intact on Diamond Facet, Breaking the Ice, Fan Faves, Dazzlers, Spotlight.
- **Safari/iPhone check of the header foil** (live 2026-12-25): does it show, does the round glow follow a finger, does it run smoothly.
- **Safari/iPhone check of the new koi** (live 2026-12-25): do they show, and do they swim smoothly.
- **iPhone/iPad/Safari check** of the 2026-12-24 changes: athlete filter list, separate floating, larger Show displays.
- **iPhone/Safari check of the live foil** (live 2026-12-23): does it show, and does it run smoothly.
- **iPhone/Safari check** of the 2026-12-22/23 changes: self-hosted fonts, quicker loading screen, Mascot Lenticular (three layers, slab tilt; the orange layer uses the 'lighten' blend), glow-in-the-dark dimming, frames without the pale mat.
- **New portrait photo** (optional) if she wants a more styled About portrait.
- **Updated résumé PDF.** Then add a résumé link in the nav and About, and possibly the timeline (About layout "A").

**Still to do:**
- New page pieces available for any project: text, cols, steps, legend, beats, scenes.
- Review category naming (Collectibles / Campaigns / Specialties) and make sure signed posters sit in the right place.
- Card case study: coating, embossing, spot gloss and card stock steps, only if she adds those layers to the card file.

## Log

Add one line per session: the date and what changed.

- 2026-12-29 (test branch): Trading card case study page "Inside the card" built from her concept card files: five versions, nine layer steps with a printed / production file switch, and a panel under the card vault that opens it. Later the same day: her updated black card (die-cut to the trim, window, white fade, facsimile signature) leads the line-up; credit line removed. Then: foilboard behind every version with her white ink plan, a new Foilboard step, and the White ink step showing the full 100% / 50% map. Then her notes: back texture light gray, stronger foilboard, visible white ink, no window in the signature step, every version die-cut. Foilboard rebuilt so Safari shows it, swipe layers on phones. Then: foil multiplied over the back texture, half strength behind the player, PMS dots knocked out and clearer. 2026-12-30: white corners under the foil frame trimmed, photo background black and white. Later that day: her redesigned card (new die-cut, PMS background, new window) with seven versions replaces the old one. Links to a home page section (such as /#work) now land there. Evening: five versions with numbering, foilboard and white ink redone from her pictures, new Base print step. Night: her own numbering, deeper board in the Foilboard step. Later: her refinement brief carried out (new page order, version comparison, exploded view, layers in three groups with legends, white ink and window diagrams, printer questions); the made-up Concept / Revised / Approved picture and generic text removed. Next brief: finished card map with numbered layers, simpler five-version table, new parallels text, window section with front and side view, stronger closing. Final polish (2026-12-31): one name per layer everywhere, the last step returns to the Gold card, printer list with numbers; she considers the case study finished after this.
- 2026-12-25 (live): Foil rebuilt as light only on all 23 foil cards. The earlier version repainted the card photo in the foil areas, and on her Safari that copy was shifted (Diamond Facet silver looked see-through, Ice logo moved, Fan Faves, Dazzlers and Spotlight broken). Magnifique tag from her: Ultra-rare case hit.
- 2026-12-25 (live): Deco foil shine on both Spotlights, Diamond Facet and Breaking the Ice, and on the Dazzlers title (names left plain). Tags from her: Etched deco foil (UD Portraits), Clay-coated cardstock (all Parkhurst, was Uncoated, and Nuclear Fusion), Numbered (Paired Up). Contact and LinkedIn buttons further apart on computers (32 px) so the magnetic pull can't make them touch. Legal line © 2027.
- 2026-12-25 (live): KnowledgeCity cover is now the inventory tablet scene from BUS1712 (`cover-inventory.webp`, pauses shortened for the preview); she didn't like how the delivery person was animated to walk, so don't use that scene as a preview. Personal Illustration cover is her moving vending machine (`vending-machine-cover.webp`).
- 2026-12-25 (not used): 12 header materials tried on branch `foil-lab`. She found them not visible enough and prefers the earlier header foil (six textures, on `revision-1`). Don't build the lab materials into the header.
- 2026-12-25 (live): U.S. Soccer crest added to the logo strip (her file, 108 px square like the others). KnowledgeCity cover is the delivery scene from her BUS1712 clip (`cover-delivery.webp`), with the orange caption left out of the preview only.
- 2026-12-25 (live): Header name in card foil that reacts to the cursor (round glow, was a slanted band), koi and taps, with six changing textures (her request).
- 2026-12-25 (live): CSUSM GIF cover is now the dancing 8-bit cougar (`cover.webp`; `still` = the picture for visitors with motion turned off). Red labels on project pages 11 to 13 px. No orphan words site-wide.
- 2026-12-25 (late night, live): Koi tap fix: the brush strips between sections ignored taps (`strip`, `inkAt` in index.html); fish now also reach spots near an edge. 4 more CSUSM GIFs and two process pieces (outfit tests, numbered poses). Bleed Blue came in two versions; only the one with the larger ending is used.
- 2026-12-25 (night, live): CSUSM GIF project went live. One 'Swipe up!' GIF added (paw ending, from her .mov, wide sky-blue tile) and the CSUSM text rewritten with her role and the Instagram search tip.
- 2026-12-25 (night): New koi went live on her OK (the GIF project followed later that night).
- 2026-12-25 (evening, live): Black koi on the light section has white spots; the dark koi's fins and tail fade out towards the tips on both backgrounds. Four more CSUSM GIFs: 8-bit cougar and 8-bit graduate (rebuilt from her Photoshop files, her 0.2 s a pose), This Week at CSUSM, Staying Paw-sitive.
- 2026-12-25 (later, test branch): Her koi edits: the black koi is now white-to-grey with black patches and white lines on black, and black with red lines on the light section (from her reference picture); turns are wider, with the body bend capped at about 60° (it reached 117 to 147° on desktop); no more laps around her name. New Motion project 'CSUSM — Animated GIFs' (7 GIFs on paper or navy tiles, animated WebP in `assets/showcase/csusm-gifs/`); Motion intro now mentions animated GIFs.
- 2026-12-25 (test branch): New koi from her own Procreate drawing, white and black, with separately moving fins, tail, back fin and whiskers; a bit larger and stronger than before. Contact shows the white one (stands out best on black). Old koi pictures removed.
- 2026-12-24 (latest, live): Very wide displays (twice as wide as tall or more: The Show, Balance Beam) are shown larger (`boxW` in index.html): almost edge to edge on phones, 80% of the row on tablets, 66% on laptop and up, so they don't look smaller than the verticals. Slideshow timer hidden when an athlete has one piece. Naomi plans a true-to-size mockup for the case study section, so people can see how big The Show really is.
- 2026-12-24 (late, live): Cards and displays float one by one, each with its own rhythm (`makeFloat` in index.html; the turnable slab copies its card's rhythm); displays still don't float on phones. Athlete filter under the league tabs (kept small and quiet, no red, extra small on phones, at her request): lists the athletes of the chosen league, names read from the titles (an `athletes` list in `data/portfolio.json` overrides, used so Taylor Fox (Heise) sits under Taylor Heise). Displays intro now 'Limited-edition, framed and athlete-autographed pieces for leagues and licensors, ...' because the first piece (Jordan, Chaos Court) isn't signed.
- 2026-12-24 (night, live): Medium round from the design audit. Gap between the card vault and the logo strip closed (about 120 px to 44, her request); gap between the stats and Collectibles kept as it was (about 104 px). Stats strip: big serif numbers with a red plus, label under each. Project covers 1180 px wide like Specialties; sections 96 px above and below (68 on phone). Small text in four sizes (11, 12, 13, 15) and simpler letter spacing. Buttons: 44 px main, 36 px small, outlined on project pages. Small controls answer to a 44 px touch. Slab and display float made slower and smaller (6 px over 8 s; she wants the float kept), resting under the cursor and off screen; red dot pulses three times then rests, quicker entrances and hovers. Headings on paper are solid ink with one holo sweep as they arrive (black sections unchanged). "View all cards": every card at once under the vault, on the page background (she disliked the photo background), no set headings, All / Vertical / Horizontal filter; a card opens in the vault above. Corners and flat shadows tidied (`--sh-rest`, `--sh-raised`, `--sh-float`). Still open: contact panel with the case study, hero role line, shorter cover titles, new covers.
- 2026-12-24 (later, live): Quick wins from the design audit: menu bar goes dark over every black section and is more solid over the paper ones; cursor dot opens into a ring over clickable things; buttons dip when pressed; league tabs scroll away with the carousel (they stick only while the View all grid is open), one swipe row on tablet and phone with a fading edge; bio left-aligned on phone and tablet; more room between cover label and title; Work menu says Collectibles; Specialties underline hugs the words; thinner round arrows; logo strip without its hairline; back-to-top only on phone and tablet, and only while scrolling up. Still open from the audit: medium refinements (two content widths, spacing, small text sizes, button family, tap areas, stats strip, movement and timing, holo on paper, phone card grid) and larger ones (contact panel with the case study, hero role line, shorter cover titles, new covers).
- 2026-12-24 (live): Curly Fraunces "f" swapped for a plain one in all serif text (bio, titles, privacy and 404 pages). She compared Source Serif and Newsreader on the site and chose to keep Fraunces with the plain f.
- 2026-12-23 (evening, live): Live holographic foil on 19 vault cards (first 31; 12 without foilboard taken off, and most others dialled back, at her request; Foilboard chip removed from Heise UD Portraits): rainbow on foilboard, metal shine on deco foil, moving with tilt, turn and a slow drift of light. Based on her foil prototype. See Live foil under Site structure.
- 2026-12-23 (later, live): Framed displays (The Show) have no pale mat between design and frame (`mp = 0`, mats black). Stray edges trimmed: Swiatek Conquering the Clay (white top/left), Swiatek Game Set Match (white right), Wallace and Reddick The Show (dark top/left), Reddick Daytona (1px left). Lenticular: the whole slab turns with the lens angle, also under the cursor, and the plastic glare follows. Later the same day at her request: the slab turns the same way as the orange lines, about 24° each way.
- 2026-12-23 (live): Mascot Lenticular rebuilt from her Sharkie card video: three layers stepping left/right with the tilt (11 steps, soft echo between steps): grey lines (frameA) one way, orange/yellow lines (frameC, laid over with 'lighten') the other way, top layer (title/frame/mascot, drawn 3.5% larger) a small amount as the front plane. Lines never vanish. Glow-in-the-dark: set backgrounds (`.arena-bg`, incl. the Highlights tunnel) and side cards dim with the lights. Magnetic buttons on desktop with a mouse (contact, LinkedIn, arrows, glow, back to top, view all, send); off on touch and reduced motion.
- 2026-12-22 (later, live): Fonts hosted on the site (`assets/fonts/`, inlined @font-face; `fonts.css` for other pages), no Google Fonts; Montserrat dropped (was unused); hero brush preloaded. Screen readers: `<main>` landmark, set/league tabs are pressed buttons (role=group, aria-pressed), Specialties links read their visible text, preloader hidden. Lighthouse accessibility 100. Polish: first-person intros (Bolar, Cephalo, Steps, Campus Map, Crash), curly apostrophes/ellipsis in visible text, 'VIEW →' under Specialties, branded `404.html`, /li and /be titles, footnote 'More work to follow after official release.', 'Trading Card Design' sub-heading removed, About photo up to 300 px on tablet/phone, loading screen starts at DOMContentLoaded and counts faster. She decided against a Client · Year · Role line (most work is recent Upper Deck); résumé link waits for her updated PDF.
- 2026-12-22 (live): From the site audit: KnowledgeCity videos start past their blank opening (`"start"` in portfolio.json, 2 s and 1 s) and loop back there; tablet poster stage no taller than its poster (no empty bands); Personal Illustration title and description in her words; lighter images (card images no longer downloaded twice, display posters 1600 px / JPG q80, Pictured in Time front re-saved). Full scroll about 11 MB, was 15 MB. Audit report delivered; open items: CV download, phone speed (self-host fonts, drop Montserrat), project meta lines, tab-list labels.
- 2026-12-22 (live): Vault tab bar: tabs centred; corner radius 23px (not fully round) so on two rows (about 820–1100 px wide) the red pill sits inside the shape; phone edge fade narrowed so it no longer eats the red pill.
- 2026-12-22 (live): Her red tunnel background for Highlights (`assets/collectibles/highlights/arena-bg-red.jpg`); it is dark, so the light-background tweaks are off (`HL_BG_LIGHT = false`). The glitter background was deleted. On laptop and up the red background is zoomed in a little (about 128% tall) so more texture sits behind the card.
- 2026-12-22 (live): New Collectibles and Displays intros removed; the earlier lines are back. Stats only in the strip under Specialties. Mascot Lenticular (Gritty) effect refined: three clean images (left / middle / right) with a short interlaced switch between them, fainter lens lines and rainbow sheen, less drift; it no longer rests between two images.
- 2026-12-21 (evening, live): Brighter Diamond Facet front (slab rebuilt). Vault bar thinner, brighter tab names (her pick 'A'); red timer line kept at her OK; card count moved to a small pill above the middle card, with a red line that fills until the next Highlights card plays. Pictured in Time (Beukeboom, UD Centennial) added as the 11th highlight. Highlights gets its own light background, her warm glitter pick (`assets/collectibles/highlights/arena-bg.jpg`), with a lighter tint and a darker card info box there.
- 2026-12-21 (live): Highlights tab first in the card vault (picks listed in `data/site.json`; her 10 picks), plays on its own every 5 s until a visitor touches the vault, loops on itself so the side cards are always highlights; each card keeps its own set name and background. Stats strip under Specialties, new Collectibles and Displays intros, All in `data/site.json`. Her 10 picks set; Black Diamond chips from her info. Sports-and-leagues stat and Set · Role · Designs line dropped at her request.
- 2026-12-21 (later, live): Removed Hutson Rookie Diamond Cutters and McDavid Gemography (not as clear as the Sýkora cutter); Black Diamond now 8 cards.
- 2026-12-21 (live): Black Diamond went live. MacKinnon removed (10 cards). Backs added for Hagens Gemography (G-HA) and Sýkora Rookie Diamond Cutters (RDC-AS). Dual Relics before Triple Relics. Black Diamond is the first vault tab. Background: her cave image, option B (`assets/collectibles/black-diamond/arena-bg.jpg`). `tools/make_slabs.py` now finds the repo folder by itself. This session ran in a cloud sandbox, not on her Mac.
- 2026-12-21: Handoff from the claude.ai chat to Claude Code. Live = main (Brand Displays update live). Black Diamond parked on `black-diamond`.

- 2026-12-17 (test branch): New BLACK DIAMOND tab in the card vault (last tab), 9 cards from 2026-27 Black Diamond: McDavid Gemography Auto, Matthews/Knies/Nylander Triple Relics, Hughes Dual Relics, Hutson Debut Relics Auto, Aho Relics Premium, MacKinnon Relics (front only, no card number), Schaefer Diamond Might, Hagens Diamond Facet, Hutson Rookie Diamond Cutters. Chips only from what's printed on the cards. No arena background yet.
- 2026-12-19 (evening, live): Brand Displays section head trimmed to title + one line: 'Athlete-autographed, large-format and framed work for leagues and licensors, taken from concept through approval to production.' (subheading removed). The Show pieces (Okada, Ospreay, Reddick, Wallace): Framed, 46 × 20 in.
- 2026-12-19 (later, live):  Hero second line now 'Licensed product and premium print' with 'collectibles · brand displays · motion' on its own line. Tab/share title 'Naomi Schaefer — Licensed Product & Print Designer'. Caption client line hidden for Upper Deck Authenticated (52 of 54; AEW still shows, smaller); UDA named once in the section's closing line. Specs strip now sentence case, label and value same size; sizes shown as '20 × 24 in'. Black Diamond moved to branch `black-diamond`.
- 2026-12-19 (live): Campaigns renamed Brand Displays & Campaigns everywhere (nav, rail, specialties, heading, meta descriptions); her one-line intro; subheading now 'Hard-Signed Displays and Showpieces'; hero line 'Licensed product and premium print designer: collectibles · brand displays · motion'; 'poster' wording replaced in visible text and About. Specs strip under each piece (Format · Size · Materials · License, empty ones hidden), with Size/Materials pre-filled from the old dimensions field on 44 pieces. Added color-scheme light only to stop Safari Adaptive Dark Mode.
- 2026-12-18 (test branch): Added Hagens Gemography Auto and Sýkora Rookie Diamond Cutters (fronts only, no card numbers). Both Gemography cards get the Silver Spectrum FX chip (her info). Slab tool now searches coarse-then-fine (9 min to under 1 min). More Black Diamond updates coming before go live.

- 2026-12-15 (evening, live): Campus Map description set in her words. About koi fade at the section's top/bottom edges and turn back before them (option `fade`, `walls`), so no straight cut line above the brush. Header koi: the brush's fish layer reaches 3px back over the header edge, filled with solid ink (option `seam`), to stop a hairline across fish in Safari. Cover previews now fill their boxes (they were set to 'cover' but styled as 'contain') with a 5% zoom; KnowledgeCity cover shows the sheet title.

- 2026-12-15 (later): KnowledgeCity copy set in her exact words (kicker, intro, steps 02 and 05, Beyond the storyboards). Storyboard sheets shown without the grey box; strip frames rebuilt from the docx images (no outline or white trim); scene frames stacked and larger; closing section larger. Steps Magazine and 3D Room descriptions replaced with her text; clay model image added to 3D Room before Materials. All live.
- 2026-12-15: KnowledgeCity case study rebuilt on the test branch (new intro, role columns, course titles for BUS1712 and BUS1718, 5-step script-to-final-cut workflow, scene cues, review section). Her role: storyboards built from licensed Shutterstock assets, then QC, animators, and her review of cuts; she did not illustrate or animate these scenes herself. Colour legend removed at her request. Page now ordered: process, then Course 1 BUS1712 (storyboard, scene cues, final cut joined from her 3 clips), then Course 2 BUS1718 (storyboard, final cut joined from both BUS1718 halves so it matches the full sheet), then course design and freelancers. Intro says these are highlights from two of many courses. The scene strip (9 BUS1712 frames) sits right under the BUS1712 storyboard; she asked to keep it. Scene development now uses the `scenes` block: script line, her direction cues (her own storyboard wording, trimmed) and frames, 4 scenes for BUS1712 and 1 for BUS1718. Intro lists her course range: business, finance, management, onboarding, remote work, safety; used by companies to train their teams. Presenter photos from the storyboard docs left out on purpose.
- 2026-12-11: Revision 1 went live (mobile, accessibility, performance, sharing, privacy, cleanup, About copy). Logo strip notes removed.
