from crewai import Task
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

from src.state import BlogState
from src.agents import build_planner_agent, build_researcher_agent, build_writer_agent, build_critic_agent
from src.tools import search_web
from src.utils import parse_outline, parse_review, format_outline_for_prompt


def plan_node(state):
    agent = build_planner_agent()
    task = Task(
        description=(
            f"Create a blog outline for the topic: '{state['topic']}'. "
            "Return 4 to 6 sections. For each section give a heading and 2 to 4 key points. "
            "Respond ONLY as JSON: a list of objects with 'heading' and 'key_points'."
        ),
        expected_output="A JSON list of section objects with 'heading' and 'key_points'.",
        agent=agent,
    )
    result = agent.execute_task(task)
    return {"outline": parse_outline(result)}


def research_node(state):
    enriched_sections = []
    for section in state["outline"]:
        query = f"{state['topic']} {section['heading']}"
        results = search_web(query, max_results=4)
        notes = "\n".join(f"- {item['title']}: {item['content'][:300]}" for item in results)
        enriched_sections.append({**section, "research_notes": notes})
    return {"outline": enriched_sections}


def write_node(state):
    agent = build_writer_agent()
    outline_text = format_outline_for_prompt(state["outline"])
    feedback_text = state.get("review_feedback") or "None. This is the first draft."

    task = Task(
        description=(
            f"Write a complete, engaging blog post about '{state['topic']}' using this outline and "
            f"research notes:\n\n{outline_text}\n\n"
            f"Editor feedback from the previous draft, address it if present: {feedback_text}\n\n"
            "Write in Markdown with a title and section headings. Aim for 600 to 900 words."
        ),
        expected_output="A complete Markdown blog post.",
        agent=agent,
    )
    draft = str(agent.execute_task(task))
    return {"draft": draft, "revision_count": state["revision_count"] + 1}


def review_node(state):
    agent = build_critic_agent()
    task = Task(
        description=(
            f"Review this blog draft for the topic '{state['topic']}':\n\n{state['draft']}\n\n"
            "Check that it covers the outline, has a clear structure, and is free of major gaps. "
            'Respond ONLY as JSON: {"approved": true or false, "feedback": "specific notes for revision, or empty string if approved"}.'
        ),
        expected_output="A JSON object with 'approved' and 'feedback'.",
        agent=agent,
    )
    result = agent.execute_task(task)
    approved, feedback = parse_review(result)
    return {"is_approved": approved, "review_feedback": feedback}


def finalize_node(state):
    return {"final_post": state["draft"]}


def route_after_review(state):
    if state["is_approved"] or state["revision_count"] >= state["max_revisions"]:
        return "finalize"
    return "revise"


def build_graph():
    graph = StateGraph(BlogState)
    graph.add_node("plan", plan_node)
    graph.add_node("research", research_node)
    graph.add_node("write", write_node)
    graph.add_node("review", review_node)
    graph.add_node("finalize", finalize_node)

    graph.set_entry_point("plan")
    graph.add_edge("plan", "research")
    graph.add_edge("research", "write")
    graph.add_edge("write", "review")
    graph.add_conditional_edges(
        "review",
        route_after_review,
        {"revise": "write", "finalize": "finalize"},
    )
    graph.add_edge("finalize", END)

    checkpointer = MemorySaver()
    return graph.compile(checkpointer=checkpointer)
