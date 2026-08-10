import openai
from langchain_openai import OpenAIEmbeddings

from src.config import settings

_client_kwargs: dict = {"api_key": settings.openai_api_key}
if settings.openai_organization:
    _client_kwargs["organization"] = settings.openai_organization
if settings.openai_project_name:
    _client_kwargs["project"] = settings.openai_project_name

_embeddings = OpenAIEmbeddings(
    model=settings.embedding_model,
    client=openai.OpenAI(**_client_kwargs).embeddings,
    async_client=openai.AsyncOpenAI(**_client_kwargs).embeddings,
)


def create_embedding(text: str) -> list[float]:
    """Create an embedding for the given text using the OpenAI embeddings model."""
    return _embeddings.embed_query(text)
