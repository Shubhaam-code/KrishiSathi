"""Validated API schemas for group selling."""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from src.models.enums import ListingStatus


class GroupCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    crop_name: str = Field(min_length=1, max_length=100)
    variety: Optional[str] = Field(default=None, max_length=100)
    contribution_quintals: float = Field(gt=0.0)
    target_price_per_quintal: float = Field(gt=0.0)
    min_contribution_quintals: float = Field(default=1.0, gt=0.0)
    state: str = Field(min_length=1, max_length=80)
    district: str = Field(min_length=1, max_length=80)
    expires_at: Optional[datetime] = None
    description: Optional[str] = Field(default=None, max_length=2000)

    @model_validator(mode="after")
    def initial_contribution_meets_minimum(self) -> "GroupCreate":
        if self.contribution_quintals < self.min_contribution_quintals:
            raise ValueError("creator contribution must meet the minimum contribution")
        return self


class GroupJoin(BaseModel):
    model_config = ConfigDict(extra="forbid")

    quantity_quintals: float = Field(gt=0.0)


class GroupUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    target_price_per_quintal: Optional[float] = Field(default=None, gt=0.0)
    min_contribution_quintals: Optional[float] = Field(default=None, gt=0.0)
    expires_at: Optional[datetime] = None
    description: Optional[str] = Field(default=None, max_length=2000)
    status: Optional[ListingStatus] = None

    @model_validator(mode="after")
    def require_change(self) -> "GroupUpdate":
        if not self.model_fields_set:
            raise ValueError("provide at least one field to update")
        return self


class GroupListingRead(BaseModel):
    id: int
    creator_id: int
    crop_name: str
    variety: Optional[str]
    quantity_quintals: float
    target_price_per_quintal: float
    min_contribution_quintals: float
    state: str
    district: str
    status: ListingStatus
    expires_at: Optional[datetime]
    description: Optional[str]
    member_count: int
    created_at: datetime
    updated_at: datetime


class GroupMemberRead(BaseModel):
    farmer_id: int
    farmer_name: str
    quantity_quintals: float
    joined_at: datetime


class GroupMessageCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    body: str = Field(min_length=1, max_length=2000)

    @field_validator("body", mode="before")
    @classmethod
    def trim_body(cls, value: object) -> object:
        return value.strip() if isinstance(value, str) else value


class GroupMessageRead(BaseModel):
    id: int
    listing_id: int
    sender_id: int
    sender_name: str
    body: str
    created_at: datetime


class GroupNotificationRead(BaseModel):
    id: int
    listing_id: int
    message: str
    is_read: bool
    created_at: datetime
