# Intent

### TL;DR

A mobile-friendly web app for solo use that transforms aimless scrolling into focused engagement by generating a personal feed of actionable, timely content based on your goals and interests. Dump your thoughts into 'buckets'; AI parses them and builds a feed with the latest, most relevant links. Designed to reduce mindless web use and help you make progress on what matters to you, wherever you are.

---

## Goals

### Business (Developer/Personal) Goals

* Launch a functioning MVP in under one day of focused solo work.

* Minimize technical complexity to enable rapid iteration and personal maintainability.

* Validate that AI-curated feeds based on personal “buckets” are more engaging and productive than generic distraction sites.

* Build a codebase with simple, extensible architecture for future personal enhancements.

### User Goals

* Quickly capture what’s top-of-mind without structure or friction.

* Receive a curated, visually pleasing feed with links and content tied to real personal interests/goals.

* Experience low-friction, mobile-friendly engagement that replaces Twitter/Hacker News-style doomscrolling.

* Leave a session with new ideas or resources that are both actionable and personally relevant.

### Non-Goals

* No user accounts, sharing, or social features; strictly solo use.

* No sophisticated topic analytics, tagging, or history tracking in MVP.

* No deep AI customization, feedback, or reinforcement loops—just input and instant feed.

---

## User Stories

**Persona: Larry (Solo User/Builder/Admin)**

* As a user, I want to quickly brain dump what's on my mind, so that I can define areas that actually matter to me in this moment.

* As a user, I want AI to turn my unstructured notes into clear "buckets/topics," so that I don’t have to organize or tag things manually.

* As a user, I want to instantly get a scrollable feed of current, high-quality links per topic, so that I have focused content to browse instead of wasting time on traditional feeds.

* As an admin, I want basic error feedback if parsing or fetching fails, so that problems are visible and fixable.

* As a user, I want the UI to be clean and work perfectly on mobile, so that I actually use it when bored or distracted.

---

## Functional Requirements

* **Input & Parsing (Priority: Critical)**

  * *Freeform Input:* Single text box for rapid brain dump (no formatting, unlimited text).

  * *Basic "Bucket" Parsing:* AI parses input to extract 3–7 actionable topics/goals from brain dump.

* **Topic Management (Priority: High)**

  * *On-the-fly Topic Extraction:* No need for user review/edit of topics for v1—just display them as parsed.

  * *Ephemeral Session Storage:* Keep current session topics until user returns or resets.

* **AI Fetching (Priority: Critical)**

  * *Relevant Link Fetching:* For each topic, AI calls web search and returns 2–3 current, high-quality links per bucket.

  * *Minimal rate-limiting/error handling*: Alert if web fetch fails or if link set is thin.

* **Feed UI (Priority: Essential)**

  * *Scrollable Mobile Feed:* Simple, card-based scrollable feed with topic headers and fetched links (titles, snippets, source badges).

  * *Session Reset:* Button to clear everything and start over.

* **Data/Storage (Priority: Essential)**

  * *Session-Level Storage Only*: No persistence/user authentication.

  * *Temporary SQLite/Local Storage:* Only for live session; no history/logs.

---

## User Experience

**Entry Point & First-Time User Experience**

* User visits Intent on mobile or desktop (usually mobile, via saved home screen/bookmark).

* Instantly sees a clean, welcoming interface: logo/title, single “Brain Dump” textbox, one big action button.

* Optional: One-sentence instruction at top (“Type out everything on your mind. We’ll curate you a feed.”).

**Core Experience**

* **Step 1:** Brain Dump

  * User enters a stream of thoughts/goals/focus areas in a text box.

  * Button: “Curate My Feed.”

  * UX: Minimal chrome—only textbox, action button, reassuring progress spinner.

  * Validation: Reject empty input, prompt for more than two words.

* **Step 2:** Bucket Parsing

  * Backend AI parses input, displays topic “buckets” on separate cards (with minimal lag/spinner).

  * Each bucket shows a quick label (e.g. “Running,” “Python Automation Project”) below a mini icon.

* **Step 3:** AI Link Fetching

  * Automated fetch runs for each topic (parallel or sequential, with spinner/placeholder if slow).

  * Each topic card populates with 2–3 links; title, snippet, and favicon/source badge.

  * UX: Smooth animation as cards fill; on error, shows “No results, try again” button.

* **Step 4:** Browsing and Engagement

  * User scrolls feed, taps to open interesting links in new tabs.

  * No login, bookmarking, or “likes”—just reading.

* **Step 5:** Session Reset

  * At any point, tap “Reset” to clear feed and start with a fresh brain dump.

**Advanced Features & Edge Cases**

* If AI fails to parse buckets, fallback to presenting entire input as a single feed.

* If fetching fails for certain topics, show explicit error messaging on those cards.

* If all topics fetch zero links, prompt user to rephrase or try again.

