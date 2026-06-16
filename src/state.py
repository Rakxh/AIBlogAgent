from typing import TypedDict, List, Optional


class Section(TypedDict):
    heading: str
    key_points: List[str]
    research_notes: Optional[str]


class BlogState(TypedDict):
    topic: str
    outline: List[Section]
    draft: Optional[str]
    review_feedback: Optional[str]
    revision_count: int
    max_revisions: int
    is_approved: bool
    final_post: Optional[str]
