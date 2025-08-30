# Intent Feed Implementation Plan (Flask Version)

## Architecture Overview
- **Backend**: Flask with Jinja2 templates for server-side rendering
- **Frontend**: Mobile-first responsive HTML templates with HTMX for dynamic updates
- **AI**: Pydantic-AI for topic extraction from brain dumps
- **Search**: Web search API (SerpAPI or similar) for link fetching
- **Storage**: SQLModel with SQLite for persistent topics and links
- **Async**: Threading/background tasks for AI and search API calls

## Implementation Steps

### 1. Flask App Structure & Data Models
- Set up Flask app with SQLModel integration
- Create SQLModel models: `Topic`, `Link`
- Create template structure (base.html, index.html, feed.html)
- Add static files directory for CSS/JS
- Initialize SQLite database

### 2. Core Routes & Templates
- `GET /` - Main page with brain dump form
- `POST /create-topics` - Handle brain dump, extract topics with AI, persist to DB
- `POST /generate-feed` - Fetch links for existing topics, persist to DB, render feed
- `POST /reset` - Clear all topics and links from DB, redirect to home
- Create responsive Jinja2 templates with mobile-first CSS

### 3. AI Integration (Pydantic-AI)
- Configure AI agent for topic extraction (3-7 buckets from brain dump)
- Implement background processing with loading states
- Add fallback handling for failed AI parsing
- Input validation (minimum word count, empty input rejection)

### 4. Web Search Integration
- Integrate search API for link fetching per topic
- Extract clean titles, snippets, and source information
- Handle 2-3 links per topic with error states
- Use threading for parallel search requests

### 5. Frontend Polish
- Mobile-first responsive CSS with card-based layout
- HTMX for smooth page updates without full refreshes
- Loading spinners and progress indicators
- Touch-friendly interface with clear visual hierarchy
- Clean, minimal design matching PRD specifications

### 6. Database & Error Handling
- SQLModel database operations for topics and links
- Basic error pages and graceful degradation
- Rate limiting to prevent API quota exhaustion
- Environment variables for API keys

## Key Technical Decisions
- Server-side rendering with Jinja2 for faster initial loads
- HTMX for dynamic updates without SPA complexity
- Threading for async AI/search calls (simpler than full async)
- SQLModel + SQLite for simple persistent storage (no auth needed)
- Flask's built-in development server for MVP

## Data Models
- `Topic` (id, name, created_at)
- `Link` (id, topic_id, title, url, snippet, source, created_at)

## File Structure
```
/templates/
  base.html (layout)
  index.html (brain dump form)
  topics.html (parsed topics)
  feed.html (curated links)
/static/
  style.css (mobile-first)
  app.js (HTMX interactions)
app.py (main Flask application)
```

## Success Criteria
- Complete brain dump to curated feed flow in <3 seconds
- Mobile-responsive interface that works on all modern browsers
- Graceful error handling for AI/search failures
- Clean, minimal UI matching the PRD specifications