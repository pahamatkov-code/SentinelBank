# 🛡️ Sentinel Bank

### Defensive API Security Research Lab

**A practical cybersecurity laboratory focused on API authentication, authorization, security event logging, and automated security testing — built as a foundation for AI-assisted security monitoring.**

![Python](https://img.shields.io/badge/Python-3.14-blue?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-API-009688?logo=fastapi&logoColor=white)
![Security](https://img.shields.io/badge/Focus-API%20Security-orange)
![Tests](https://img.shields.io/badge/Security%20Tests-9%20passing-success)
![Status](https://img.shields.io/badge/Status-Active%20Development-blue)

**Learn. Investigate. Detect. Defend.**

---

## Overview

**Sentinel Bank** is an educational cybersecurity research project built with Python and FastAPI.

The project provides a controlled banking API environment for exploring practical backend security concepts, including:

- Authentication and JWT-based identity verification.
- Object-level authorization and access control.
- API security testing and vulnerability analysis.
- Security event logging and observability.
- Defensive monitoring and suspicious activity investigation.

The application simulates a simplified banking service with multiple users and protected accounts. It allows security controls to be implemented, tested, and evaluated through reproducible scenarios.

Sentinel Bank is also the foundation for a broader research direction: **Sentinel AI** — an AI-assisted security monitoring and analysis system intended to help investigate suspicious activity, correlate security events, and support defensive security operations.

The project is developed incrementally through practical implementation, automated testing, and evidence-based investigation.

## Mission

Build a practical cybersecurity laboratory where security mechanisms are not merely discussed but implemented, tested, observed, and analyzed.

The project follows three complementary objectives:

- **Understand** — study security mechanisms through practical engineering.
- **Verify** — validate security controls using automated tests and observable evidence.
- **Improve** — progressively develop monitoring, detection, and analysis capabilities.

### Core research principle

**Facts → Evidence → Analysis → Conclusions → Defense**

Security findings should be based on observable behavior, reproducible tests, and verifiable evidence.

---

## Current Capabilities

### 1. JWT Authentication

The API uses JSON Web Tokens (JWT) to authenticate users and protect private endpoints.

Implemented mechanisms:

- User authentication through a login endpoint.
- JWT creation using the HS256 signing algorithm.
- Access token expiration configured for 30 minutes.
- Token signature and expiration validation.
- User identity verification through the token subject.
- Rejection of invalid and expired tokens.
- JWT signing secret loaded from the `JWT_SECRET_KEY` environment variable.
- Application startup validation that prevents execution when the signing secret is missing.

### 2. Object-Level Authorization

Sentinel Bank implements account ownership verification.

An authenticated user can access their own account but cannot access another user's account by changing the account identifier in the request.

This demonstrates protection against a common API security vulnerability:

**Broken Object Level Authorization (BOLA)**, also commonly associated with **Insecure Direct Object Reference (IDOR)** vulnerabilities.

The application verifies resource ownership before returning account information.

### 3. Security Event Logging

The application uses Python's standard logging framework with a dedicated `sentinel.security` logger.

The following security events are currently recorded:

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

**Current logging scope:** security events are written to the application console through Python logging.

Persistent storage, structured JSON logging, event correlation, and automated anomaly detection have not yet been implemented.

**Authentication logging limitation:** requests rejected by the HTTPBearer security layer before the application's authentication dependency executes — for example, requests with missing credentials — may not generate a custom `sentinel.security` event yet.

### 4. Automated Security Testing

The project includes an automated test suite built with `pytest` and FastAPI's test client.

The current suite contains nine tests covering authentication, token handling, and account-level authorization.

| Security scenario | Expected result |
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

Automated tests provide repeatable evidence that the implemented controls behave as expected in the tested scenarios. Passing tests do not establish that an application is free from all vulnerabilities.

---

## Architecture

The current application follows a straightforward request-processing and security-event logging model.

```mermaid
flowchart TD
    A["API Client / Swagger UI"] --> B["FastAPI Application"]

    B --> C["Authentication Layer"]
    C --> D["JWT Verification"]
    D --> E["User Identity"]

    E --> F["Authorization Layer"]
    F --> G["Account Ownership Check"]
    G --> H["API Response"]

    C --> I["Security Event Logger"]
    D --> I
    F --> I
    G --> I

    I --> J["Python Logging / Console"]
```

### Protected request workflow

1. The client submits an HTTP request containing a JWT.
2. FastAPI processes the authentication dependency.
3. The application validates the token.
4. The authenticated user is identified.
5. The application retrieves the requested account.
6. Account ownership is checked.
7. Access is granted or denied.
8. Relevant application-level security events are logged.

This workflow separates two essential security responsibilities:

- **Authentication:** establishing who the user is.
- **Authorization:** determining what the authenticated user is allowed to access.

Both controls must be enforced independently.

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| FastAPI | REST API framework |
| PyJWT | JWT generation and verification |
| Pydantic | Data validation and models |
| Uvicorn | ASGI application server |
| Pytest | Automated testing |
| HTTPX | HTTP client used by the test environment |
| Git | Version control |
| GitHub | Source code hosting |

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

The current implementation uses in-memory demonstration data. Database integration, persistent event storage, and a more modular application structure are planned for future development.

---

## Getting Started

### Prerequisites

- Python 3.14.3 — current verified development environment.
- pip.
- Git.
- Windows PowerShell for the commands below.

Other operating systems and Python versions may require adjustments and separate verification.

### 1. Clone the repository

```powershell
git clone https://github.com/pahamatkov-code/SentinelBank.git
cd SentinelBank
```

### 2. Create a virtual environment

```powershell
python -m venv .venv
```

### 3. Activate the environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```powershell
python -m pip install fastapi uvicorn PyJWT pydantic pytest httpx
```

### 5. Configure the JWT secret

The application requires a signing secret provided through the `JWT_SECRET_KEY` environment variable.

Generate a random secret for the current PowerShell session:

```powershell
$env:JWT_SECRET_KEY = python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Verify that the variable is configured without displaying its value:

```powershell
if ($env:JWT_SECRET_KEY) {
    "JWT secret is configured"
} else {
    "JWT secret is missing"
}
```

The environment variable must be configured again when opening a new terminal session.

**Security note:** use your own locally generated secret. Never commit signing secrets, access tokens, or credentials to Git.

### 6. Start the API

```powershell
python -m uvicorn main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

### 7. Open API documentation

FastAPI automatically generates interactive API documentation.

| Resource | URL |
|---|---|
| Swagger UI | http://127.0.0.1:8000/docs |
| OpenAPI schema | http://127.0.0.1:8000/openapi.json |

Use Swagger UI to authenticate, obtain a JWT, and experiment with protected endpoints.

---

## Running Security Tests

Make sure the virtual environment is active and `JWT_SECRET_KEY` is configured in the current PowerShell session.

Run the complete test suite:

```powershell
python -m pytest -v
```

To display application logs while tests are running:

```powershell
python -m pytest -v -o log_cli=true --log-cli-level=INFO
```

The test suite currently validates:

- Authentication requirements.
- JWT validation and expiration.
- Rejection of invalid credentials.
- User identity handling.
- Account ownership enforcement.
- Cross-account access denial.

A passing test suite confirms the behavior of the scenarios covered by those tests. It is not a substitute for a comprehensive security assessment.

---

## Demonstration Environment

Sentinel Bank currently uses two demonstration users stored in application memory.

| Username | Password | User ID | Account ID |
|---|---|---:|---:|
| `pavel` | `pavel123` | `101` | `5001` |
| `andrii` | `andrii123` | `102` | `5002` |

**Important:** these are public demonstration credentials included in the educational source code. Passwords are stored in plaintext in the current implementation. This is intentionally simplified for local testing and is not an acceptable production authentication design.

Never reuse these credentials or expose this demonstration setup as a real banking service.

### Example research scenario: BOLA / IDOR

The demonstration environment provides two users with separate accounts.

A basic authorization test:

1. Authenticate as `pavel`.
2. Obtain a valid JWT.
3. Request account `5001`.
4. Confirm that access is granted.
5. Attempt to request account `5002` using the same token.
6. Confirm that access is denied.

The same experiment can be repeated with `andrii`.

Expected result when attempting to access another user's account:

```text
HTTP/1.1 404 Not Found
```

This scenario demonstrates why an API must verify not only that a user is authenticated, but also that the user is authorized to access the requested resource.

---

## Development Roadmap

Sentinel Bank is developed incrementally. The roadmap distinguishes implemented functionality from planned engineering and research objectives.

### Phase 1 — API Security Foundation

**Status: Implemented**

- [x] Initial FastAPI banking API.
- [x] JWT authentication.
- [x] Token expiration and validation.
- [x] User identity verification.
- [x] Object-level authorization.
- [x] Account ownership checks.
- [x] BOLA / IDOR access-control testing.
- [x] Automated security test suite.
- [x] Initial security event logging.

### Phase 2 — Security Observability

**Status: Planned**

- [ ] Persistent security event storage.
- [ ] Structured JSON logging.
- [ ] Consistent security event schema.
- [ ] Request and event correlation identifiers.
- [ ] Improved visibility into authentication failures.
- [ ] Security event filtering and analysis.
- [ ] Investigation-oriented logging tools.

### Phase 3 — Threat Detection

**Status: Planned**

- [ ] Detection of repeated failed login attempts.
- [ ] Suspicious access pattern identification.
- [ ] Behavioral analysis.
- [ ] Rule-based anomaly detection.
- [ ] Security monitoring and alerting.
- [ ] Risk-based event prioritization.

### Phase 4 — Sentinel AI

**Status: Research Direction**

- [ ] AI-assisted security event analysis.
- [ ] Context-aware investigation of suspicious activity.
- [ ] Natural-language security reports.
- [ ] Evidence-based incident explanations.
- [ ] Human-supervised defensive recommendations.
- [ ] AI-assisted security investigation workflows.

AI-assisted analysis is intended to complement deterministic security controls, not replace authentication, authorization, evidence verification, or human oversight.

**Roadmap items describe future objectives. They should not be interpreted as currently implemented features.**

---

## Research Philosophy

Sentinel Bank follows a practical, evidence-driven engineering approach:

1. Implement security controls.
2. Test expected and unexpected behavior.
3. Observe application events.
4. Analyze collected evidence.
5. Identify weaknesses and limitations.
6. Improve defensive mechanisms.
7. Verify the results through repeatable tests.

The emphasis is on understanding how backend security works in real applications and how basic application logging can evolve into meaningful security observability and threat analysis.

### Engineering principles

- **Evidence before conclusions:** findings must be supported by observable behavior.
- **Defensive by design:** experiments focus on understanding and improving security controls.
- **Reproducibility:** tests and investigations should be repeatable.
- **Incremental development:** new capabilities are implemented and verified step by step.
- **Human oversight:** AI should assist analysis, not become an unquestioned authority.

---

## Security Disclaimer

Sentinel Bank is an educational cybersecurity research project.

It is designed for local experimentation, defensive security learning, and controlled testing.

**This project is not a production banking system.** It must not be used to process real financial information, protect real banking accounts, or store real user credentials.

### Known limitations

- Plaintext demonstration passwords.
- In-memory user and account storage.
- No production database integration.
- No password hashing.
- No rate limiting or brute-force protection.
- No persistent security event storage.
- No structured JSON logging.
- No production-grade secret management.
- No comprehensive security audit.
- No production deployment hardening.

Use the application only in environments you own or are explicitly authorized to test.

Do not commit or disclose real credentials, private keys, JWT tokens, or sensitive personal information.

---

## Contributing and Research

Sentinel Bank is developed as a practical learning and research initiative.

Technical discussions, suggestions, bug reports, and ideas related to defensive API security, backend engineering, automated testing, and security monitoring are welcome through GitHub Issues.

When reporting security concerns, do not publish real credentials, exploitable secrets, or sensitive personal information.

---

## Project Information

| Property | Value |
|---|---|
| Project | Sentinel Bank |
| Repository | [pahamatkov-code/SentinelBank](https://github.com/pahamatkov-code/SentinelBank) |
| Domain | Defensive Cybersecurity / API Security |
| Backend | Python / FastAPI |
| Current API version | `2.1.0` |
| Development status | Active educational development |
| License | Not yet specified |

**License notice:** no open-source license has been added to this repository. Until a license is selected and included, permission to reuse, modify, or redistribute the code should not be assumed.

---

<p align="center">
  <strong>Sentinel Bank</strong><br>
  <em>From API Security Research to AI-Assisted Cyber Defense.</em>
</p>

<p align="center">
  <strong>Learn. Investigate. Detect. Defend.</strong><br>
  Building security through evidence and engineering.
</p>
