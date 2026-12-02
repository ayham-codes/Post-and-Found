"""Pydantic request models (validation is part of the security boundary)."""
from __future__ import annotations

from datetime import date
from typing import Literal, Optional

from pydantic import BaseModel, EmailStr, Field

PostType = Literal["Photo", "Video", "Link", "Status"]
Objective = Literal["promotion", "product", "awareness"]
Platform = Literal["facebook", "instagram", "x", "linkedin", "tiktok"]


class RegisterIn(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=80)
    password: str = Field(min_length=8, max_length=128)


class LoginIn(BaseModel):
    email: EmailStr
    password: str


class BrandIn(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    industry: str = Field(min_length=2, max_length=60)
    description: str = Field(min_length=10, max_length=1000)
    target_audience: str = Field(min_length=3, max_length=300)
    tone: str = Field(min_length=3, max_length=120)
    languages: str = Field(default="ar,en", pattern=r"^(ar|en)(,(ar|en))?$")
    location: str = Field(default="Egypt", max_length=80)
    monthly_budget_egp: float = Field(default=0, ge=0, le=10_000_000)


class GenerateIn(BaseModel):
    brand_id: int
    platform: Platform = "facebook"
    post_type: PostType = "Photo"
    objective: Objective = "product"
    topic: str = Field(min_length=3, max_length=300)
    topic_ar: Optional[str] = Field(default=None, max_length=300)
    extra: Optional[str] = Field(default=None, max_length=300)


class ContentPatch(BaseModel):
    caption_en: Optional[str] = Field(default=None, max_length=5000)
    caption_ar: Optional[str] = Field(default=None, max_length=5000)
    hashtags: Optional[list[str]] = None
    status: Optional[Literal["draft", "approved", "scheduled", "published", "rejected"]] = None
    scheduled_at: Optional[str] = None
    paid: Optional[bool] = None


class PredictIn(BaseModel):
    post_type: PostType
    objective: Objective
    month: int = Field(ge=1, le=12)
    weekday: int = Field(ge=1, le=7, description="1=Sunday ... 7=Saturday")
    hour: int = Field(ge=0, le=23)
    paid: bool = False


class SlotsIn(BaseModel):
    post_type: PostType
    objective: Objective
    month: int = Field(ge=1, le=12)
    paid: bool = False
    top_k: int = Field(default=3, ge=1, le=7)


class CampaignIn(BaseModel):
    brand_id: int
    name: str = Field(min_length=3, max_length=100)
    objective: Objective
    start_date: date
    weeks: int = Field(ge=1, le=8)
    posts_per_week: int = Field(ge=1, le=7)
    budget_egp: float = Field(default=0, ge=0, le=10_000_000)
    focus: str = Field(min_length=3, max_length=150, description="Product/service the campaign focuses on")
    platform: Platform = "facebook"


class PerformanceIn(BaseModel):
    reach: int = Field(ge=0)
    likes: int = Field(ge=0)
    comments: int = Field(ge=0)
    shares: int = Field(ge=0)


class UserPatch(BaseModel):
    is_active: bool
