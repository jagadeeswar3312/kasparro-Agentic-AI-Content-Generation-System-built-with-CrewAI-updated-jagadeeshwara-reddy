from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class _BaseModel(BaseModel):
    """Shared strict config for all schemas."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    @staticmethod
    def _normalize_str(value: str) -> str:
        return value.strip()

    @classmethod
    def _validate_non_empty(cls, value: str, field_name: str) -> str:
        normalized = cls._normalize_str(value)
        if not normalized:
            raise ValueError(f"{field_name} must not be empty or whitespace")
        return normalized


class InputModel(_BaseModel):
    """Validation schema for raw product data input before processing."""

    raw_text: str = Field(..., min_length=10, description="Raw product description text")

    @field_validator("raw_text")
    @classmethod
    def validate_raw_text(cls, value: str):
        normalized = cls._validate_non_empty(value, "raw_text")
        if len(normalized) < 10:
            raise ValueError("raw_text must contain at least 10 characters of product information")
        return normalized


class ProductModel(_BaseModel):
    name: str = Field(..., min_length=1)
    concentration: str = Field(..., min_length=1, description="e.g., '10% Vitamin C'")
    price_inr: int = Field(..., gt=0, description="Price in INR, whole number")
    ingredients: List[str] = Field(..., min_length=1)
    benefits: List[str] = Field(..., min_length=1)
    usage: str = Field(..., min_length=1)
    side_effects: str = Field(..., min_length=1)

    @field_validator("name", "concentration", "usage", "side_effects")
    @classmethod
    def validate_text_fields(cls, value: str, info):
        return cls._validate_non_empty(value, info.field_name)

    @field_validator("ingredients", "benefits")
    @classmethod
    def validate_list_fields(cls, value: List[str], info):
        if not value:
            raise ValueError(f"{info.field_name} must contain at least one item")
        cleaned = [cls._validate_non_empty(item, f"{info.field_name} item") for item in value]
        return cleaned


class FAQItem(_BaseModel):
    question: str = Field(..., min_length=1)
    answer: str = Field(..., min_length=1)

    @field_validator("question", "answer")
    @classmethod
    def validate_text_fields(cls, value: str, info):
        return cls._validate_non_empty(value, info.field_name)


class FAQPage(_BaseModel):
    product: ProductModel
    items: List[FAQItem] = Field(..., min_length=1)
    source: Optional[str] = Field(default=None, description="Provenance of FAQ content")

    @field_validator("items")
    @classmethod
    def validate_items(cls, value: List[FAQItem]):
        if not value:
            raise ValueError("items must contain at least one FAQItem")
        return value

    @field_validator("source")
    @classmethod
    def validate_source(cls, value: Optional[str]):
        if value is None:
            return value
        return cls._validate_non_empty(value, "source")


class ComparisonPage(_BaseModel):
    primary_product: ProductModel
    competitor_products: List[ProductModel] = Field(..., min_length=1)
    comparison_notes: List[str] = Field(..., min_length=1, description="Key differences or highlights")

    @field_validator("competitor_products")
    @classmethod
    def validate_competitors(cls, value: List[ProductModel]):
        if not value:
            raise ValueError("competitor_products must contain at least one ProductModel")
        return value

    @field_validator("comparison_notes")
    @classmethod
    def validate_notes(cls, value: List[str], info):
        if not value:
            raise ValueError(f"{info.field_name} must contain at least one note")
        cleaned = [cls._validate_non_empty(item, f"{info.field_name} item") for item in value]
        return cleaned


class FinalOutputModel(_BaseModel):
    product: ProductModel
    faq: FAQPage
    comparison: ComparisonPage
    highlights: List[str] = Field(..., min_length=1)
    disclaimers: List[str] = Field(..., min_length=1)

    @field_validator("highlights", "disclaimers")
    @classmethod
    def validate_lists(cls, value: List[str], info):
        if not value:
            raise ValueError(f"{info.field_name} must contain at least one item")
        cleaned = [cls._validate_non_empty(item, f"{info.field_name} item") for item in value]
        return cleaned
 

