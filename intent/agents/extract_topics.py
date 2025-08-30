import logfire
from dotenv import load_dotenv
from pydantic_ai import Agent

from intent.models import Topic, TopicCreate

load_dotenv()

logfire.configure()
logfire.instrument_pydantic_ai()

EXTRACT_TOPICS_SYSTEM_PROMPT = """
From the unstructured text, extract a list of high-level topics that the user cares about.

For each topic, provide:
- name: A clear, concise name for the topic
- description: A brief description of what this topic encompasses
- user_context: Relevant context about why the user cares about this topic, what they want to achieve, their current situation, goals, or specific interests related to this topic. This context will help find more relevant and useful resources.

Extract the user's motivations, goals, current challenges, or specific aspects they're interested in for each topic.

IMPORTANT: Avoid creating duplicate topics. If existing topics are provided in the user message, do not create new topics with the same or very similar names.
"""


async def extract_topics(brain_dump: str, existing_topics: list[Topic] | None = None) -> list[TopicCreate] | None:
    """
    Extracts high-level topics from a brain dump.
    """

    agent = Agent(
        system_prompt=EXTRACT_TOPICS_SYSTEM_PROMPT,
        model="claude-sonnet-4-20250514",
        output_type=list[TopicCreate],
    )

    user_prompt = brain_dump
    if existing_topics:
        topic_details = [f"{topic.name}: {topic.description}" for topic in existing_topics]
        user_prompt += f"\n\nExisting topics to avoid duplicating:\n" + "\n".join(f"- {detail}" for detail in topic_details)

    result = await agent.run(user_prompt)

    return result.output if result else None
