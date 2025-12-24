"""Main entry point for the CrewAI product content generation pipeline."""

import json
import sys
import time
from typing import Dict, Any

from dotenv import load_dotenv

from src.crew import build_crew
from src.data import SOURCE_PRODUCT_DATA
from src.logging_config import setup_logging
from src.models import InputModel
from src.utils import extract_crew_outputs


def main() -> Dict[str, Any]:
    """
    Execute the CrewAI pipeline with production-ready error handling and logging.

    Returns:
        Consolidated output dictionary with product, faq, and comparison data
    """
    # Setup logging
    logger = setup_logging()
    logger.info("=" * 80)
    logger.info("Starting CrewAI pipeline execution")
    logger.info("=" * 80)

    start_time = time.time()

    try:
        # Load environment variables
        load_dotenv()
        logger.info("Environment variables loaded")

        # Validate input data using Pydantic InputModel
        logger.info("Validating input product data...")
        input_model = InputModel(raw_text=SOURCE_PRODUCT_DATA)
        logger.info(f"Input validation passed: {len(input_model.raw_text)} characters")

        # Build and execute crew
        logger.info("Building CrewAI crew...")
        crew = build_crew(input_model.raw_text)
        logger.info("Crew built successfully")

        logger.info("Executing crew.kickoff()...")
        crew_start = time.time()
        crew.kickoff()
        crew_duration = time.time() - crew_start
        logger.info(f"Crew execution completed in {crew_duration:.2f} seconds")

        # Extract and validate outputs
        logger.info("Extracting and validating crew outputs...")
        consolidated = extract_crew_outputs(crew, logger)

        # Calculate total execution time
        total_duration = time.time() - start_time
        logger.info(f"Pipeline execution completed successfully in {total_duration:.2f} seconds")
        logger.info("=" * 80)

        return consolidated

    except ValueError as e:
        error_msg = f"Validation error: {str(e)}"
        logger.error(error_msg, exc_info=True)
        sys.exit(1)

    except Exception as e:
        error_msg = f"Unexpected error during crew execution: {str(e)}"
        logger.error(error_msg, exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    output = main()
    print(json.dumps(output, ensure_ascii=False, indent=2))
