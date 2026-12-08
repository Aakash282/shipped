# Data schema

One JSON object. Only `meta` is required. **Every other section is optional: leave it out (or `null`) and its card disappears.** `sample-data.json` is a complete worked example. Numbers are plain numbers (no commas). Any `url` can be `null`. Any section can carry a `source` string, shown as the "How we counted" footnote.

```jsonc
{
  "meta": { "year": 2026, "firstName": "", "fullName": "", "role": "", "company": "",
            "companyBlurb": "one sentence on what the company does", "window": "Jan 1 to Dec 7, 2026",
            "isSample": false },                       // isSample:true shows a "Sample data" ribbon
  "brand": { "primary": "#hex", "accent": "#hex", "accent2": "#hex", "dark": "#hex", "light": "#hex",
             "fontDisplay": "Google Font name", "fontBody": "Google Font name" },   // card text colors are auto-picked for contrast
  "numbers": { "kicker": "headline", "items": [ { "label": "", "value": 0, "prefix": "", "suffix": "" } ] },  // 3 to 6 items
  "weekly": { "labels": ["W01", "..."], "busy": [0], "productive": [0] },  // per-week composite scores, same length as labels
  "busiestWeek":    { "index": 0, "label": "Week 38", "dateRange": "Sep 14 to 18", "multiple": 2.4, "caption": "",
                      "stats": [ { "label": "messages", "value": 0, "avg": 0 } ] },   // index = position in weekly.busy
  "productiveWeek": { "...same as busiestWeek, index into weekly.productive", "highlights": [ { "kind": "PR", "title": "", "url": "" } ] },
  "projects": { "items": [ { "name": "", "share": 0.34, "channels": 0, "repos": 0, "meetings": 0, "docs": 0, "blurb": "", "url": "" } ] },  // top 5, #1 gets a hero card
  "people":   { "items": [ { "name": "", "initials": "", "role": "", "total": 0, "blurb": "",
                             "breakdown": { "chat": 0, "meetings": 0, "email": 0, "reviews": 0 } } ] },              // top 5, #1 = work bestie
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
            "biggestPr": { "title": "", "url": "", "additions": 0, "deletions": 0 } },
  "docs": { "created": 0, "edited": 0, "comments": 0, "mostEdited": { "title": "", "url": "", "edits": 0 },
            "mostCollaborative": { "title": "", "url": "", "collaborators": 0 } },
  "expenses": { "currency": "$", "priciestWeek": { "label": "", "dateRange": "", "total": 0, "reason": "" },
                "categories": [ { "name": "", "total": 0 } ], "trips": 0 },
  "badges": { "items": [ { "icon": "🚀", "name": "", "criterion": "", "stat": "", "earned": true,
                           "progress": { "current": 7, "target": 10 } } ] },   // progress only for earned:false
  "persona": { "name": "", "tagline": "", "reasons": ["", "", ""] },
  "months": { "items": [ { "month": "Jan", "highlight": "", "stat": "" } ] },
  "closing": { "line": "Same time next year?" }
}
```

Three ways to get data into the page:
1. **Embed** (best): `python3 build.py data.json out.html` swaps the JSON inside `<script id="wrapped-data">`.
2. **Paste**: open `template.html`, click **Load data**, paste or drop the JSON.
3. **Link**: `python3 build.py data.json --link <url-of-template.html>` puts compressed data in the URL fragment. The fragment is never sent to the server, but anyone holding the link can read the data.
