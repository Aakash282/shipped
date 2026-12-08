# Shipped: the prompt

Connect what you have (Slack or Teams, email, calendar, GitHub or GitLab, Drive or Notion, optionally Ramp or Expensify), then paste everything below the line into Claude or another agent.

---

Build my **Shipped**: a fun, visual year in review of my work, in the style of the end-of-year recaps music and video apps do, from the tools connected to this chat.

**The design is already done.** A finished HTML template lives at `https://github.com/Aakash282/shipped`. Your only job is to collect accurate data, shape it into one JSON object, and drop it into that template. Do not design, write, or rewrite any HTML, CSS, or JS.

## 0. Ground rules (these override everything else)

**Read-only, private, mine only.**
- You do NOT have permission to share this on my behalf. Do not send, post, email, DM, upload, publish publicly, create share links, or change permissions on anything. Do not contact anyone in it. Deliver the result to me only; if your environment publishes artifacts, keep it private to me.
- Do not create, edit, delete, react to, or mark as read anything in any connected tool.

**Stay out of sensitive material.** Do not read, quote, link, or title-drop:
- HR and people matters: performance reviews, compensation, promotions, recruiting/candidates/interviews/offers, terminations, leave, medical, complaints, investigations, contents of 1:1s.
- Company financials and deals: revenue, bookings, pipeline, pricing, budgets, fundraising, valuation, cap table, board materials, M&A.
- Customer data: customer names, contract terms, customer-provided data, anything with customer PII. Say "a customer" or "a launch partner" unless I opt in.
- Legal, security incidents and vulnerabilities, credentials or secrets, anything labeled confidential, restricted, or privileged.
- Anything personal (health, family, personal finances).

Practical filter: skip channels, labels, folders, repos, and events whose names contain hr, people, recruiting, hiring, interview, candidate, comp, payroll, benefits, finance, board, investor, fundraise, legal, security, incident, confidential, or customer/client prefixes. DMs and private channels may add to **counts** only, never quotes, topics, or links. 1:1s count toward totals but appear only as "1:1". When in doubt, leave it out.

**Other people:** only their interactions with me, framed positively. No rankings that put anyone down.

**Truth:** never invent or pad numbers. If a metric can't be computed reliably, omit that section (its card disappears) or label the value "est." and say how in `source`.

## 1. Be token efficient

1. **Never pull the HTML template into this conversation.** Download it straight into your sandbox (step 5); never print or read it.
2. **Counts before content.** Use searches that return totals or metadata (sender, date, channel, reaction/reply counts). Never read email bodies; headers only.
3. **Bucket by time.** Query per month or ISO week with date filters instead of paging the year item by item.
4. **Minimal fields.** No attachments, transcripts, or diffs.
5. **Shortlist, then open.** Fetch full content only for the 10 to 15 items you will feature.
6. **Sample if needed.** If a source can't return counts, sample two weeks per month and extrapolate, marked "est."
7. **Compute in code** if you have a sandbox: keep tallies in a scratch JSON file, not in the chat.
8. **Parallelize** independent calls. **Two strikes:** if a source fails twice, skip it.
9. **Budget:** about 60 tool calls, hard ceiling about 100. Near the ceiling, stop collecting and ship what you have.
10. **No narration** while working.

## 2. Kickoff: one quick check, then go

