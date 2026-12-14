# System Requirements Specification

This document defines the baseline requirements for the **Task Management REST API** (`code-review-fastapi-lab`). Every requirement has a unique identifier and is written to be specific, testable, and unambiguous.

---

## 1. Functional Requirements

| ID | Requirement |
| --- | --- |
| FUNC-01 | Users must be able to register a new account with a unique email address, unique username, and password. |
| FUNC-02 | Registered active users must be able to authenticate with email and password to obtain a bearer access token. |
| FUNC-03 | Authenticated users must be able to retrieve their own user profile. |
| FUNC-04 | Authenticated users must be able to create tasks with a title, optional description, status, priority, and optional deadline. |
| FUNC-05 | Newly created tasks must default to status `TODO` and priority `MEDIUM` when omitted. |
| FUNC-06 | Authenticated users must be able to list their own tasks, optionally filtered by `status` and/or `priority`. |
| FUNC-07 | Authenticated users must be able to retrieve a single task by its unique identifier. |
| FUNC-08 | Authenticated users must be able to update task details (`title`, `description`, `status`, `priority`, `deadline`). |
| FUNC-09 | Authenticated users must be able to update a task's status via the dedicated status endpoint. Any valid `TaskStatus` (`TODO`, `IN_PROGRESS`, `COMPLETED`) is permitted. |
| FUNC-10 | Authenticated users must be able to delete their own tasks. |
| FUNC-11 | The service must expose a `/health` endpoint returning `200 OK` when the application is running. |

---

## 2. Authentication Requirements

| ID | Requirement |
| --- | --- |
| AUTH-01 | Passwords must be hashed using Argon2 before persistence; plaintext passwords must never be stored. |
| AUTH-02 | User login must verify the submitted password against the stored Argon2 hash and reject invalid credentials with `401 Unauthorized`. |
| AUTH-03 | Successful login must issue a signed JWT access token containing `sub`, `iat`, and `exp` claims. |
| AUTH-04 | Protected endpoints (`/auth/me`, `/tasks`, `/tasks/{task_id}`, `/tasks/{task_id}/status`) must require a valid `Authorization: Bearer <token>` header. |
| AUTH-05 | Requests to protected endpoints with a missing, malformed, or invalidly signed JWT must be rejected with `401 Unauthorized`. |
| AUTH-06 | Expired JWT access tokens must be rejected with `401 Unauthorized`. |
| AUTH-07 | Inactive user accounts (`is_active = false`) must be denied login (`403 Forbidden`) and rejected on protected endpoints (`401 Unauthorized`). |

---

## 3. Authorisation Requirements

| ID | Requirement |
| --- | --- |
| AUTHZ-01 | Ownership validation must be enforced at the service layer for all task read, update, status-change, and delete operations. |
| AUTHZ-02 | Users must only retrieve their own tasks when listing `/tasks`. |
| AUTHZ-03 | A user attempting to retrieve another user's task by ID must receive `403 Forbidden`. |
| AUTHZ-04 | A user attempting to modify or change the status of another user's task must receive `403 Forbidden`. |
| AUTHZ-05 | A user attempting to delete another user's task must receive `403 Forbidden`, and the target task must remain unchanged. |
| AUTHZ-06 | Task ownership (`owner_id`) must be derived from the authenticated user's token, never from client-supplied request fields. |

---

## 4. Data Validation Requirements

| ID | Requirement |
| --- | --- |
| VAL-01 | Registration must require a valid email format, a username of 3–50 alphanumeric/`_`/`-` characters, and a password of 8–128 characters. |
| VAL-02 | Task creation must require a non-empty `title` (1–200 characters after trimming leading/trailing whitespace). Whitespace-only titles must be rejected with `422 Unprocessable Entity`. |
| VAL-03 | Task `description`, when provided, must not exceed 2,000 characters. |
| VAL-04 | Task `status` must be one of `TODO`, `IN_PROGRESS`, or `COMPLETED`. Invalid values must return `422 Unprocessable Entity`. |
| VAL-05 | Task `priority` must be one of `LOW`, `MEDIUM`, or `HIGH`. Invalid values must return `422 Unprocessable Entity`. |
| VAL-06 | Task `deadline`, when provided, must be a valid ISO-8601 datetime. Malformed values must return `422 Unprocessable Entity`. |
| VAL-07 | Missing required fields or invalid field types must return `422 Unprocessable Entity`. |

---

## 5. Database Behaviour

| ID | Requirement |
| --- | --- |
| DB-01 | All database schema changes must be managed via Alembic migrations (`alembic upgrade head`). |
| DB-02 | `users.email` and `users.username` must have unique constraints enforced at the database level. |
| DB-03 | `tasks.owner_id` must reference `users.id` via a foreign key with `ON DELETE CASCADE`. |
| DB-04 | Every user and task record must maintain `created_at` and `updated_at` UTC timestamps. |
| DB-05 | Database sessions must roll back uncommitted changes if an exception occurs during request processing and close cleanly after each request. |
| DB-06 | All database queries must use parameterised SQLAlchemy ORM operations; raw string-interpolated SQL is prohibited. |

---

## 6. API Response Expectations

| ID | Requirement |
| --- | --- |
| API-01 | `POST /auth/register` must return `201 Created` with the created user profile. |
| API-02 | `POST /auth/login` must return `200 OK` with `access_token` and `token_type: "bearer"`. |
| API-03 | `GET /auth/me` must return `200 OK` with the authenticated user's profile. |
| API-04 | `POST /tasks` must return `201 Created` with the created task representation including `id`, `owner_id`, `created_at`, and `updated_at`. |
| API-05 | `GET /tasks` must return `200 OK` with a JSON array of the authenticated user's tasks. |
| API-06 | `GET /tasks/{task_id}`, `PATCH /tasks/{task_id}`, and `PATCH /tasks/{task_id}/status` must return `200 OK` with the task representation. |
| API-07 | `DELETE /tasks/{task_id}` must return `204 No Content` with an empty response body. |

---

## 7. Error-Handling Requirements

| ID | Requirement |
| --- | --- |
| ERR-01 | Registering with an already-used email or username must return `409 Conflict`. |
| ERR-02 | Requesting, updating, or deleting a non-existent task ID must return `404 Not Found`. |
| ERR-03 | Authentication failures must return `401 Unauthorized` with a `WWW-Authenticate: Bearer` header. |
| ERR-04 | Authorisation failures on existing resources owned by another user must return `403 Forbidden`. |
| ERR-05 | Request validation errors must return `422 Unprocessable Entity` with structured error details. |

---

## 8. Security Requirements

| ID | Requirement |
| --- | --- |
| SEC-01 | API responses must never include `hashed_password` or any secret material. |
| SEC-02 | Signing keys, database credentials, and environment configuration must be loaded from environment variables / `.env` and must never be hardcoded as production secrets in source control. |
| SEC-03 | `.env` files must be excluded from version control via `.gitignore` and from container images via `.dockerignore`. |
| SEC-04 | Registration email lookups must normalise email addresses to lowercase to prevent case-variant duplicate accounts. |
