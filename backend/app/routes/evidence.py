from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from app.core.database import get_db
from app.core.auth import get_current_user
from app.models import User, OrganizationMember, Chargeback, EvidencePackage, ShopifyStore
from app.schemas import ChargebackResponse, EvidencePackageResponse
from app.services.ai_service import ai_service
from app.services.pdf_service import pdf_generator
import base64

router = APIRouter(prefix="/evidence", tags=["Evidence Generation"])


@router.post("/{chargeback_id}/generate")
def generate_evidence(
    chargeback_id: str,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate AI-powered evidence package for a chargeback"""
    
    # Get chargeback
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
    
    # Get order data from Shopify (simplified - in production would fetch from Shopify API)
    order_data = {
        "order_id": chargeback.order_id,
        "customer_email": "customer@example.com",
        "created_at": chargeback.created_at.isoformat() if chargeback.created_at else "N/A",
        "shipping_address": "123 Main St, City, State 12345",
        "ip_address": "192.168.1.1",
        "fulfillment_status": "fulfilled",
        "items": [{"name": "Product", "quantity": 1, "price": float(chargeback.amount)}]
    }
    
    # Analyze chargeback with AI
    analysis = ai_service.analyze_chargeback(order_data, chargeback.reason or "Unknown")
    
    # Generate evidence letter
    evidence_letter = ai_service.generate_evidence_letter(order_data, chargeback.reason or "Unknown", analysis)
    
    # Generate PDF
    pdf_bytes = pdf_generator.generate_evidence_package(
        chargeback_data={
            "chargeback_id": chargeback.chargeback_id,
            "order_id": chargeback.order_id,
            "amount": float(chargeback.amount),
            "currency": chargeback.currency,
            "reason": chargeback.reason
        },
        order_data=order_data,
        evidence_letter=evidence_letter,
        analysis=analysis
    )
    
    # Save evidence package to database
    evidence_package = EvidencePackage(
        chargeback_id=chargeback.id,
        package_type="full_evidence_package",
        content={
            "analysis": analysis,
            "evidence_letter": evidence_letter,
            "order_data": order_data
        }
    )
    db.add(evidence_package)
    
    # Update chargeback
    chargeback.evidence_generated = True
    chargeback.win_probability = analysis.get("win_probability", 0)
    chargeback.ai_analysis = analysis
    
    db.commit()
    db.refresh(chargeback)
    
    # In production, upload PDF to S3 and store URL
    # For now, return success
    return {
        "message": "Evidence package generated successfully",
        "chargeback_id": str(chargeback.id),
        "win_probability": analysis.get("win_probability", 0),
        "evidence_package_id": str(evidence_package.id)
    }


@router.get("/{chargeback_id}/download")
def download_evidence_pdf(
    chargeback_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Download the evidence PDF for a chargeback"""
    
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
    
    if not chargeback.evidence_generated:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Evidence not yet generated for this chargeback"
        )
    
    # Regenerate PDF (in production, would download from S3)
    order_data = {
        "order_id": chargeback.order_id,
        "customer_email": "customer@example.com",
        "created_at": chargeback.created_at.isoformat() if chargeback.created_at else "N/A",
        "shipping_address": "123 Main St, City, State 12345",
        "ip_address": "192.168.1.1",
        "fulfillment_status": "fulfilled"
    }
    
    analysis = chargeback.ai_analysis or {}
    evidence_letter = ai_service.generate_evidence_letter(
        order_data, 
        chargeback.reason or "Unknown", 
        analysis
    )
    
    pdf_bytes = pdf_generator.generate_evidence_package(
        chargeback_data={
            "chargeback_id": chargeback.chargeback_id,
            "order_id": chargeback.order_id,
            "amount": float(chargeback.amount),
            "currency": chargeback.currency,
            "reason": chargeback.reason
        },
        order_data=order_data,
        evidence_letter=evidence_letter,
        analysis=analysis
    )
    
    # Return as base64 encoded PDF
    pdf_base64 = base64.b64encode(pdf_bytes).decode('utf-8')
    
    return {
        "filename": f"evidence_{chargeback.chargeback_id}.pdf",
        "content_type": "application/pdf",
        "data": pdf_base64
    }
