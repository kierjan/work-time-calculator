from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.core.auth import get_current_user
from app.models import User, Organization, OrganizationMember, ShopifyStore, Chargeback
from app.schemas import OrganizationCreate, OrganizationResponse, ShopifyStoreCreate, ShopifyStoreResponse

router = APIRouter(prefix="/organizations", tags=["Organizations"])


@router.get("", response_model=List[OrganizationResponse])
def get_user_organizations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all organizations the user belongs to"""
    memberships = db.query(OrganizationMember).filter(
        OrganizationMember.user_id == current_user.id
    ).all()
    
    org_ids = [m.organization_id for m in memberships]
    organizations = db.query(Organization).filter(Organization.id.in_(org_ids)).all()
    
    return organizations


@router.post("", response_model=OrganizationResponse)
def create_organization(
    org_data: OrganizationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new organization"""
    org = Organization(
        name=org_data.name,
        owner_id=current_user.id
    )
    db.add(org)
    db.commit()
    db.refresh(org)
    
    # Add user as owner
    member = OrganizationMember(
        organization_id=org.id,
        user_id=current_user.id,
        role="owner"
    )
    db.add(member)
    db.commit()
    
    return org


@router.get("/{org_id}", response_model=OrganizationResponse)
def get_organization(
    org_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific organization"""
    # Check if user has access
    membership = db.query(OrganizationMember).filter(
        OrganizationMember.organization_id == org_id,
        OrganizationMember.user_id == current_user.id
    ).first()
    
    if not membership:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have access to this organization"
        )
    
    org = db.query(Organization).filter(Organization.id == org_id).first()
    return org


@router.get("/{org_id}/stores", response_model=List[ShopifyStoreResponse])
def get_organization_stores(
    org_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all Shopify stores for an organization"""
    # Check if user has access
    membership = db.query(OrganizationMember).filter(
        OrganizationMember.organization_id == org_id,
        OrganizationMember.user_id == current_user.id
    ).first()
    
    if not membership:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have access to this organization"
        )
    
    stores = db.query(ShopifyStore).filter(
        ShopifyStore.organization_id == org_id
    ).all()
    
    return stores
