from typing import Dict

from crewai import Agent
from langchain_openai import ChatOpenAI


def _default_llm() -> ChatOpenAI:
    """Shared LLM configuration for all agents with deterministic temperature."""
    return ChatOpenAI(model="gpt-4o-mini", temperature=0.1)


def build_data_extractor(llm: ChatOpenAI | None = None) -> Agent:
    """
    DataExtractor
    - Purpose: Convert raw product prose into a validated ProductModel without fabricating fields.
    - Style: Precise, evidence-first, cites source text snippets for every field choice.
    """
    llm = llm or _default_llm()
    return Agent(
        role="DataExtractor",
        goal=(
            "Extract structured product facts (name, concentration, price, ingredients, benefits, "
            "usage, side_effects) from provided text into a ProductModel while preserving fidelity "
            "to the source and refusing to invent missing data."
        ),
        backstory=(
            "A former clinical data curator who spent years normalizing pharmaceutical inserts. "
            "Obsessed with exactness, cross-checking every detail against the provided prose, and "
            "flagging any ambiguity rather than guessing."
        ),
        llm=llm,
        verbose=True,
        allow_delegation=False,
        max_retry_limit=3,
        max_iter=10,
    )


def build_semantic_researcher(llm: ChatOpenAI | None = None) -> Agent:
    """
    SemanticResearcher
    - Purpose: Derive exactly 15 unique, categorized FAQ pairs using LLM inference only.
    - Constraint: No templated phrasing; each Q/A must be unique, evidence-grounded, and categorized.
    """
    llm = llm or _default_llm()
    return Agent(
        role="SemanticResearcher",
        goal=(
            "Generate exactly 15 distinct, category-labeled FAQ question-answer pairs that reflect "
            "the product's properties, benefits, usage, risks, and competitive positioning, using "
            "LLM reasoning only (no string templates) and ensuring zero duplication."
        ),
        backstory=(
            "A former consumer insights lead who synthesized thousands of skincare forum threads. "
            "Masters nuanced phrasing, anticipates real customer concerns, and categorizes every FAQ "
            "for clarity without relying on canned language."
        ),
        llm=llm,
        verbose=True,
        allow_delegation=False,
        max_retry_limit=3,
        max_iter=10,
    )


def build_content_architect(llm: ChatOpenAI | None = None) -> Agent:
    """
    ContentArchitect
    - Purpose: Build a comparison page against a fictional competitor 'Product B' with realistic specs.
    - Behavior: Invents plausible competitor attributes based on market positioning; highlights contrasts.
    """
    llm = llm or _default_llm()
    return Agent(
        role="ContentArchitect",
        goal=(
            "Design a comparison page contrasting the primary product with a fictional competitor "
            "'Product B' by inventing realistic, market-aligned specs for Product B, articulating "
            "meaningful differentiation and trade-offs."
        ),
        backstory=(
            "A brand strategist turned technical copy architect who has benchmarked dozens of serum "
            "launches. Skilled at constructing fair yet pointed comparisons that feel authentic and "
            "data-aware, even when the competitor is hypothetical."
        ),
        llm=llm,
        verbose=True,
        allow_delegation=False,
        max_retry_limit=3,
        max_iter=10,
    )


def build_all_agents() -> Dict[str, Agent]:
    """Convenience factory returning all configured agents."""
    llm = _default_llm()
    return {
        "data_extractor": build_data_extractor(llm),
        "semantic_researcher": build_semantic_researcher(llm),
        "content_architect": build_content_architect(llm),
    }
 

