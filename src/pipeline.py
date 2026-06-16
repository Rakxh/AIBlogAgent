import uuid
from src.graph import build_graph


def run_blog_pipeline(topic, max_revisions=2):
    graph = build_graph()
    initial_state = {
        "topic": topic,
        "outline": [],
        "draft": None,
        "review_feedback": None,
        "revision_count": 0,
        "max_revisions": max_revisions,
        "is_approved": False,
        "final_post": None,
    }
    config = {"configurable": {"thread_id": str(uuid.uuid4())}}
    return graph.invoke(initial_state, config=config)


if __name__ == "__main__":
    import sys

    topic = sys.argv[1] if len(sys.argv) > 1 else "The future of renewable energy"
    final_state = run_blog_pipeline(topic)
    print(final_state["final_post"])
