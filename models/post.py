"""
models/post.py
Definisi model data Post dan Comment
"""
from dataclasses import dataclass, field
from typing import Optional, List


@dataclass
class Comment:
    id: int
    post_id: int
    author: str
    body: str
    created_at: Optional[str] = None

    @classmethod
    def from_dict(cls, data: dict) -> "Comment":
        return cls(
            id=data.get("id", 0),
            post_id=data.get("post_id", 0),
            author=data.get("author", ""),
            body=data.get("body", ""),
            created_at=data.get("created_at"),
        )


@dataclass
class Post:
    id: int
    title: str
    body: str
    author: str
    slug: str
    status: str
    comments: List[Comment] = field(default_factory=list)
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

    @classmethod
    def from_dict(cls, data: dict) -> "Post":
        comments_data = data.get("comments", [])
        comments = [Comment.from_dict(c) for c in comments_data] if comments_data else []
        return cls(
            id=data.get("id", 0),
            title=data.get("title", ""),
            body=data.get("body", ""),
            author=data.get("author", ""),
            slug=data.get("slug", ""),
            status=data.get("status", "draft"),
            comments=comments,
            created_at=data.get("created_at"),
            updated_at=data.get("updated_at"),
        )

    def to_dict(self) -> dict:
        return {
            "title": self.title,
            "body": self.body,
            "author": self.author,
            "slug": self.slug,
            "status": self.status,
        }
