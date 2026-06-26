from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import stripe
from config import settings
from app.core.database import get_db, Base, engine
from app.models import Organization
from app.routes import auth, organizations, chargebacks, evidence

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title="Chargeback Evidence Generator API",
    description="AI-powered chargeback evidence generation for Shopify merchants",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Stripe
if settings.STRIPE_SECRET_KEY:
    stripe.api_key = settings.STRIPE_SECRET_KEY

# Include routers
app.include_router(auth.router)
app.include_router(organizations.router)
app.include_router(chargebacks.router)
app.include_router(evidence.router)


@app.get("/")
def root():
    return {
        "message": "Chargeback Evidence Generator API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/webhooks/stripe")
async def stripe_webhook(request: Request, db: Session = Depends(get_db)):
    """Handle Stripe webhook events"""
    payload = await request.body()
    sig_header = request.headers.get("stripe-signature")
    
    if not settings.STRIPE_WEBHOOK_SECRET:
        raise HTTPException(
            status_code=500,
            detail="Stripe webhook secret not configured"
        )
    
    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail="Invalid payload")
    except stripe.error.SignatureVerificationError as e:
        raise HTTPException(status_code=400, detail="Invalid signature")
    
    # Handle the event
    event_type = event["type"]
    event_data = event["data"]["object"]
    
    if event_type == "customer.subscription.created":
        # Update organization subscription
        org = db.query(Organization).filter(
            Organization.stripe_customer_id == event_data["customer"]
        ).first()
        if org:
            org.subscription_status = "active"
            org.subscription_plan = "pro"
            org.stripe_subscription_id = event_data["id"]
            db.commit()
    
    elif event_type == "customer.subscription.deleted":
        # Downgrade organization
        org = db.query(Organization).filter(
            Organization.stripe_subscription_id == event_data["id"]
        ).first()
        if org:
            org.subscription_status = "cancelled"
            org.subscription_plan = "free"
            db.commit()
    
    elif event_type == "customer.subscription.updated":
        # Update subscription details
        org = db.query(Organization).filter(
            Organization.stripe_subscription_id == event_data["id"]
        ).first()
        if org:
            org.subscription_status = "active" if event_data["status"] == "active" else "past_due"
            db.commit()
    
    return {"received": True}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
