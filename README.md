# Chargeback Defender - AI-Powered Evidence Generator

A production-ready SaaS application that helps Shopify merchants automatically generate compelling evidence packages to win chargeback disputes.

## Features

- **AI-Powered Analysis**: Uses GPT-4 to analyze chargeback cases and predict win probability
- **Automated Evidence Generation**: Creates professional PDF evidence packages
- **Shopify Integration**: Connects directly to Shopify stores for order data
- **Stripe Subscriptions**: Built-in payment processing with webhook handling
- **Multi-Tenant Architecture**: Organizations with team member support
- **JWT Authentication**: Secure user authentication system

## Tech Stack

### Backend
- FastAPI (Python)
- PostgreSQL with SQLAlchemy ORM
- OpenAI GPT-4 for AI analysis
- ReportLab for PDF generation
- Stripe for payments
- JWT authentication

### Frontend
- Next.js 14 with TypeScript
- Tailwind CSS for styling
- Axios for API calls
- Lucide React icons

### Infrastructure
- Docker & Docker Compose
- Deployable to Railway (backend) + Vercel (frontend)

## Quick Start

### Prerequisites
- Docker & Docker Compose
- Node.js 18+ (for frontend development)
- Python 3.11+ (for backend development)

### Environment Setup

1. **Clone the repository**
```bash
cd chargeback-saas
```

2. **Set up environment variables**

Backend (.env file in backend/):
```bash
DATABASE_URL=postgresql://postgres:password@localhost:5432/chargeback_db
SECRET_KEY=your-secret-key-change-in-production
OPENAI_API_KEY=sk-your-openai-api-key
STRIPE_SECRET_KEY=sk_test_your_stripe_secret_key
STRIPE_WEBHOOK_SECRET=whsec_your_webhook_secret
FRONTEND_URL=http://localhost:3000
```

Frontend (.env.local file in frontend/):
```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
```

3. **Start with Docker Compose**
```bash
docker-compose up -d
```

This starts:
- PostgreSQL database on port 5432
- FastAPI backend on port 8000

4. **Start the frontend**
```bash
cd frontend
npm install
npm run dev
```

Frontend will be available at http://localhost:3000

## API Documentation

Once the backend is running, visit http://localhost:8000/docs for interactive API documentation.

### Key Endpoints

- `POST /auth/register` - Register new user
- `POST /auth/login` - Login and get JWT token
- `GET /organizations` - Get user's organizations
- `GET /chargebacks` - List chargebacks
- `POST /chargebacks` - Create chargeback manually
- `POST /evidence/{id}/generate` - Generate AI evidence package
- `GET /evidence/{id}/download` - Download evidence PDF

## Database Schema

The application uses the following main tables:
- Users
- Organizations
- Organization Members
- Shopify Stores
- Chargebacks
- Evidence Packages
- API Keys
- Audit Logs

See DB_SCHEMA.md for complete schema details.

## Deployment

### Backend (Railway)

1. Create a new PostgreSQL database on Railway
2. Deploy the backend folder
3. Set environment variables:
   - DATABASE_URL (from Railway PostgreSQL)
   - SECRET_KEY
   - OPENAI_API_KEY
   - STRIPE_SECRET_KEY
   - FRONTEND_URL

### Frontend (Vercel)

1. Import the frontend folder to Vercel
2. Set environment variable:
   - NEXT_PUBLIC_API_URL (your Railway backend URL)

## Pricing Model

Recommended pricing tiers:
- **Free**: 3 chargebacks/month
- **Pro ($199/mo)**: 25 chargebacks/month
- **Enterprise ($499/mo)**: Unlimited chargebacks

## Revenue Potential

With 50 Pro customers @ $199/mo = $9,950/mo
With 75 Pro customers @ $199/mo = $14,925/mo

Target: 50-100 paying customers within 6 months.

## Development

### Running Tests
```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test
```

### Code Structure

```
chargeback-saas/
├── backend/
│   ├── app/
│   │   ├── core/         # Core utilities (auth, database)
│   │   ├── models/       # SQLAlchemy models
│   │   ├── routes/       # API route handlers
│   │   ├── schemas/      # Pydantic schemas
│   │   └── services/     # Business logic (AI, PDF)
│   ├── config.py
│   ├── main.py
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── app/          # Next.js pages
│       ├── components/   # React components
│       └── lib/          # Utilities & API client
└── docker-compose.yml
```

## License

MIT License - See LICENSE file for details.

## Support

For questions or issues, please open an issue on GitHub.
