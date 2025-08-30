from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field, field_validator
from sqlmodel import Field, Relationship, SQLModel, create_engine


class TopicCreate(BaseModel):
    """
    A high-level topic that the user cares about.
    """

    name: str = Field(description="A clear, concise name for the topic")
    description: str = Field(
        description="A brief description of what this topic encompasses"
    )
    user_context: str = Field(
        description="Relevant context about why the user cares about this topic, what they want to achieve, their current situation, goals, or specific interests"
    )


class Topic(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    description: Optional[str] = None
    user_context: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationship to links
    links: List["Link"] = Relationship(back_populates="topic")


class LinkCreate(BaseModel):
    """
    A link that is relevant to a given topic.
    """

    title: str = Field(description="The title of the linked article or resource")
    url: str = Field(description="The URL of the linked resource")
    snippet: Optional[str] = Field(
        default=None, description="A brief excerpt or summary of the content"
    )
    reason: str = Field(
        description="Explanation of why this link is relevant to the user's specific context and goals"
    )
    published_date: Optional[datetime] = Field(
        default=None,
        description="The date the link was published, in the format YYYY-MM-DD",
    )

    @field_validator('published_date', mode='before')
    @classmethod
    def parse_published_date(cls, v):
        if v is None or isinstance(v, datetime):
            return v
        if isinstance(v, str):
            return datetime.strptime(v, '%Y-%m-%d')
        return v


class Link(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    topic_id: int = Field(foreign_key="topic.id")
    title: str
    url: str
    snippet: Optional[str] = None
    reason: Optional[str] = None
    source: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    published_date: Optional[datetime] = None
    
    # Feedback fields
    feedback_is_good: Optional[bool] = None
    feedback_text: Optional[str] = None
    feedback_added: Optional[datetime] = None
    
    # Archive field
    archived_at: Optional[datetime] = None

    # Relationship to topic
    topic: Optional[Topic] = Relationship(back_populates="links")


def create_db_and_tables(database_url):
    engine = create_engine(database_url, echo=True)
    SQLModel.metadata.create_all(engine)

    return engine
