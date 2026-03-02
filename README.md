# Recruitment Backend API

A FastAPI-based REST API for managing recruitment, job postings, categories, and locations.

## Features

- User Management with JWT Authentication
- Role-based Access Control (RBAC)
- Job Postings Management
- Categories Management
- Locations Management
- Google OAuth Integration
- PostgreSQL Database
- SQLAlchemy ORM

## Prerequisites

- Python 3.9+
- PostgreSQL (or use SQLite for development)
- Node.js (optional, for frontend)

## Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd recruitment-backend
```

### 2. Create Virtual Environment

```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# Linux/Mac
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirement.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the root directory with the following variables:

```env
# Application
ENV=development
APP_NAME=Recruitment API
DEBUG=True
ACCESS_TOKEN_EXPIRE_DAYS=7

# CORS - Comma-separated list of allowed origins, or "*" for all
CORS_ORIGINS=*

# Database - PostgreSQL connection string
# Format: postgresql://username:password@host:port/database_name
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/recruitment_db

# JWT Secret Key - Generate a secure random key
JWT_SECRET=your-super-secret-jwt-key-change-this-in-production

# Internal API Key for admin operations
INTERNAL_API_KEY=your-internal-api-key

# Google OAuth Configuration (Optional - leave empty if not using Google OAuth)
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret
GOOGLE_REDIRECT_URI=http://localhost:8000/auth/google/callback
GOOGLE_AUTHORIZATION_URL=https://accounts.google.com/o/oauth2/auth
GOOGLE_TOKEN_URL=https://oauth2.googleapis.com/token
GOOGLE_JWKS_URL=https://www.googleapis.com/oauth2/v3/certs
GOOGLE_USERINFO_URL=https://www.googleapis.com/oauth2/v2/userinfo
GOOGLE_OAUTH_SESSION_EXPIRY_SECONDS=3600

# Frontend redirect URLs
FRONTEND_POST_LOGIN_REDIRECT_URL=http://localhost:3000/dashboard
GOOGLE_CALLBACK_URL=http://localhost:8000/auth/google/callback
AGENT_FRONTEND_CALLBACK_URL=http://localhost:3000/google/callback
ADMIN_FRONTEND_CALLBACK_URL=http://localhost:3001/google/callback
```

### 5. Database Setup

#### Option A: PostgreSQL (Recommended for Production)

1. Install PostgreSQL if not already installed
2. Create a new database:
   ```bash
   createdb recruitment_db
   ```
3. Update the `DATABASE_URL` in your `.env` file

#### Option B: SQLite (For Development Only)

Update your `.env` file to use SQLite:

```env
DATABASE_URL=sqlite:///./recruitment.db
```

### 6. Initialize Database

Run the database initialization script to create tables and seed initial data:

```bash
python init_db_data.py
```

This will:

- Create all database tables
- Insert initial roles (Admin, Agent, User)
- Insert initial categories
- Insert initial locations
- Create default admin user

### 7. Set User Passwords

After initialization, you can set passwords for users:

```bash
python set_passwords.py
```

## Running the Application

### Development Server

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at: http://localhost:8000

### API Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## Testing

Run the test suite:

```bash
pytest
```

Run tests with coverage:

```bash
pytest --cov=app tests/
```

## Project Structure

```
recruitment-backend/
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── endpoints/    # API route handlers
│   │       └── router.py    # Main router
│   ├── core/
│   │   ├── config.py        # Configuration settings
│   │   ├── database.py      # Database connection
│   │   └── security.py      # Security utilities
│   ├── modules/
│   │   ├── admin/           # Admin endpoints
│   │   ├── auth/            # Authentication
│   │   ├── categories/     # Categories management
│   │   ├── job_postings/    # Job postings
│   │   ├── locations/       # Locations management
│   │   ├── roles/           # Roles management
│   │   └── users/           # Users management
│   ├── tests/               # Test files
│   └── utils/              # Utility functions
├── db-scripts/             # Database scripts
├── .env                     # Environment variables (create this)
├── requirement.txt          # Python dependencies
└── README.md               # This file
```

## API Endpoints

### Authentication

- `POST /api/v1/auth/login` - User login
- `POST /api/v1/auth/register` - User registration
- `GET /api/v1/auth/google` - Google OAuth login
- `GET /api/v1/auth/google/callback` - Google OAuth callback
- `POST /api/v1/auth/refresh` - Refresh access token

### Users

- `GET /api/v1/users` - List all users
- `GET /api/v1/users/{id}` - Get user by ID
- `POST /api/v1/users` - Create user
- `PUT /api/v1/users/{id}` - Update user
- `DELETE /api/v1/users/{id}` - Delete user

### Roles

- `GET /api/v1/roles` - List all roles
- `GET /api/v1/roles/{id}` - Get role by ID
- `POST /api/v1/roles` - Create role
- `PUT /api/v1/roles/{id}` - Update role

### Job Postings

- `GET /api/v1/job-postings` - List all job postings
- `GET /api/v1/job-postings/{id}` - Get job posting by ID
- `POST /api/v1/job-postings` - Create job posting
- `PUT /api/v1/job-postings/{id}` - Update job posting
- `DELETE /api/v1/job-postings/{id}` - Delete job posting

### Categories

- `GET /api/v1/categories` - List all categories
- `GET /api/v1/categories/{id}` - Get category by ID
- `POST /api/v1/categories` - Create category
- `PUT /api/v1/categories/{id}` - Update category
- `DELETE /api/v1/categories/{id}` - Delete category

### Locations

- `GET /api/v1/locations` - List all locations
- `GET /api/v1/locations/{id}` - Get location by ID
- `POST /api/v1/locations` - Create location
- `PUT /api/v1/locations/{id}` - Update location
- `DELETE /api/v1/locations/{id}` - Delete location

### Admin

- `GET /api/v1/admin/users` - List all users (admin)
- `POST /api/v1/admin/create-user` - Create user (admin)
- `PUT /api/v1/admin/update-user/{id}` - Update user (admin)
- `DELETE /api/v1/admin/delete-user/{id}` - Delete user (admin)
- `GET /api/v1/admin/stats` - Get statistics (admin)

## Default Users

After running `init_db_data.py`, the following default users are created:

| Role  | Email             | Password |
| ----- | ----------------- | -------- |
| Admin | admin@example.com | admin123 |
| Agent | agent@example.com | agent123 |
| User  | user@example.com  | user123  |

**Note**: Change these passwords immediately in production!

## License

MIT License
