from src.graph import route_after_review, build_graph


def make_state(is_approved, revision_count, max_revisions=2):
    return {
        "topic": "test",
        "outline": [],
        "draft": "draft text",
        "review_feedback": None,
        "revision_count": revision_count,
        "max_revisions": max_revisions,
        "is_approved": is_approved,
        "final_post": None,
    }


def test_route_after_review_approved_finalizes():
    state = make_state(is_approved=True, revision_count=1)
    assert route_after_review(state) == "finalize"


def test_route_after_review_not_approved_revises():
    state = make_state(is_approved=False, revision_count=1)
    assert route_after_review(state) == "revise"


def test_route_after_review_hits_max_revisions():
    state = make_state(is_approved=False, revision_count=2, max_revisions=2)
    assert route_after_review(state) == "finalize"


def test_build_graph_compiles_with_expected_nodes():
    compiled = build_graph()
    node_names = set(compiled.get_graph().nodes.keys())
    assert {"plan", "research", "write", "review", "finalize"}.issubset(node_names)
