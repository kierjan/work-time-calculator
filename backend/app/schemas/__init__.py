from pydantic import BaseModel, EmailStr, Optional
from typing import Optional
from datetime import datetime
from uuid import UUID


# User schemas
class UserBase(BaseModel):
    email: EmailStr
    full_name: Optional[str] = None


class UserCreate(UserBase):
    password: str


class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    password: Optional[str] = None


class UserResponse(UserBase):
    id: UUID
    created_at: datetime

    class Config:
        from_attributes = True


# Auth schemas
class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    user_id: Optional[str] = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


# Organization schemas
class OrganizationBase(BaseModel):
    name: str


class OrganizationCreate(OrganizationBase):
    pass


class OrganizationResponse(OrganizationBase):
    id: UUID
    owner_id: UUID
    subscription_status: str
    subscription_plan: str
    created_at: datetime

    class Config:
        from_attributes = True


# Shopify Store schemas
class ShopifyStoreBase(BaseModel):
    shop_domain: str


class ShopifyStoreCreate(ShopifyStoreBase):
    access_token: str


class ShopifyStoreResponse(ShopifyStoreBase):
    id: UUID
    organization_id: UUID
    is_active: bool
    last_synced_at: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True


# Chargeback schemas
class ChargebackBase(BaseModel):
    order_id: str
    amount: float
    currency: str = "USD"
    reason: Optional[str] = None


class ChargebackCreate(ChargebackBase):
    chargeback_id: str
    shopify_store_id: UUID


class ChargebackUpdate(BaseModel):
    status: Optional[str] = None
    evidence_generated: Optional[bool] = None
    win_probability: Optional[float] = None
    ai_analysis: Optional[dict] = None


class ChargebackResponse(ChargebackBase):
    id: UUID
    chargeback_id: str
    organization_id: UUID
    shopify_store_id: Optional[UUID]
    status: str
    due_date: Optional[datetime]
    evidence_generated: bool
    evidence_pdf_url: Optional[str]
    win_probability: Optional[float]
    ai_analysis: Optional[dict]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Evidence Package schemas
class EvidencePackageBase(BaseModel):
    package_type: str
    content: dict


class EvidencePackageResponse(EvidencePackageBase):
    id: UUID
    chargeback_id: UUID
    pdf_url: Optional[str]
    generated_at: datetime

    class Config:
        from_attributes = True


# Stripe schemas
class StripeWebhookEvent(BaseModel):
    id: str
    type: str
    data: dict


class SubscriptionResponse(BaseModel):
    status: str
    plan: str
    current_period_end: Optional[datetime]
