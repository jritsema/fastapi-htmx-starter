import logging
import os
from fastapi import FastAPI, Request, Depends, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from authlib.integrations.starlette_client import OAuth
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

app = FastAPI(title="FastAPI HTMX Starter")
templates = Jinja2Templates(directory="templates")

# Rate limiting
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Add security headers to all responses"""

    async def dispatch(self, request, call_next):
        response = await call_next(request)

        # Security headers
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"

        # Only add HSTS in production with HTTPS
        if os.getenv("ENVIRONMENT") == "production":
            response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"

        return response


# Add security middleware
app.add_middleware(SecurityHeadersMiddleware)

# Add session middleware - REQUIRED for OAuth flow
app.add_middleware(
    SessionMiddleware,
    secret_key=os.getenv("SECRET_KEY", "your-secret-key-change-in-production"),
    max_age=86400,  # 24 hours
    same_site="lax",
    # HTTPS in production
    https_only=os.getenv("ENVIRONMENT", "development") == "production"
)

# Cognito configuration
COGNITO_REGION = os.getenv("COGNITO_REGION", "us-east-1")
COGNITO_USER_POOL_ID = os.getenv("COGNITO_USER_POOL_ID")
COGNITO_CLIENT_ID = os.getenv("COGNITO_CLIENT_ID")
COGNITO_DOMAIN = os.getenv("COGNITO_DOMAIN")

# Initialize OAuth
oauth = OAuth()

# Register Cognito OAuth provider
if all([COGNITO_REGION, COGNITO_USER_POOL_ID, COGNITO_CLIENT_ID, COGNITO_DOMAIN]):
    oauth.register(
        name='cognito',
        client_id=COGNITO_CLIENT_ID,
        client_secret=None,  # Public client doesn't need secret
        # Use direct endpoints instead of discovery
        authorize_url=f"https://{COGNITO_DOMAIN}.auth.{COGNITO_REGION}.amazoncognito.com/oauth2/authorize",
        access_token_url=f"https://{COGNITO_DOMAIN}.auth.{COGNITO_REGION}.amazoncognito.com/oauth2/token",
        jwks_uri=f"https://cognito-idp.{COGNITO_REGION}.amazonaws.com/{COGNITO_USER_POOL_ID}/.well-known/jwks.json",
        client_kwargs={
            'scope': 'openid email profile'
        }
    )


async def get_current_user(request: Request):
    """Get current user from session"""
    return request.session.get("user")


async def require_auth(request: Request):
    """Dependency to require authentication"""
    user = await get_current_user(request)
    if not user:
        # Redirect to login
        login_url = str(request.url_for("login"))
        return RedirectResponse(url=login_url, status_code=302)
    return user


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """Home page"""
    user = await get_current_user(request)

    # Always show login URL if not authenticated
    login_url = None
    if not user:
        login_url = str(request.url_for("login"))

    context = {
        "request": request,
        "message": "Hello World from the server",
        "user": user,
        "login_url": login_url,
        "logout_url": str(request.url_for("logout")) if user else None,
        "cognito_configured": bool(hasattr(oauth, 'cognito') and oauth.cognito)
    }
    return templates.TemplateResponse("index.html", context)


@app.get("/login")
@limiter.limit("10/minute")  # Rate limit login attempts
async def login(request: Request):
    """Initiate OAuth login with Cognito"""
    if not oauth.cognito:
        # Show helpful error page instead of 500 error
        context = {
            "request": request,
            "error": "Cognito not configured",
            "message": "Please set COGNITO_REGION, COGNITO_USER_POOL_ID, COGNITO_CLIENT_ID, and COGNITO_DOMAIN environment variables.",
            "terraform_help": True
        }
        return templates.TemplateResponse("error.html", context)

    try:
        # Construct proper callback URL based on environment
        if os.getenv("ENVIRONMENT") == "production":
            # Use the base URL from the request but ensure HTTPS
            base_url = str(request.base_url).replace("http://", "https://")
            redirect_uri = f"{base_url.rstrip('/')}/auth/callback"
        else:
            redirect_uri = request.url_for('auth_callback')

        return await oauth.cognito.authorize_redirect(request, redirect_uri)
    except Exception as e:
        logging.error(f"OAuth login error: {e}")
        context = {
            "request": request,
            "error": "Cognito configuration error",
            "message": f"Unable to connect to Cognito. Please check your User Pool configuration. Error: {str(e)}",
            "terraform_help": True
        }
        return templates.TemplateResponse("error.html", context)


@app.get("/auth/callback")
@limiter.limit("20/minute")  # Rate limit callback attempts
async def auth_callback(request: Request):
    """Handle OAuth callback from Cognito"""
    if not oauth.cognito:
        raise HTTPException(status_code=500, detail="Cognito not configured")

    try:
        token = await oauth.cognito.authorize_access_token(request)
        user_info = token.get('userinfo')

        if user_info:
            # Validate required user info
            email = user_info.get('email')
            sub = user_info.get('sub')

            if not email or not sub:
                logging.error("Missing required user info from Cognito")
                raise HTTPException(
                    status_code=400, detail="Invalid user information")

            # Store user info in session (only essential data)
            request.session['user'] = {
                'email': email,
                'name': user_info.get('name', email),
                'sub': sub,
            }
            logging.info(f"User logged in: {email}")

        return RedirectResponse(url="/", status_code=302)

    except Exception as e:
        logging.error(f"OAuth callback error: {e}")
        raise HTTPException(status_code=400, detail="Authentication failed")


@app.get("/logout")
async def logout(request: Request):
    """Logout user"""
    # Clear session
    request.session.clear()

    # Optionally redirect to Cognito logout
    if COGNITO_DOMAIN and COGNITO_CLIENT_ID:
        logout_url = f"https://{COGNITO_DOMAIN}.auth.{COGNITO_REGION}.amazoncognito.com/logout"

        # Construct proper base URL based on environment
        if os.getenv("ENVIRONMENT") == "production":
            # Use the base URL from the request but ensure HTTPS
            base_url = str(request.base_url).replace("http://", "https://")
        else:
            base_url = str(request.base_url)

        logout_params = f"?client_id={COGNITO_CLIENT_ID}&logout_uri={base_url}"
        return RedirectResponse(url=logout_url + logout_params, status_code=302)

    return RedirectResponse(url="/", status_code=302)


@app.get("/protected", response_class=HTMLResponse)
async def protected(request: Request):
    """Protected page that requires authentication"""
    user = await get_current_user(request)
    if not user:
        return RedirectResponse(url="/login", status_code=302)

    context = {
        "request": request,
        "message": f"Hello {user.get('name', 'User')}! This is a protected page.",
        "user": user,
        "logout_url": str(request.url_for("logout"))
    }
    return templates.TemplateResponse("index.html", context)


@app.get("/update", response_class=HTMLResponse)
async def update(request: Request):
    """HTMX update endpoint"""
    user = await get_current_user(request)
    context = {
        "request": request,
        "message": "Updated message from the server",
        "user": user
    }
    return templates.TemplateResponse("message.html", context)


class NoHealthCheckFilter(logging.Filter):
    """Disable health check logging"""

    def filter(self, record):
        return "GET /health" not in record.getMessage()


logging.getLogger("uvicorn.access").addFilter(NoHealthCheckFilter())


@app.get("/health")
async def health():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", "8080"))
    uvicorn.run(app, host="0.0.0.0", port=port)
