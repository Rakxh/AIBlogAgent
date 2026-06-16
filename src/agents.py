from crewai import Agent, LLM


def get_llm(model="gpt-4o-mini", temperature=0.4):
    return LLM(model=model, temperature=temperature)


def build_planner_agent():
    return Agent(
        role="Content Planner",
        goal="Break down a blog topic into a clear, well-structured outline of sections with key points to cover",
        backstory="An experienced content strategist who plans articles that are comprehensive, logically ordered, and easy to follow.",
        llm=get_llm(temperature=0.3),
        verbose=False,
        allow_delegation=False,
    )


def build_researcher_agent():
    return Agent(
        role="Research Analyst",
        goal="Gather accurate, up-to-date information and supporting facts for each section of a blog outline",
        backstory="A meticulous researcher who synthesizes search results into concise, well-sourced notes.",
        llm=get_llm(temperature=0.2),
        verbose=False,
        allow_delegation=False,
    )


def build_writer_agent():
    return Agent(
        role="Blog Writer",
        goal="Write engaging, well-structured long-form blog content based on an outline and research notes",
        backstory="A skilled writer who turns outlines and research into polished, readable blog posts.",
        llm=get_llm(temperature=0.6),
        verbose=False,
        allow_delegation=False,
    )


def build_critic_agent():
    return Agent(
        role="Editorial Critic",
        goal="Review a blog draft for structure, completeness, and clarity, and provide specific actionable feedback",
        backstory="A detail-oriented editor who ensures every published post meets a high quality bar before release.",
        llm=get_llm(temperature=0.2),
        verbose=False,
        allow_delegation=False,
    )
