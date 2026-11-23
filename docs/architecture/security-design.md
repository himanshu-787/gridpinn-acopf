# Security Design & Threat Model

## 1. Authentication & Session Management
- **Token Mechanism:** Stateless JSON Web Tokens (JWT) signed with HMAC-SHA256 (`HS256`).
- **Token Expiry:** Access tokens expire after 60 minutes (`ACCESS_TOKEN_EXPIRE_MINUTES=60`).
- **Password Protection:** User passwords are never stored in plaintext; salted and hashed via `bcrypt` with a minimum cost factor of 12.

## 2. API Authorization & Roles
- **Role-Based Access Control (RBAC):**
  - `operator`: Can submit load scenarios, run predictions, and view history.
  - `researcher`: Can trigger intensive AC/DC/SOCP solver benchmarks and download datasets.
  - `admin`: Can manage user accounts and system configuration.

## 3. Input Sanitization & Validation
- **Pydantic Model Constraints:** All incoming request payloads are strictly parsed and validated against schema models before execution.
- **Physical Bounds Clamping:** Negative load values or extreme scalings ($s > 3.0$) are rejected with HTTP 422 Unprocessable Entity to protect against computational denial of service.

## 4. Secret Management & Transport Security
- **Strict HTTPS:** All public production endpoints enforce TLS 1.3 encryption.
- **Zero Committed Secrets:** Secret keys, DB passwords, and tokens are stored exclusively in environment variables and injected at container runtime.
- **CORS Hardening:** Cross-Origin Resource Sharing is restricted to authorized client domains.