* Stretch (not in MVP): Option to retry/broaden a single topic, dark mode toggle.

**UI/UX Highlights**

* Big, readable font, high contrast, touch-friendly tap targets.

* Card-based topic layout enables quick scanning and finger scrolling.

* Minimalist: No menus, popups, settings, branding only as needed.

* Responsive for all modern mobile browsers; graceful fallback on desktop.

---

## Narrative

It’s a typical mid-afternoon slump, and your thumb instinctively hovers over the Twitter icon. Instead, you remember Intent: your personal curated distraction feed. In two seconds you open the web app, greeted by a big welcoming textbox. You dump out the swirling mix in your head—projects, hobbies, nagging curiosities. AI quickly sifts through and presents back crisp, focused “buckets” representing each theme on your mind.

With a quick tap, you’re scrolling a feed generated just for you—not what’s viral or trending, but resources mapped to your current goals. No doomscrolling, no hot takes, no distraction rabbit holes. You find a guide for a side project, a fresh article on your running technique, and a thoughtful essay about learning you would have missed elsewhere. In a few swipes, you’re not only engaged, but actually inspired. You close Intent feeling lighter, your mind recharged, and the urge to drift into passive social feeds—gone.

---

## Success Metrics

### User-Centric Metrics

* Sessions started per day (self-tracked in daily notes)

* Fraction of sessions with >1 link clicked

* Subjective session value (quick 1–5 star post-session prompt for personal tracking)

### Business Metrics

* Days per week Intent replaces another distraction feed (personal “habit stickiness”)

* Developer time to first shippable MVP (target: <8 hours)

### Technical Metrics

* Feed load time (target: <3s from submit to links visible)

* Failed AI parse/fetch rate (<5% of requests)

* Session stability (no unhandled exceptions 95%+ of sessions)

### Tracking Plan

* Brain dump submitted (event: "input_submitted")

* Topics parsed (event: "topics_parsed")

* Links fetched (event: "links_fetched")

* Link clicked (event: "link_clicked")

* Feed reset/session cleared (event: "feed_reset")

* {Optional for future}: Session subjective rating logged

---

## Technical Considerations

### Technical Needs

* **Front-End:** Responsive mobile-first SPA (simple form, cards, minimal nav)

* **AI Agent:** Local or OpenAI call to parse input to buckets + rerank/summarize topics

* **Web Fetching:** API layer to perform Google/DDG/Bing search and extract clean titles/snippets for each topic

* **Data Model:** Minimal—session in-memory or ephemeral SQLite/local storage for feed display; no persistent history

* **Back-End:** Lightweight server for orchestrating AI, search API calls, and serving static assets

### Integration Points

* Web search APIs (OpenAI Web, SerpAPI, or other quick-fetch wrapper)

* OpenAI/comparable LLM API for input-to-topic parsing

* {Stretch}: Local Chroma/embedding store if evolving toward persistent recommendations

### Data Storage & Privacy

* All data local/session-limited; no authentication or user data storage

* No persistent logs or analytics; SQLite/local storage cleared on session reset

* No third-party tracking/scripts; code remains fully personal and private

### Scalability & Performance

* MVP for solo use; single user, minimal requests per minute

* No horizontal scaling or DB optimization required for v1

* All endpoints rate-limited to avoid accidental search API bans

### Potential Challenges

* Free/cheap search APIs may rate-limit, reducing real-time response for link fetching

* Occasional poor topic parsing by AI due to unstructured/debounced input

* Network errors or API downtime; needs clear error UI but not full retry logic for v1

* Basic security (CORS, input validation), but no major threat surface for personal-only MVP

---

## Milestones & Sequencing

### Project Estimate

* **Extra-small:** 1 day (primary MVP—core experience only)

* **Stretch additions:** +1–2 half-days for error handling and polish

### Team Size & Composition

* **Extra-small:** 1 person (Larry) does product, coding, design, and testing

### Suggested Phases

**Phase 1: MVP Build & Launch (1 day)**

* Key Deliverables:

  * Design UI wireframe (Larry)

  * Build frontend with textbox, action button, session-limited feed (Larry)

  * Integrate topic parsing via LLM (Larry)

  * Integrate web search API, with link fetching per topic (Larry)

  * Basic error handling/edge case UX (Larry)

* Dependencies:

  * Access to OpenAI/comparable API

  * Access to web search API with adequate quota

**(Optional) Phase 2: Post-MVP Polish (0.5–1 day)**

* Key Deliverables:

  * Enhanced error state design (Larry)

  * Visual/UI polish for mobile (Larry)

  * Basic subjective session “value” prompt (Larry)

* Dependencies:

  * User feedback (personal note-taking)

  * Additional free time

**(Future/Stretch) Phase 3: Feature Expansion**

* Key Deliverables:

  * Optional local history/logs

  * “Retry this topic,” basic feedback loop

  * Chroma/embedding store for longer-term recommendations

---