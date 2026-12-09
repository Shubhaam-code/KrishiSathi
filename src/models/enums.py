"""Domain enumerations shared by ORM models and Pydantic schemas."""

from __future__ import annotations

from enum import Enum


class UserRole(str, Enum):
    """Supported account roles on KrishiSathi."""

    FARMER = "farmer"
    BUYER = "buyer"
    ADMIN = "admin"


class CropSeason(str, Enum):
    """Indian agricultural cropping seasons."""

    KHARIF = "kharif"
    RABI = "rabi"
    ZAID = "zaid"
    PERENNIAL = "perennial"


class RecommendationCategory(str, Enum):
    """Modules that generate farmer advisories."""

    DISEASE = "disease"
    YIELD = "yield"
    FERTILIZER = "fertilizer"
    IRRIGATION = "irrigation"
    MARKET = "market"
    PROFIT = "profit"


class ListingStatus(str, Enum):
    """Lifecycle states for group selling listings."""

    OPEN = "open"
    CLOSED = "closed"
    FULFILLED = "fulfilled"
    CANCELLED = "cancelled"
