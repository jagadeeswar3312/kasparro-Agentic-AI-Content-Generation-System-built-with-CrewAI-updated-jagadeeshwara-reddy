"""Utility functions for main execution logic."""

import json
import logging
from typing import Any

from src.models import ProductModel
from src.tasks import ComparisonPageStrict, FAQPageStrict


def _coerce_model(value, model_cls):
    """Coerce CrewAI task output to Pydantic model, handling JSON strings."""
    if value is None:
        return None

    if isinstance(value, model_cls):
        return value

    if isinstance(value.raw, str):
        parsed = json.loads(value.raw)
        return model_cls.model_validate(parsed)

    return model_cls.model_validate(value.raw)


def _serialize(obj: Any) -> Any:
    """Serialize pydantic models or fallback to plain data."""
    if hasattr(obj, "model_dump"):
        return obj.model_dump()
    return obj


def extract_crew_outputs(crew, logger: logging.Logger) -> dict:
    """
    Extract and validate outputs from crew tasks.

    Returns:
        dict with keys: product, faq, comparison
    """
    data_task, faq_task, comparison_task = crew.tasks

    product = _coerce_model(getattr(data_task, "output", None), ProductModel)
    faq = _coerce_model(getattr(faq_task, "output", None), FAQPageStrict)
    comparison = _coerce_model(
        getattr(comparison_task, "output", None), ComparisonPageStrict
    )

    if product is None:
        raise ValueError("Data extraction task produced no output")
    if faq is None:
        raise ValueError("FAQ generation task produced no output")
    if comparison is None:
        raise ValueError("Comparison generation task produced no output")

    if len(faq.items) != 15:
        error_msg = f"FAQ count violation: expected 15, got {len(faq.items)}"
        logger.error(error_msg)
        raise ValueError(error_msg)

    logger.info(f"Successfully extracted outputs: product={product.name}, faq_count={len(faq.items)}")

    return {
        "product": _serialize(product),
        "faq": _serialize(faq),
        "comparison": _serialize(comparison),
    }

