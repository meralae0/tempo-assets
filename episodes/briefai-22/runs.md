# EN10 pilot — "100% Free" tools from TAAFT (17/12/2026)
Rules: no sign-up, no card, one real task, timed, checked against a known answer.
Source list: theresanaiforthat.com/just-released (17/12 ~12:00 Morocco), filter label "100% Free": VideoPrompt (2d), TaDaYoo AI Wishes Generator (3d), Reads.me (3d), Melon.surf (3d), Ritemark (4d), Dray (5d). Trending week "100% Free": Nuz, Coloromo, DrugCard, ScamCheck Grok.

## 1. VideoPrompt (videoprompts.tools) — 17/12 ~12:25
- Home claims "22 platforms · 107 templates · 14 languages", "free, instant, no sign-up". FAQ says "all 21 major AI video platforms" (22 incl. Tavus avatars). Classic builder output = template concatenation: "[Sora (OpenAI)] Cinematic Landscape. Camera: Slow Dolly In. Lighting: Golden Hour Natural. Style: Photorealistic 8K. Duration: 5 seconds."
- Text to Prompt: local Qwen2.5 in the browser (WebGPU). Engines: Fast ~430 MB, Balanced ~1.2 GB, Best ~2.2 GB download (one time). Picked Fast, platform Veo. Idea: "A girl in a yellow raincoat holding an old radio in a dark hallway turns her head toward an open door, where a tall faceless shadow leans forward. 2D animated horror."

## 2. ScamCheck Grok (scamcheckgrok.iacolettisoftware.com → redirects to scamcheckgrok.iacolsoft.com) — 17/12 ~12:27
- TAAFT label "100% Free". Site: "Free test drive: sign up for $1 worth of scans. No API key needed. After that, use your own API key." Own key "about 2 cents a scan, paid to xAI". Test drive not in EU/UK/CH. Images only (no text, no PDF). Page also sells Movie Maker Studio Pro $49.99.
- Verdict: NOT usable without an account → fails our rule (not tested further).
- Text to Prompt (Fast engine, Veo): model download ran, then error "[Invalid ShaderModule (unlabeled)] is invalid due to a previous error - While validating compute stage" (WebGPU). Retried once: same error. No prompt produced (Alae's Windows PC, Chrome).
- Fallback = the no-AI Builder (Veo, Anime-Inspired Scene, Slow Dolly In, Dramatic Chiaroscuro, Anime Cel-Shaded, 5 s) → "[Veo (Google)] Anime-Inspired Scene. Camera: Slow Dolly In. Lighting: Dramatic Chiaroscuro. Style: Anime Cel-Shaded. Duration: 5 seconds." = 20 words, NO subject: the girl, radio, hallway and shadow cannot be entered in the builder.
- Verdict: free and no sign-up = TRUE; useful = NO on this PC (AI engine crashed, builder = dropdown concatenation).

## 3. TaDaYoo AI Wishes Generator (tadayoo.com/wishes-generator) — 17/12 ~12:33
- Page: "FREE TOOL · FIRST WISH WITHOUT SIGNUP". Input: New Year, Sam, Best friend, place Tangier, food mint tea, moment "the night we missed the last ferry", tone Funny. 3 versions in ~15-20 s (measured 20.4 s incl. our polling overhead).
- V1 (49 words): "Sam, happy New Year! May your year be smoother than our Tangier ferry schedule, which is to say, may you actually catch what you're aiming for. And if you miss it again, I'll happily be the friend who stands beside you, pretending it was all part of the plan."
- V2 (43): "Sam, here's to a new year with fewer last-ferry disasters and way more mint tea. I can't promise I'll check the timetable, but I can promise to be right next to you when we miss it again. Cheers to my favorite bad planner!"
- V3 (43): "Happy New Year, Sam! May this year bring endless glasses of Tangier mint tea, zero panicked sprints to the port, and at least one more adventure as unforgettable as the night we missed the last ferry. Best friend, partner in chaos, never change."
- All 3 used real details (V3 used all three). After the first wish: "Sign in free to keep going: a new wish every day." Upsell: paid bouquets (Pricing), one free bouquet/month.
- Verdict: free = only the FIRST wish without account (label "100% Free" is generous); quality = good, personal, no clichés.

## 4. Coloromo AI Art Generator (coloromo.com → widget imageartwidget.coloromo.com) — 17/12 ~12:40
- Home: "Select & download FREE or buy prints!", shop with cart, prints, gift card. Upload = our EN9 hallway image (AI-made, no real person); the widget crops it to a square.
- Try 1: "Make some beautiful art!" → gallery "AI ART PERSONALIZER" showed only Coloromo loading placeholders; after 46.5 s the page reset to the upload screen. Try 2: upload bar stuck, button never came back.
- Verdict: no account asked before generating, but NO result in 2 tries (could be server load today).

## 5. Nuz (getnuz.co) — 17/12 ~12:38
- TAAFT trending week, "100% Free", "Released 4y ago". Website = "Get the App" only; banner "Nüz is joining Nourish for a better news experience." No web tool to test. (Page mock-up shows a real politician → not shown in our video.)

## Scoreboard (our rules: no account, no card, one real task)
| Tool | Free without account? | Result? |
|---|---|---|
| VideoPrompt | yes | AI engine crashed twice (WebGPU); builder can't take your scene |
| ScamCheck Grok | no (sign-up for $1 of scans, then own xAI key ~2 cents/scan) | not tested |
| TaDaYoo | first wish only | yes, 3 good personal wishes |
| Coloromo | yes | nothing after 46 s, 2 tries |
| Nuz | app only, joining Nourish | nothing on the web |
=> "100% Free" + usable in the browser with no account + a result: 1 of 5 (TaDaYoo, and only once).
