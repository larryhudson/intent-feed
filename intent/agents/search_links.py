import os
from datetime import datetime, timedelta
from typing import Any

import logfire
from dotenv import load_dotenv
from exa_py import Exa
from pydantic import BaseModel
from pydantic_ai import Agent, RunContext

from intent.models import Link, LinkCreate, Topic
from sqlmodel import Session, select

load_dotenv()

logfire.configure(scrubbing=False)


class SearchResult(BaseModel):
    title: str
    url: str
    snippet: str
    published_date: str | None = None


async def retrieve_webpage_contents(url: str) -> str:
    """
    Retrieves the contents of a webpage.
    """
    exa_api_key = os.getenv("EXA_API_KEY")
    if not exa_api_key:
        logfire.error("EXA_API_KEY not found in environment variables")
        return None

    exa = Exa(api_key=exa_api_key)

    contents_response = exa.get_contents(urls=[url], livecrawl="fallback")

    return contents_response.results[0].text


async def search_web_for_query(
    _context: RunContext[None],
    query: str,
) -> list[Any] | None:
    """
    Searches for relevant links for a given query using Exa AI.
    """

    exa_api_key = os.getenv("EXA_API_KEY")
    if not exa_api_key:
        logfire.error("EXA_API_KEY not found in environment variables")
        return None

    try:
        exa = Exa(api_key=exa_api_key)

        # Search for recent, high-quality content related to the topic
        # Use the past 30 days to ensure fresh content
        start_published_date = (datetime.now() - timedelta(days=30)).strftime(
            "%Y-%m-%d"
        )

        search_response = exa.search(
            query=query,
            type="neural",  # Use neural search for semantic matching
            use_autoprompt=True,  # Let Exa optimize the query
            num_results=5,
            start_published_date=start_published_date,
            include_domains=None,  # Allow all domains
            exclude_domains=[
                "reddit.com",
                "twitter.com",
                "facebook.com",
            ],  # Exclude social media
        )

        return search_response.results

    except Exception as e:
        logfire.error(f"Error searching for query '{query}': {str(e)}")
        return None


def get_current_date() -> str:
    """
    Gets the current date.
    """
    return datetime.now().strftime("%Y-%m-%d")


FIND_RELEVANT_LINKS_FOR_TOPIC_SYSTEM_PROMPT = f"""
You are a helpful assistant that finds high-quality, relevant links for a given topic that will be NEW and different to the user.

You have access to tools for searching the web and retrieving webpage content. Use these tools strategically:
- Perform multiple searches with different search terms to explore various angles of the topic
- Try different search strategies (specific terms, broader concepts, related subtopics)
- Retrieve webpage content when you need to evaluate the quality and relevance of potential links
- Use content retrieval to verify that links contain substantial, valuable information

Focus on finding links that are:
- From credible, authentic sources appropriate to the topic (established publications, respected creators, recognized experts, trusted platforms)
- Substantive and thoughtful rather than superficial or low-effort content
- Genuinely valuable to someone interested in the topic, whether that's educational, inspirational, entertaining, or insightful
- Well-crafted with clear, honest titles that accurately represent the content
- Fresh and current when relevance depends on timeliness
- Rich in depth, creativity, or genuine insight appropriate to the subject matter
- Likely to be NEW discoveries for the user - avoid obvious, mainstream, or widely-known sources that most people would already be familiar with
- Offering unique perspectives, lesser-known experts, or emerging voices in the field
- From diverse sources and viewpoints to broaden the user's understanding

Prioritize discovering hidden gems, specialized resources, and fresh takes over the most popular or obvious results. The goal is to surprise and delight the user with content they probably haven't encountered before.

Adapt your quality standards to the topic: for educational subjects prioritize expertise and accuracy, for creative topics prioritize authenticity and artistic merit, for entertainment focus on quality and originality, for practical topics emphasize usefulness and clarity.

The current date is {get_current_date()}. Please try to find up-to-date information and links.
"""


async def find_relevant_links_for_topic(
    topic: Topic, session: Session = None
) -> list[LinkCreate] | None:
    """
    Finds relevant links for a given topic using Exa AI.
    """
    
    # Get recent feedback for this topic to improve recommendations
    feedback_context = ""
    if session:
        feedback_links = session.exec(
            select(Link)
            .where(Link.topic_id == topic.id)
            .where(Link.feedback_is_good.is_not(None))
            .order_by(Link.feedback_added.desc())
            .limit(5)
        ).all()
        
        if feedback_links:
            feedback_examples = []
            for link in feedback_links:
                feedback_type = "GOOD" if link.feedback_is_good else "BAD"
                feedback_text = f" (Reason: {link.feedback_text})" if link.feedback_text else ""
                feedback_examples.append(
                    f"- [{feedback_type}] \"{link.title}\" - {link.url} - {link.snippet[:100]}...{feedback_text}"
                )
            
            feedback_context = f"\n\n## Previous Link Feedback for This Topic\n\nLearn from these examples of what the user found helpful or unhelpful:\n\n" + "\n".join(feedback_examples) + "\n\nUse this feedback to guide your search and avoid similar bad links while finding more links like the good ones."

    system_prompt = FIND_RELEVANT_LINKS_FOR_TOPIC_SYSTEM_PROMPT + feedback_context

    agent = Agent(
        system_prompt=system_prompt,
        model="claude-sonnet-4-20250514",
        output_type=list[LinkCreate],
        tools=[search_web_for_query, retrieve_webpage_contents],
    )

    result = await agent.run(
        f"Find relevant links for topic: {topic.name}\n\nDescription: {topic.description}\n\nUser Context: {topic.user_context or 'No additional context provided'}"
    )

    return result.output if result else None
