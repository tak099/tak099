# The Free AI Desk: daily Short playbook (Phase 1)

A scheduled task starts a fresh cloud session 3 times a week, early enough that the Short is ready for review on Mon and Wed at 9 AM and Fri at 1 PM, Riyadh time and tells Claude to follow this file. Each run makes one finished Short and sends it to the channel owner for approval. Nothing is posted automatically in Phase 1.

Work from `shorts/` in the tak099/tak099 repository, on branch `claude/cloud-environment-setup-5auya8`. That branch holds the builder and the channel memory (hook bank, content map, lessons, competitors). Start every run with:

```bash
git fetch origin claude/cloud-environment-setup-5auya8 && git checkout -B claude/cloud-environment-setup-5auya8 FETCH_HEAD
cd shorts && bash setup.sh
```

Push results back to that same branch, so the next run starts smarter. The channel owner authorized this.

## Rules for every run

1. English only. Canadian spelling in on-screen text, titles and descriptions.
2. Faceless channel. Never clone or imitate a real person's voice. Use the Kokoro voice `af_heart`.
3. Never copy another creator's words, visuals or script. Outliers give the topic and the hook pattern only.
4. No winner claims between AI products unless a public, dated source backs the claim. Prefer "test it yourself" framing.
5. No finance, health or legal advice.
6. Every Short gets new layouts and new drawings. YouTube refuses ads on near-identical template videos.
7. If any step fails twice, stop, save what exists, and send the owner a push notification that names the failed step.

## Step 1. Research agent

```bash
mkdir -p runs/$(date +%F)
python3 automation/research.py runs/$(date +%F)/research.json 30
```

The script searches `data/search-queries.txt` and pulls the last 30 uploads of the 10 channels in `data/competitors.json`, like the reference workflow.

If research.py stops with "YouTube API error 400" or 403, no API key is saved yet. Use the web search fallback instead:

1. Run 4 web searches: new free AI tools this week, ChatGPT or Claude or Gemini feature updates this month, trending AI tips for work, AI tool news from the last 7 days.
2. List 10 candidate topics with the source link and date for each.
3. Save them to `runs/<date>/research.md`, marked "source: web search, no view data".

Read the top 20 outliers (or the 10 web candidates). Skip anything off-niche (gaming, finance tips, celebrity), anything older than 30 days, and anything already covered in `data/content-map.json`.

## Step 2. Hook agent

1. Pick the 2 strongest on-niche outliers.
2. Check vidIQ credits with `vidiq_balance`. If 10 or more credits are left, get both transcripts with `vidiq_video_transcript`. If not, work from titles only.
3. For each one, write the hook pattern into `data/hook-bank.md`: date, score, hook type, the pattern in your own words, source title. Never paste the creator's exact sentence.

## Step 3. Strategy agent

1. Read `data/content-map.json`, `data/lessons.md` and the hook bank.
2. Pick the pillar that is furthest below its `goal_share`. Never use the same pillar 2 runs in a row.
3. Pick one topic: an outlier topic that fits the pillar and is not in the map yet, or an item from `ideas`.
4. Pick a hook type that the lessons favour. With no lessons yet, rotate hook types.
5. Add the Short to `content-map.json` with `"status": "draft"`. The id is the next `shortN`.

## Step 4. Script agent

1. Use the khan-humanizer skill for the voice.
2. Length: 32 to 45 seconds, about 95 to 120 spoken words.
3. Structure: hook (0 to 3 s), problem (3 to 8 s), the useful part in 2 or 3 steps, a payoff line, a follow CTA naming The Free AI Desk.
4. The first 3 seconds must make sense with the sound off.
5. Save `videos/shortN/voice-script.txt` with a timing sheet, the same format as short1 and short2.

## Step 5. Fact-check agent

1. List every factual claim: tool names, prices, free tiers, features, numbers.
2. Check each one with web search against the tool's own website or a dated news source from the last 6 months.
3. Write `videos/shortN/factcheck.md`: claim, verdict (confirmed, changed, removed), source link.
4. Rewrite or remove any claim without a source. Repeat until every claim is confirmed. If a price or free tier is unclear, say "has a free plan" only when the official pricing page shows one.

## Step 6. Style and video agent

1. Pick a style from `styles` in `data/content-map.json`. Use the graph style for step-by-step workflows and the infographic style for everything else. Never use the same style 3 runs in a row.
1. Copy the style's template scene to `videos/shortN/scene.html`. Keep the theme system, helpers, caption engine, chapter pills and transitions.
2. Replace `phrases` with the new script lines and timings. Use `*word` for bold and `^word` for the pink highlight, about one highlight per line.
3. Replace `CH` and `CHL` with the new chapters.
4. Write new scene functions for this topic. Use different layouts from the last 2 Shorts: rotate between devices, cards, charts, timelines, checklists, before and after splits and diagrams. Use generic shapes for products. Do not draw real company logos.
5. Build with the pillar's music mood from `content-map.json`:

```bash
./build.sh shortN dark <mood>
```

## Step 7. Frame-check agent

```bash
python3 automation/qa.py output/shortN-dark-<mood>.mp4 videos/shortN/qa 1.5
```

1. Every automatic check must pass.
2. Open `videos/shortN/qa/contact-sheet.jpg` and look at it. Fail the Short for overlapping text, text cut off at the edges, words split mid-word, empty frames, a caption that does not match the picture, or a visual that suggests a false claim.
3. Fix the scene and rebuild. Up to 2 fix rounds.

## Step 8. Cover and caption agent

1. Pick the cover frame: the clearest frame in the first 3 seconds with the hook text visible. Re-run qa.py with that second so `cover.jpg` matches.
2. Write `videos/shortN/meta.md`:
   - 3 title options, each under 60 characters, the best one first.
   - Description: 2 short lines plus the sources from the fact check.
   - A pinned comment that asks a question.
   - 3 hashtags at most, including #Shorts.
   - The posting time: 7 PM Riyadh time on the build day.

## Step 9. Save

1. Upload to Google Drive folder "07 Ready for Review" (id `1gFXI39UdAEO_Nlv18IUIzYe_AGqwBBSf`): the MP4 as `Short NN - <title>.mp4`, `cover.jpg`, and `meta.md` as a Google Doc.
2. Commit `videos/shortN/`, the output MP4, the updated `data/` files and `runs/` to the session's branch and push.
3. Set the Short's status to `"review"` in the content map.

## Step 10. Approval

Send one push notification, under 200 characters:

`Short N ready: "<title>". Watch it in Drive > 07 Ready for Review. Reply Approve or Edit: <change>.`

Then end the turn and wait for the reply in this session.

- Approve: move the 3 files to "08 Approved - Post These" (id `1U4mSequla1W5HgItrIII5k4qtOaVYRyz`). Set status to `"approved"`. Reply with the title, description, pinned comment and posting time, ready to paste.
- Edit: make the change, rebuild, re-run steps 7 to 9, and send a new notification.
- No reply: the Short stays in review. The next run still goes ahead.

## Phase 2 and 3 (not active yet)

- Phase 2: posting through Metricool at 7 PM, the reply agent, and the analytics agent (needs the new channel connected).
- Phase 3: after about 15 posted Shorts, compare 3-day views with the channel normal. A hit (6x) gets 3 new hook versions. A flop (0.4x) gets one lesson line in `data/lessons.md`.
