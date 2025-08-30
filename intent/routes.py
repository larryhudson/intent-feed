import asyncio
import random
from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from urllib.parse import urlparse

from flask import current_app, redirect, render_template, request, url_for
from sqlmodel import Session, select

from .agents.extract_topics import extract_topics
from .agents.search_links import find_relevant_links_for_topic
from .models import Link, Topic


@dataclass
class FeedItem:
    id: int
    title: str
    url: str
    domain: str
    topic_name: str
    topic_id: int
    snippet: Optional[str] = None
    reason: Optional[str] = None
    published_date: Optional[str] = None
    feedback_is_good: Optional[bool] = None
    feedback_text: Optional[str] = None
    archived_at: Optional[datetime] = None


def get_session():
    engine = current_app.config["DATABASE_ENGINE"]
    return Session(engine)


def extract_domain(url):
    """Extract clean domain from URL (e.g., 'https://simonwillison.net' -> 'simonwillison.net')"""
    try:
        parsed = urlparse(url)
        return parsed.netloc
    except Exception:
        return url


def register_routes(app):
    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/create-topics", methods=["POST"])
    async def create_topics():
        brain_dump = request.form.get("brain_dump", "").strip()

        if not brain_dump or len(brain_dump.split()) < 3:
            return redirect(url_for("index"))

        with get_session() as session:
            existing_topics = session.exec(select(Topic)).all()
            topics_to_create = await extract_topics(brain_dump, existing_topics)
            
            for topic in topics_to_create:
                db_topic = Topic(**topic.model_dump())
                session.add(db_topic)
            session.commit()

        return redirect(url_for("show_topics"))

    @app.route("/topics")
    def show_topics():
        with get_session() as session:
            topics = session.exec(select(Topic)).all()
            return render_template("topics.html", topics=topics)

    @app.route("/generate-feed", methods=["POST"])
    async def generate_feed():
        with get_session() as session:
            # Check if we should only process topics without links
            only_new_topics = request.args.get('only-new-topics', '').lower() == 'true'
            
            if only_new_topics:
                # Get topics that don't have any links
                topics_query = select(Topic).where(~Topic.links.any())
                topics = session.exec(topics_query).all()
            else:
                # Get all existing topics
                topics = session.exec(select(Topic)).all()

            # Create semaphore to limit concurrent requests (respect API rate limits)
            semaphore = asyncio.Semaphore(3)

            async def search_topic_with_semaphore(topic):
                async with semaphore:
                    return topic, await find_relevant_links_for_topic(topic, session)

            # Search all topics concurrently with rate limiting
            search_tasks = [search_topic_with_semaphore(topic) for topic in topics]
            results = await asyncio.gather(*search_tasks, return_exceptions=True)

            # Process results and save links
            for result in results:
                if isinstance(result, Exception):
                    # Log error but continue with other topics
                    continue

                topic, links_to_create = result
                if links_to_create:
                    # Create and save links for this topic
                    for link_data in links_to_create:
                        db_link = Link(**link_data.model_dump(), topic_id=topic.id)
                        session.add(db_link)

            session.commit()

        return redirect(url_for("show_feed"))

    @app.route("/feed")
    def show_feed():
        topic_id = request.args.get('topic-id')
        
        with get_session() as session:
            # Get links, optionally filtered by topic, excluding archived items
            if topic_id:
                try:
                    topic_id = int(topic_id)
                    links_query = select(Link).where(
                        (Link.topic_id == topic_id) & 
                        (Link.archived_at.is_(None))
                    )
                    # Also get the topic for display
                    selected_topic = session.get(Topic, topic_id)
                except (ValueError, TypeError):
                    # Invalid topic_id, show all links (excluding archived)
                    links_query = select(Link).where(Link.archived_at.is_(None))
                    selected_topic = None
            else:
                links_query = select(Link).where(Link.archived_at.is_(None))
                selected_topic = None
            
            links = session.exec(links_query).all()

            # Create a flat list of FeedItems
            feed_items = []
            for link in links:
                feed_item = FeedItem(
                    id=link.id,
                    title=link.title,
                    url=link.url,
                    snippet=link.snippet,
                    reason=link.reason,
                    domain=extract_domain(link.url),
                    topic_name=link.topic.name if link.topic else "Unknown",
                    topic_id=link.topic_id,
                    published_date=link.published_date.strftime("%-d %B %Y")
                    if link.published_date
                    else None,
                    feedback_is_good=link.feedback_is_good,
                    feedback_text=link.feedback_text,
                    archived_at=link.archived_at,
                )
                feed_items.append(feed_item)

            # Randomize the order
            random.shuffle(feed_items)

            return render_template("feed.html", feed_items=feed_items, selected_topic=selected_topic)

    @app.route("/reset", methods=["POST"])
    def reset_feed():
        with get_session() as session:
            # Delete all links first (due to foreign key constraints)
            links = session.exec(select(Link)).all()
            for link in links:
                session.delete(link)

            # Then delete all topics
            topics = session.exec(select(Topic)).all()
            for topic in topics:
                session.delete(topic)

            session.commit()

        return redirect(url_for("index"))

    @app.route("/feedback/<int:link_id>", methods=["POST"])
    def add_feedback(link_id):
        feedback_type = request.form.get("feedback_type")  # "good" or "bad"
        feedback_text = request.form.get("feedback_text", "").strip()

        if feedback_type not in ["good", "bad"]:
            return redirect(url_for("show_feed"))

        with get_session() as session:
            link = session.get(Link, link_id)
            if link:
                link.feedback_is_good = feedback_type == "good"
                link.feedback_text = feedback_text if feedback_text else None
                link.feedback_added = datetime.now()
                session.commit()

        return redirect(url_for("show_feed"))

    @app.route("/archive/<int:link_id>", methods=["POST"])
    def archive_link(link_id):
        with get_session() as session:
            link = session.get(Link, link_id)
            if link:
                link.archived_at = datetime.now()
                session.commit()
        
        # Redirect back to feed, preserving any topic filter
        topic_id = request.form.get('topic_id')
        if topic_id:
            return redirect(url_for('show_feed', **{'topic-id': topic_id}))
        return redirect(url_for('show_feed'))

    @app.route("/topics/<int:topic_id>/edit", methods=["GET"])
    def edit_topic(topic_id):
        with get_session() as session:
            topic = session.get(Topic, topic_id)
            if not topic:
                return redirect(url_for("show_topics"))
            return render_template("edit_topic.html", topic=topic)

    @app.route("/topics/<int:topic_id>/edit", methods=["POST"])
    def update_topic(topic_id):
        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip()
        user_context = request.form.get("user_context", "").strip()

        if not name:
            return redirect(url_for("edit_topic", topic_id=topic_id))

        with get_session() as session:
            topic = session.get(Topic, topic_id)
            if topic:
                topic.name = name
                topic.description = description if description else None
                topic.user_context = user_context if user_context else None
                session.commit()

        return redirect(url_for("show_topics"))

    @app.route("/topics/<int:topic_id>/scan", methods=["POST"])
    async def scan_topic(topic_id):
        with get_session() as session:
            # Get the specific topic
            topic = session.get(Topic, topic_id)
            if not topic:
                return redirect(url_for("show_topics"))

            # Search for links for this topic only
            links_to_create = await find_relevant_links_for_topic(topic, session)
            
            if links_to_create:
                # Create and save links for this topic
                for link_data in links_to_create:
                    db_link = Link(**link_data.model_dump(), topic_id=topic.id)
                    session.add(db_link)

            session.commit()

        return redirect(url_for("show_feed", **{'topic-id': topic_id}))
