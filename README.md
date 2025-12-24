# CrewAI Product Content Generation Pipeline

A professional, modular Python agentic system built with CrewAI for generating structured product content including FAQs and comparison pages using LLM-driven reasoning.

## Architecture

This project follows a strict modular architecture with all logic contained within the `src/` directory:

```
.
├── src/
│   ├── __init__.py
│   ├── agents.py          # CrewAI agent definitions (DataExtractor, SemanticResearcher, ContentArchitect)
│   ├── tasks.py           # Task definitions with Pydantic output schemas
│   ├── crew.py            # Crew orchestration and task dependencies
│   ├── models.py          # Pydantic schemas (InputModel, ProductModel, FAQPage, ComparisonPage)
│   ├── data.py            # Source of Truth product data
│   ├── utils.py           # Utility functions for output extraction and serialization
│   └── logging_config.py  # Logging configuration
├── tests/
│   ├── __init__.py
│   └── test_output_validation.py  # Pytest tests for output validation
├── logs/                  # Execution logs (created automatically)
├── main.py                # Entry point
├── requirements.txt       # Python dependencies
└── .env                   # Environment variables (OPENAI_API_KEY)
```

## Features

- **LLM-Driven Agents**: Three specialized CrewAI agents using ChatOpenAI for generative content
- **Strict Validation**: Pydantic models enforce exactly 15 FAQs and structured outputs
- **Input Validation**: Raw product data validated via InputModel before processing
- **Error Handling**: Comprehensive try-except blocks with detailed logging
- **Logging & Monitoring**: Execution logs saved to `logs/crew_execution.log` with timing metrics
- **Deterministic Outputs**: LLM temperature set to 0.1 for consistent results
- **Robustness**: Agent retry limits (max_retry_limit=3, max_iter=10) and Crew caching enabled

## Installation

1. **Create virtual environment:**
   ```bash
   python -m venv .venv
   ```

2. **Activate virtual environment:**
   - Windows (PowerShell): `.\.venv\Scripts\Activate.ps1`
   - Linux/Mac: `source .venv/bin/activate`

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment:**
   Create a `.env` file in the project root:
   ```
   OPENAI_API_KEY=your_openai_api_key_here
   ```

## Usage

Run the pipeline:
```bash
python main.py
```

The output will be printed as a single consolidated JSON object containing:
- `product`: Extracted product information
- `faq`: Exactly 15 FAQ question-answer pairs
- `comparison`: Comparison page with fictional "Product B"

## Agent Architecture

### 1. DataExtractor
- **Purpose**: Extract structured product data from raw text into ProductModel
- **Output**: Validated ProductModel instance

### 2. SemanticResearcher
- **Purpose**: Generate exactly 15 unique, categorized FAQ pairs using LLM reasoning
- **Output**: FAQPageStrict with exactly 15 FAQItem entries

### 3. ContentArchitect
- **Purpose**: Create comparison page against fictional "Product B" with realistic specs
- **Output**: ComparisonPageStrict with one competitor named "Product B"

## Testing

Run tests to verify output structure and FAQ count:
```bash
pytest tests/
```

Tests verify:
- Exactly 15 FAQs are generated
- All required output keys (product, faq, comparison) are present
- Pydantic schema validation passes
- Comparison page contains exactly one competitor named "Product B"

## Logging

Execution logs are automatically saved to `logs/crew_execution.log` with:
- Execution timestamps
- Task completion status
- Error details with stack traces
- Timing metrics (crew execution time, total pipeline duration)

## Configuration

### LLM Settings
- Model: `gpt-4o-mini`
- Temperature: `0.1` (deterministic outputs)
- Configured in `src/agents.py`

### Agent Settings
- `max_retry_limit`: 3
- `max_iter`: 10
- `verbose`: True

### Crew Settings
- `cache`: True
- `verbose`: True
- `process`: Sequential

## Requirements

- Python 3.8+
- crewai
- langchain-openai
- pydantic
- python-dotenv

See `requirements.txt` for complete dependency list.

## License

Internal project for Kasparro's AI Agentic System requirements.

