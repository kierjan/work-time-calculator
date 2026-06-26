from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from app.core.database import get_db
from app.core.auth import get_current_user
from app.models import User, OrganizationMember, ShopifyStore, Chargeback, EvidencePackage
from app.schemas import ChargebackCreate, ChargebackResponse, ChargebackUpdate, EvidencePackageResponse

router = APIRouter(prefix="/chargebacks", tags=["Chargebacks"])


@router.get("", response_model=List[ChargebackResponse])
def get_chargebacks(
    org_id: str = None,
    status_filter: str = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get chargebacks for user's organizations"""
    # Get user's organization IDs
    memberships = db.query(OrganizationMember).filter(
        OrganizationMember.user_id == current_user.id
    ).all()
    org_ids = [m.organization_id for m in memberships]
    
    query = db.query(Chargeback).filter(Chargeback.organization_id.in_(org_ids))
    
    if org_id:
        query = query.filter(Chargeback.organization_id == org_id)
    
    if status_filter:
        query = query.filter(Chargeback.status == status_filter)
    
    return query.order_by(Chargeback.created_at.desc()).all()


@router.post("", response_model=ChargebackResponse)
def create_chargeback(
    chargeback_data: ChargebackCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Manually create a chargeback record"""
    # Verify store belongs to user's organization
    store = db.query(ShopifyStore).filter(
        ShopifyStore.id == chargeback_data.shopify_store_id
    ).first()
    
    if not store:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Shopify store not found"
        )
    
    # Check access
    membership = db.query(OrganizationMember).filter(
        OrganizationMember.organization_id == store.organization_id,
        OrganizationMember.user_id == current_user.id
    ).first()
    
    if not membership:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have access to this organization"
        )
    
    chargeback = Chargeback(
        organization_id=store.organization_id,
        shopify_store_id=chargeback_data.shopify_store_id,
        chargeback_id=chargeback_data.chargeback_id,
        order_id=chargeback_data.order_id,
        amount=chargeback_data.amount,
        currency=chargeback_data.currency,
        reason=chargeback_data.reason
    )
    db.add(chargeback)
    db.commit()
    db.refresh(chargeback)
    
    return chargeback


@router.get("/{chargeback_id}", response_model=ChargebackResponse)
def get_chargeback(
    chargeback_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific chargeback"""
    chargeback = db.query(Chargeback).filter(Chargeback.id == chargeback_id).first()
    
    if not chargeback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chargeback not found"
        )
    
    # Check access
    membership = db.query(OrganizationMember).filter(
        OrganizationMember.organization_id == chargeback.organization_id,
        OrganizationMember.user_id == current_user.id
    ).first()
    
    if not membership:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have access to this chargeback"
        )
    
    return chargeback


@router.put("/{chargeback_id}", response_model=ChargebackResponse)
def update_chargeback(
    chargeback_id: str,
    chargeback_data: ChargebackUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update a chargeback"""
    chargeback = db.query(Chargeback).filter(Chargeback.id == chargeback_id).first()
    
    if not chargeback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chargeback not found"
        )
    
    # Check access
    membership = db.query(OrganizationMember).filter(
        OrganizationMember.organization_id == chargeback.organization_id,
        OrganizationMember.user_id == current_user.id
    ).first()
    
    if not membership:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have access to this chargeback"
        )
    
    # Update fields
    update_data = chargeback_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(chargeback, field, value)
    
    db.commit()
    db.refresh(chargeback)
    
    return chargeback


@router.delete("/{chargeback_id}")
def delete_chargeback(
    chargeback_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a chargeback"""
    chargeback = db.query(Chargeback).filter(Chargeback.id == chargeback_id).first()
    
    if not chargeback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chargeback not found"
        )
    
    # Check access
    membership = db.query(OrganizationMember).filter(
        OrganizationMember.organization_id == chargeback.organization_id,
        OrganizationMember.user_id == current_user.id
    ).first()
    
    if not membership:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have access to this chargeback"
        )
    
    db.delete(chargeback)
    db.commit()
    
    return {"message": "Chargeback deleted successfully"}


@router.get("/{chargeback_id}/evidence", response_model=List[EvidencePackageResponse])
def get_evidence_packages(
    chargeback_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get evidence packages for a chargeback"""
    chargeback = db.query(Chargeback).filter(Chargeback.id == chargeback_id).first()
    
    if not chargeback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chargeback not found"
        )
    
    # Check access
    membership = db.query(OrganizationMember).filter(
        OrganizationMember.organization_id == chargeback.organization_id,
        OrganizationMember.user_id == current_user.id
    ).first()
    
    if not membership:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have access to this chargeback"
        )
    
    return chargeback.evidence_packages
