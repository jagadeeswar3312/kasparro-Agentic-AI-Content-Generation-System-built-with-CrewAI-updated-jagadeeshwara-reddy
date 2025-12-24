from typing import List

from crewai import Task
from pydantic import Field, field_validator

from .models import ComparisonPage, FAQItem, FAQPage, ProductModel


class FAQPageStrict(FAQPage):
    """FAQ output enforcing exactly 15 unique items."""

    items: List[FAQItem] = Field(..., min_length=15, max_length=15)

    @field_validator("items")
    @classmethod
    def validate_count(cls, value: List[FAQItem]):
        if len(value) != 15:
            raise ValueError("items must contain exactly 15 FAQ entries")
        return value


class ComparisonPageStrict(ComparisonPage):
    """Comparison output enforcing a single fictional competitor 'Product B'."""

    competitor_products: List[ProductModel] = Field(..., min_length=1, max_length=1)

    @field_validator("competitor_products")
    @classmethod
    def validate_competitor(cls, value: List[ProductModel]):
        if len(value) != 1:
            raise ValueError("competitor_products must include exactly one competitor")
        competitor = value[0]
        if competitor.name.strip().lower() != "product b":
            raise ValueError("competitor product must be named 'Product B'")
        return value


def build_data_extraction_task(agent, input_text: str) -> Task:
    """Task for DataExtractor to produce a validated ProductModel from validated input."""
    return Task(
        description=(
            f"Parse the following source prose into a structured ProductModel:\n\n{input_text}\n\n"
            "Extract only evidence-supported fields (name, concentration, price_inr, ingredients, "
            "benefits, usage, side_effects) without fabrication. Cite the originating phrases when "
            "deciding each value and reject unverifiable fields."
        ),
        expected_output=(
            "A single ProductModel instance fully populated from the source text, "
            "with no invented values and all required fields present."
        ),
        agent=agent,
        output_pydantic=ProductModel,
    )


def build_faq_task(agent) -> Task:
    """Task for SemanticResearcher to generate exactly 15 categorized FAQs."""
    return Task(
        description=(
            "Using the validated product facts, infer exactly 15 unique, well-categorized FAQ "
            "question-answer pairs. Avoid templates; rely on LLM reasoning to craft distinct, "
            "consumer-relevant phrasing. Cover usage, efficacy, safety, skin concerns, layering, "
            "suitability, storage, timeframe for results, and comparisons to market norms."
        ),
        expected_output=(
            "An FAQPageStrict object containing exactly 15 FAQItem entries, each with a clear "
            "category/angle and no duplicated questions or answers."
        ),
        agent=agent,
        output_pydantic=FAQPageStrict,
    )


def build_comparison_task(agent) -> Task:
    """Task for ContentArchitect to produce a structured comparison page."""
    return Task(
        description=(
            "Construct a comparison page contrasting the primary product against a fictional competitor "
            "named 'Product B'. Invent realistic, market-aligned specs for Product B (price, actives, "
            "positioning) and articulate meaningful differentiators and trade-offs without copying. "
            "Highlight value, potency, tolerability, and audience fit."
        ),
        expected_output=(
            "A ComparisonPageStrict object with one competitor named 'Product B', containing plausible "
            "invented specs and clear comparison notes grounded in market reasoning."
        ),
        agent=agent,
        output_pydantic=ComparisonPageStrict,
    )
 

