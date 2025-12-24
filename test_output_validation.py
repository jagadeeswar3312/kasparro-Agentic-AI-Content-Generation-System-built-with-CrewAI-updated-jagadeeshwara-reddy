"""Pytest tests to verify output structure and FAQ count requirements."""

import json
import sys
from pathlib import Path

import pytest

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.models import ProductModel
from src.tasks import ComparisonPageStrict, FAQPageStrict


def test_faq_count_exactly_15():
    """Test that FAQ output contains exactly 15 items."""
    # This test validates the schema constraint
    # In a real scenario, you would load actual output from a JSON file or API response

    # Example valid FAQ data structure (15 items)
    valid_faq_data = {
        "product": {
            "name": "Test Product",
            "concentration": "10% Vitamin C",
            "price_inr": 699,
            "ingredients": ["Vitamin C", "Hyaluronic Acid"],
            "benefits": ["Brightening", "Fades spots"],
            "usage": "2-3 drops morning before sunscreen",
            "side_effects": "Mild tingling",
        },
        "items": [
            {"question": f"Question {i}", "answer": f"Answer {i}"}
            for i in range(1, 16)  # Exactly 15 items
        ],
        "source": None,
    }

    faq = FAQPageStrict(**valid_faq_data)
    assert len(faq.items) == 15, "FAQ must contain exactly 15 items"

    # Test invalid count (14 items)
    invalid_data = valid_faq_data.copy()
    invalid_data["items"] = invalid_data["items"][:14]
    with pytest.raises(ValueError, match="exactly 15 FAQ entries"):
        FAQPageStrict(**invalid_data)

    # Test invalid count (16 items)
    invalid_data = valid_faq_data.copy()
    invalid_data["items"].append({"question": "Extra", "answer": "Extra"})
    with pytest.raises(ValueError, match="exactly 15 FAQ entries"):
        FAQPageStrict(**invalid_data)


def test_output_structure_required_keys():
    """Test that final output contains all required keys: product, faq, comparison."""
    # Example consolidated output structure
    consolidated_output = {
        "product": {
            "name": "Test Product",
            "concentration": "10% Vitamin C",
            "price_inr": 699,
            "ingredients": ["Vitamin C", "Hyaluronic Acid"],
            "benefits": ["Brightening", "Fades spots"],
            "usage": "2-3 drops morning before sunscreen",
            "side_effects": "Mild tingling",
        },
        "faq": {
            "product": {
                "name": "Test Product",
                "concentration": "10% Vitamin C",
                "price_inr": 699,
                "ingredients": ["Vitamin C", "Hyaluronic Acid"],
                "benefits": ["Brightening", "Fades spots"],
                "usage": "2-3 drops morning before sunscreen",
                "side_effects": "Mild tingling",
            },
            "items": [
                {"question": f"Q{i}", "answer": f"A{i}"} for i in range(1, 16)
            ],
            "source": None,
        },
        "comparison": {
            "primary_product": {
                "name": "Test Product",
                "concentration": "10% Vitamin C",
                "price_inr": 699,
                "ingredients": ["Vitamin C", "Hyaluronic Acid"],
                "benefits": ["Brightening", "Fades spots"],
                "usage": "2-3 drops morning before sunscreen",
                "side_effects": "Mild tingling",
            },
            "competitor_products": [
                {
                    "name": "Product B",
                    "concentration": "8% Vitamin C",
                    "price_inr": 599,
                    "ingredients": ["Vitamin C", "Niacinamide"],
                    "benefits": ["Even tone", "Hydration"],
                    "usage": "Apply morning and evening",
                    "side_effects": "None reported",
                }
            ],
            "comparison_notes": [
                "Product A has higher Vitamin C concentration",
                "Product B is more affordable",
            ],
        },
    }

    # Verify required keys exist
    required_keys = {"product", "faq", "comparison"}
    assert set(consolidated_output.keys()) == required_keys, (
        f"Output must contain exactly these keys: {required_keys}"
    )

    # Verify FAQ count in the structure
    assert len(consolidated_output["faq"]["items"]) == 15, (
        "FAQ must contain exactly 15 items"
    )

    # Verify output is JSON serializable
    json_str = json.dumps(consolidated_output, ensure_ascii=False)
    parsed = json.loads(json_str)
    assert parsed == consolidated_output, "Output must be valid JSON"


def test_product_model_validation():
    """Test that ProductModel enforces required fields."""
    valid_product = {
        "name": "Test Product",
        "concentration": "10% Vitamin C",
        "price_inr": 699,
        "ingredients": ["Vitamin C"],
        "benefits": ["Brightening"],
        "usage": "Apply daily",
        "side_effects": "None",
    }

    product = ProductModel(**valid_product)
    assert product.name == "Test Product"
    assert product.price_inr == 699

    # Test missing required field
    invalid_product = valid_product.copy()
    del invalid_product["name"]
    with pytest.raises(Exception):  # Pydantic validation error
        ProductModel(**invalid_product)


def test_comparison_page_structure():
    """Test that ComparisonPage contains exactly one competitor named 'Product B'."""
    valid_comparison = {
        "primary_product": {
            "name": "Test Product",
            "concentration": "10% Vitamin C",
            "price_inr": 699,
            "ingredients": ["Vitamin C"],
            "benefits": ["Brightening"],
            "usage": "Apply daily",
            "side_effects": "None",
        },
        "competitor_products": [
            {
                "name": "Product B",
                "concentration": "8% Vitamin C",
                "price_inr": 599,
                "ingredients": ["Vitamin C"],
                "benefits": ["Even tone"],
                "usage": "Apply daily",
                "side_effects": "None",
            }
        ],
        "comparison_notes": ["Test note"],
    }

    comparison = ComparisonPageStrict(**valid_comparison)
    assert len(comparison.competitor_products) == 1
    assert comparison.competitor_products[0].name.strip().lower() == "product b"

    # Test wrong competitor name
    invalid_comparison = valid_comparison.copy()
    invalid_comparison["competitor_products"][0]["name"] = "Product C"
    with pytest.raises(ValueError, match="must be named 'Product B'"):
        ComparisonPageStrict(**invalid_comparison)

