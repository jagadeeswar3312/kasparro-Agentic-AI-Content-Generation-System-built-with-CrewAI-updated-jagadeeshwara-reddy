from crewai import Crew, Process

from .agents import build_all_agents
from .tasks import (
    build_comparison_task,
    build_data_extraction_task,
    build_faq_task,
)

__all__ = ["build_crew"]


def build_crew(input_text: str) -> Crew:
    """
    Assemble the CrewAI pipeline with ordered task dependencies:
    1) DataExtractor -> ProductModel
    2) SemanticResearcher -> FAQ (exactly 15 pairs), using product context
    3) ContentArchitect -> comparison page, using product context

    Args:
        input_text: Validated raw product text (must pass InputModel validation)
    """
    agents = build_all_agents()

    data_task = build_data_extraction_task(agents["data_extractor"], input_text)
    faq_task = build_faq_task(agents["semantic_researcher"])
    comparison_task = build_comparison_task(agents["content_architect"])

    # Enforce task-to-task data flow.
    faq_task.context = [data_task]
    comparison_task.context = [data_task]

    return Crew(
        agents=[
            agents["data_extractor"],
            agents["semantic_researcher"],
            agents["content_architect"],
        ],
        tasks=[data_task, faq_task, comparison_task],
        process=Process.sequential,
        verbose=True,
        cache=True,
    )
 