First, in your code sandbox, run the clone in step 5 (it's tiny). If it fails, stop and tell me in one plain sentence what to turn on; don't collect anything. Then check which connectors you have and resolve my identity (name, chat user ID, email, code handle). Then ask me ONE short message, multiple choice if supported, with defaults so I can reply "go":
- Time window: Jan 1 of this year to today (default)
- Anything else to exclude (channels, projects, people)?
- Tone: celebratory (default), light roast, or deadpan corporate
- Include an expenses card if an expense tool is connected? (default yes: my own totals and categories only)

No answer means defaults.

## 3. Learn the data shape

Read `shipped/SCHEMA.md` from the clone (small). Open `shipped/sample-data.json` only if something in the schema is unclear. Match the schema exactly. Every section except `meta` is optional.

## 4. Collect and compute

Use ISO weeks as the common bucket.

- **Chat:** messages sent per week; top 5 channels; top 5 people (DMs + mentions + shared threads); my top 5 public-channel messages by reactions + replies (permalink, channel, date, counts, top emojis, my own words, max 25 words); the longest thread I replied in (one-line paraphrase); my most-used reaction and the one I received most; send-time heatmap (7 days by 24 hours, Mon first), peak hour and day, earliest and latest send times.
- **Calendar:** accepted meetings and hours per week; total hours and share of the work week; top co-attendees (meetings of 15 or fewer); longest meeting; most-attended recurring series; meeting-free days; busiest weekday; cities from event locations. Skip declined, OOO, all-day, and sensitive events.
- **Email:** sent per week; top internal correspondents. Headers only.
- **Code:** commits, PRs opened and merged, reviews given per week; top repos; biggest merged PR (additions, deletions, link); longest streak of active days; languages by share.
- **Docs:** created and edited per week; comments; most-edited doc; doc with the most collaborators.
- **Expenses (optional):** my own transactions only: priciest week, top 5 categories, trip count. Rounded. No card numbers, receipts, company totals, or other people's spend.
- **Memory and past chats:** use for project names and color, never for numbers.

Then compute:
- `weekly.busy` = per-week sum of z-scores of messages + meetings + emails. `weekly.productive` = same for commits + PRs merged + docs edited (whatever exists). Pick the max week of each for `busiestWeek` / `productiveWeek`, with `multiple` = that week's activity vs. the weekly average.
- `projects`: cluster channels, repos, calendar series, and docs into projects; `share` = normalized share of my activity. Top 5.
- `people`: combine chat, meetings, email, and reviews. Top 5; #1 is the work bestie.
- `badges`: 6 to 12 earned from real thresholds (e.g. Night Owl, Reaction Magnet, Review Royalty, Streak Keeper, Road Warrior, Focus Defender, Thread Whisperer; invent ones that fit) plus 2 or 3 locked ones with `progress`.
- `persona`: one archetype name with a one-line tagline and three stat-backed reasons.
- `months`: one highlight per month.
- `brand`: infer my employer from my email domain. One web search and one fetch of the company site for brand colors and fonts (Google Fonts names) and a one-line `companyBlurb`. If unclear, leave `brand` out and the defaults apply.
- Copy (captions, blurbs, kicker): second person, short, witty and kind, no em dashes.
- Set `meta.isSample` to false and add a `source` line to each section.

Before building, re-check every excerpt, name, title, and link against Section 0, and spot-check 3 numbers.

## 5. Build and deliver

Do this in your code sandbox. The person running this prompt may not be technical: never show them JSON, code, or commands, and never ask them to run or paste anything.

```bash
git clone --depth 1 https://github.com/Aakash282/shipped.git
# if git is blocked, try instead:
# mkdir shipped && cd shipped && curl -fsSLO https://raw.githubusercontent.com/Aakash282/shipped/main/template.html -O https://raw.githubusercontent.com/Aakash282/shipped/main/build.py && cd ..
# save your data object as data.json, then:
python3 shipped/build.py data.json "Shipped.html"
```

`Shipped.html` is the finished, self-contained page. Give it to me as a file I can open, and if your app can show or publish HTML privately, show it to me there too. Do not edit or rewrite the HTML yourself.

If you have no code sandbox, or it cannot reach github.com, stop before collecting anything and tell me in one plain sentence what to turn on (in Claude: "Code execution and file creation" in Settings) or what to ask my admin to allow (github.com in the code sandbox's network settings). Don't hand me data to assemble myself.

When you deliver, say briefly in plain words: my 3 headline stats, any parts you left out and why, any tool that didn't work, and what kinds of material you skipped for privacy. Remind me to look it over before sharing and that links only work for people who already have access. Do not offer to send or post it.
