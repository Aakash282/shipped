# Data schema

One JSON object. Only `meta` is required. **Units are never implied: percentages use `"suffix": "%"` with the value as a whole number (36, not 0.36), money uses `"prefix": "$"`.** Estimates are rounded and, in `numbers`, carry `"prefix": "~"`. Links must start with `http://` or `https://`. `build.py` prints `WARN` lines for mistakes (fix and rebuild) and `CHECK` lines for words that may be sensitive (review each). **Every other section is optional: leave it out (or `null`) and its card disappears.** `sample-data.json` is a complete worked example. Numbers are plain numbers (no commas). Any `url` can be `null`. Any section can carry a `source` string, shown as the "How we counted" footnote.

```jsonc
{
  "meta": { "year": 2026, "firstName": "", "fullName": "REQUIRED: shown on every card", "role": "", "company": "",
            "showCompany": true,                       // false hides company name, blurb and logo everywhere
            "companyBlurb": "one sentence on what the company does", "window": "Jan 1 to Dec 7, 2026",
            "isSample": false },                       // isSample:true shows a "Sample data" ribbon
  "brand": { "primary": "#hex", "accent": "#hex", "accent2": "#hex", "dark": "#hex", "light": "#hex",
             "fontDisplay": "brand headline font", "fontBody": "brand body font",   // optional; used only if installed on the viewer's device, else the embedded Space Grotesk / Inter
             "logo": "path/to/logo.svg or https://...", "logoTheme": "dark" },  // SVG or transparent PNG; "light" = white logo. build.py embeds it; the finished page loads nothing from the network
             // card text colors are auto-picked for contrast; build.py embeds the logo or drops it (then the name shows)
  "numbers": { "kicker": "headline", "items": [ { "label": "", "value": 0, "prefix": "", "suffix": "" } ] },  // 3 to 6 items; first 4 also go on the closing card
  "weekly": { "labels": ["W01", "..."], "busy": [0], "productive": [0] },  // per-week composite scores, same length as labels
  "busiestWeek":    { "index": 0, "label": "Week 38", "dateRange": "Sep 14 to 18", "multiple": 2.4, "caption": "",
                      "stats": [ { "label": "messages", "value": 0, "avg": 0 } ] },   // index = position in weekly.busy
  "productiveWeek": { "...same as busiestWeek, index into weekly.productive", "highlights": [ { "kind": "PR", "title": "", "url": "" } ] },
  "projects": { "items": [ { "name": "", "share": 0.34, "channels": 0, "repos": 0, "meetings": 0, "docs": 0, "blurb": "", "url": "" } ] },  // top 5, #1 gets a hero card
  "people":   { "items": [ { "name": "", "initials": "", "role": "", "total": 0, "approx": true, "blurb": "",
                             "breakdown": { "chat": 0, "meetings": 0, "email": 0, "reviews": 0 } } ] },              // top 5 in ranked order, #1 = work bestie; total and breakdown are whole-window counts; approx:true shows a ~
  "risingConnection": { "name": "", "initials": "", "role": "", "unit": "messages", "early": 0, "earlyLabel": "Jan to Mar",
                        "late": 0, "lateLabel": "Sep to Nov", "series": [0], "seriesLabels": ["J"], "blurb": "" },  // series = per month
  "greatestHits": { "items": [ { "channel": "#x", "date": "Sep 17", "excerpt": "user's own words, max 25 words",
                                 "reactions": 0, "replies": 0, "emojis": ["🚀"], "url": "" } ] },                 // up to 4 shown
  "longestThread": { "channel": "", "date": "", "replies": 0, "participants": 0, "myReplies": 0, "topic": "one-line paraphrase", "url": "" },
  "chat": { "topChannels": [ { "name": "", "messages": 0 } ], "emojiGiven": "🙏", "emojiGivenCount": 0, "emojiReceived": "🔥", "emojiReceivedCount": 0 },
  "rhythm": { "heatmap": [[/* 24 ints, Mon */], "... 7 rows Mon..Sun"], "peakHour": "10am", "peakDay": "Tuesday",
              "earliest": "5:41am", "latest": "11:58pm", "chronotype": "Mid-morning Sprinter" },
  "meetings": { "hours": 0, "count": 0, "share": 0.36, "longest": { "title": "", "hours": 0 }, "topSeries": { "title": "", "count": 0 },
                "meetingFreeDays": 0, "busiestDay": "", "cities": [""] },
  "code": { "commits": 0, "prsOpened": 0, "prsMerged": 0, "reviews": 0, "streak": 0,
            "languages": [ { "name": "", "share": 0.5 } ], "repos": [ { "name": "", "contributions": 0 } ],
            "biggestPr": { "title": "", "url": "", "additions": 0, "deletions": 0 },
            "ci": { "runs": 0, "deploys": 0, "successRate": 0.94 } },
  "docs": { "created": 0, "edited": 0, "comments": 0, "mostEdited": { "title": "", "url": "", "edits": 0 },
            "mostCollaborative": { "title": "", "url": "", "collaborators": 0 } },
  "expenses": { "currency": "$", "priciestWeek": { "label": "", "dateRange": "", "total": 0, "reason": "" },
                "categories": [ { "name": "", "total": 0 } ], "trips": 0 },
  "badges": { "items": [ { "icon": "🚀", "name": "", "criterion": "", "stat": "", "earned": true,
                           "progress": { "current": 7, "target": 10 } } ] },   // progress only for earned:false
  "persona": { "name": "", "tagline": "", "reasons": ["", "", ""] },
  "milestones": { "kicker": "", "items": [ { "date": "Sep 17", "kind": "launch|release|milestone|company|initiative|event|win",
                  "title": "", "blurb": "", "url": "" } ] },                 // 6 to 12, in date order: the big moments timeline
  "months": { "items": [ { "month": "Jan", "highlight": "", "stat": "" } ] },
  "closing": { "line": "Same time next year?" }
}
```

To build: `python3 build.py data.json "Shipped.html"` drops the data into `template.html` and writes one self-contained page.
