# Sentinel Bank

### Defensive API Security Research Lab

**A practical cybersecurity laboratory focused on API authentication, authorization, security event logging, and automated security testing — built as a foundation for future AI-assisted security monitoring.**

![Python](https://img.shields.io/badge/Python-3.14-blue?logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-API-009688?logo=fastapi)
![JWT](https://img.shields.io/badge/Auth-JWT-orange)
![Tests](https://img.shields.io/badge/Security_Tests-9_Passing-brightgreen)
![Status](https://img.shields.io/badge/Status-Active_Development-blue)

---

## Overview

**Sentinel Bank** is an educational API security research project built with Python and FastAPI.

The project simulates a simplified banking API to explore common security challenges in backend systems, including authentication, authorization, access control, and security event monitoring.

Its primary goal is to provide a practical environment for studying how security controls work, how vulnerabilities can be tested, and how suspicious activity can be identified through application-level events.

Sentinel Bank is also the initial foundation for a broader research direction: **Sentinel AI** — an AI-assisted security monitoring and analysis system.

> The core principle: facts → evidence → analysis → conclusions → defense.

## Project Mission

The project follows three complementary objectives:

1. **Understand** — study API security mechanisms through practical implementation.
2. **Verify** — validate security controls with automated tests and observable evidence.
3. **Improve** — progressively develop monitoring and analysis capabilities.

Rather than treating security as a collection of theoretical recommendations, Sentinel Bank approaches it as an engineering discipline that can be implemented, tested, and evaluated.

## Current Capabilities

### 1. JWT Authentication

The API uses JSON Web Tokens (JWT) to authenticate users.

Implemented mechanisms:

- User authentication through a login endpoint.
- JWT creation using the HS256 signing algorithm.
- Token expiration configured for 30 minutes.
- Token signature and expiration validation.
- Authentication dependency protecting private endpoints.
- Rejection of invalid and expired tokens.

The JWT signing secret is loaded from the `JWT_SECRET_KEY` environment variable. The application refuses to start when the secret is missing.

### 2. Object-Level Authorization

Sentinel Bank implements ownership checks for account access.

An authenticated user can access their own account but cannot access another user's account by changing the account identifier in the request.

This demonstrates protection against a common API security issue:

**Broken Object Level Authorization (BOLA), also commonly associated with IDOR vulnerabilities.**

The API verifies account ownership before returning account information.

### 3. Security Event Logging

The application uses Python's standard logging module with a dedicated `sentinel.security` logger.

Currently recorded security events include:

| Event | Description |
|---|---|
| `login_success` | Successful user authentication |
| `login_failed` | Failed login attempt |
| `token_invalid` | Invalid JWT presented for authentication |
| `token_expired` | Expired JWT presented for authentication |
| `token_user_not_found` | Token subject does not correspond to a known user |
| `account_access_success` | Authorized account access |
| `account_access_denied` | Access denied because the account belongs to another user |
| `account_not_found` | Requested account does not exist |

**Current logging scope:** security events are written to the application console through Python logging. Persistent storage, structured JSON logging, event correlation, and automated anomaly detection have not yet been implemented.

**Authentication logging limitation:** requests rejected by the HTTPBearer security layer before the application's authentication dependency executes — for example, requests with missing credentials — may not generate a custom `sentinel.security` event yet.

### 4. Automated Security Testing

The project includes an automated test suite built with `pytest` and FastAPI's test client.

The current suite contains nine tests covering authentication, authorization, and invalid access scenarios.

| Test | Expected result |
|---|---|
| Request without an authentication token | `401 Unauthorized` |
| User accesses their own account | `200 OK` |
| User attempts to access another user's account | `404 Not Found` |
| Invalid JWT is rejected | `401 Unauthorized` |
| Expired JWT is rejected | `401 Unauthorized` |
| Login with an incorrect password | `401 Unauthorized` |
| Login with an unknown username | `401 Unauthorized` |
| Second user accesses their own account | `200 OK` |
| Second user attempts to access the first user's account | `404 Not Found` |

**Latest verified result: 9 tests passed.**

Automated tests provide repeatable evidence that the implemented security controls behave as expected.

---

## Architecture

The current application follows a simple request-processing model:

```mermaid
flowchart TD
    A["Client"] --> B["FastAPI Application"]
    B --> C["Authentication Endpoint"]
    C --> D["JWT Generation"]
    D --> E["Protected API Endpoint"]
    E --> F["JWT Validation"]
    F --> G["User Identification"]
    G --> H["Account Ownership Check"]
    H --> I["Access Decision"]
    I --> J["API Response"]
    B --> K["Security Event Logger"]
    C --> K
    F --> K
    H --> K
    K --> L["Console Output"]
```

### Security Workflow

A typical protected account request follows this sequence:

1. The client submits an HTTP request containing a JWT.
2. FastAPI processes the authentication dependency.
3. The application validates the token.
4. The authenticated user is identified.
5. The application retrieves the requested account.
6. Account ownership is checked.
7. Access is granted or denied.
8. Relevant application-level security events are logged.

This workflow separates authentication from authorization — two different security responsibilities that must both be enforced.

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| FastAPI | API framework |
| PyJWT | JWT generation and validation |
| Pydantic | Data validation and models |
| Uvicorn | ASGI application server |
| Pytest | Automated testing |
| HTTPX | HTTP client used by the test environment |
| Git | Version control |

---

## Project Structure

```text
SentinelBank/
│
├── main.py
│
├── tests/
│   └── test_security.py
│
├── .gitignore
│
└── README.md
```

The project currently uses in-memory demonstration data. Database integration and a more modular application structure are planned for future development.

---

## Getting Started

### Prerequisites

- Python 3.14.3 (the version used for current verification)
- pip
- Git

Other compatible Python versions may require separate verification.

### 1. Clone the repository

```powershell
git clone https://github.com/pahamatkov-code/SentinelBank.git
cd SentinelBank
```

### 2. Create a virtual environment

```powershell
python -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install fastapi uvicorn PyJWT pydantic pytest httpx
```

### 4. Configure the JWT secret

Generate a random secret for the current PowerShell session:

```powershell
$env:JWT_SECRET_KEY = python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Verify that the variable is set without displaying its value:

```powershell
if ($env:JWT_SECRET_KEY) {
    "JWT secret is set"
} else {
    "JWT secret is missing"
}
```

The secret must be configured again in a new terminal session.

**Never commit secrets, tokens, or credentials to the repository.**

### 5. Start the application

```powershell
python -m uvicorn main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

### 6. Open API documentation

FastAPI automatically generates interactive API documentation.

- Swagger UI: http://127.0.0.1:8000/docs
- OpenAPI schema: http://127.0.0.1:8000/openapi.json

Use Swagger UI to authenticate, obtain a JWT, and test protected endpoints.

---

## Running Security Tests

Run the complete test suite:

```powershell
python -m pytest -v
```

To display application logs while tests are running:

```powershell
python -m pytest -v -o log_cli=true --log-cli-level=INFO
```

The test suite verifies the current authentication and authorization behavior.

A passing test suite demonstrates that the tested scenarios behave as expected; it does not prove that the application is free from all vulnerabilities.

---

## Demo Environment

Sentinel Bank currently uses two demonstration users stored in application memory.

| Username | Password | Account ID |
|---|---|---|
| `pavel` | `pavel123` | `5001` |
| `andrii` | `andrii123` | `5002` |

These credentials are intentionally included for local educational testing.

**Important:** passwords are stored in plaintext in the demonstration code. This is not an acceptable production authentication design. Never reuse these credentials or expose this demonstration setup as a real banking service.

### Example: Testing BOLA / IDOR Protection

The demonstration environment provides two users with separate accounts.

A useful security test:

1. Authenticate as `pavel`.
2. Obtain a valid JWT.
3. Request account `5001`.
4. Confirm that access is granted.
5. Attempt to request account `5002` using the same token.
6. Confirm that access is denied.

The same test can be repeated with `andrii`.

This demonstrates why an API must verify not only that a user is authenticated, but also that the user is authorized to access the requested resource.

---

## Development Roadmap

Sentinel Bank is being developed incrementally. The following roadmap distinguishes existing functionality from planned improvements.

### Phase 1 — API Security Foundation

**Status: Implemented**

- FastAPI application.
- JWT authentication.
- Token expiration and validation.
- User identification.
- Object-level authorization.
- Account ownership verification.
- Initial security event logging.
- Automated security tests.

### Phase 2 — Security Observability

**Status: Planned**

- Persistent security event storage.
- Structured JSON logging.
- Consistent event schemas.
- Request and event correlation identifiers.
- Improved visibility into authentication failures.
- Security event filtering and analysis.

### Phase 3 — Threat Detection

**Status: Planned**

- Detection of repeated failed login attempts.
- Suspicious access pattern identification.
- Basic behavioral analysis.
- Rule-based anomaly detection.
- Security monitoring and alerting.

### Phase 4 — Sentinel AI

**Status: Research Direction**

- AI-assisted security event analysis.
- Context-aware investigation of suspicious activity.
- Natural-language security reports.
- Evidence-based incident explanations.
- Human-supervised recommendations for defensive actions.

AI-assisted analysis will complement deterministic security controls, not replace authentication, authorization, or human oversight.

---

## Security Research Philosophy

The project follows a practical and evidence-driven approach:

- Implement security controls.
- Test expected and unexpected behavior.
- Observe application events.
- Analyze evidence.
- Identify weaknesses.
- Improve defensive mechanisms.

The emphasis is on understanding how backend security works in real applications and how security monitoring can evolve from basic logging into meaningful threat analysis.

---

## Security Disclaimer

Sentinel Bank is an **educational cybersecurity research project**.

It is designed for local experimentation, defensive security learning, and controlled testing.

The current implementation is not production-ready and must not be used to process real financial data or protect real banking accounts.

Known limitations include:

- Plaintext demonstration passwords.
- In-memory user and account storage.
- No production database integration.
- No password hashing.
- No rate limiting or brute-force protection.
- No persistent security event storage.
- No production-grade secret management.
- No comprehensive security audit.
- No production deployment hardening.

Only use the application in environments you own or are explicitly authorized to test.

---

## Contributing

Suggestions, discussions, and contributions related to defensive API security, backend engineering, testing, and security monitoring are welcome.

The project is under active development, and its architecture and capabilities will evolve as new research and implementation phases are completed.

---

## Project Information

**Project:** Sentinel Bank  
**Repository:** https://github.com/pahamatkov-code/SentinelBank  
**Domain:** Defensive Cybersecurity / API Security  
**Backend:** Python / FastAPI  
**Current Version:** 2.1.0  
**Development Status:** Active Development  

**License:** No license has been specified yet. Until a license is added, the repository should not be assumed to grant permission to reuse, modify, or distribute its code.

---

<p align="center">
  <strong>Sentinel Bank</strong>
  <br>
  Learn. Investigate. Detect. Defend.
  <br>
  <em>Building security through evidence and engineering.</em>
</p>
