---
name: designing-rest-apis
description: >-
  RESTful API design standards with OpenAPI and RFC 7807 error handling.
  Use when designing or implementing APIs — including route definitions, request/response schemas, error handling, pagination, or writing OpenAPI specs.
  Also use when reviewing API designs or discussing endpoint structure.
---

# API Design Standards

## REST Conventions

- Use plural resource nouns: `/v1/orders`, `/v1/users`
- Nest for relationships: `/v1/orders/{order_id}/items`
- Version every API with a URL path prefix: `/v1/orders`, `/v2/orders`

### Status Codes

Use standard HTTP semantics with these choices:

- 400 for malformed requests (unparseable body, wrong content type); 422 for field-level validation errors
- 409 for duplicates and state conflicts
- 201 with the created resource for POST; 204 for DELETE

## Error Response (RFC 7807)

All errors use `application/problem+json` format:

```json
{
  "type": "https://api.example.com/problems/order-not-found",
  "title": "Order Not Found",
  "status": 404,
  "detail": "Order with ID 'ord-123' does not exist.",
  "instance": "/v1/orders/ord-123"
}
```

For validation errors, include field-level details:

```json
{
  "type": "https://api.example.com/problems/validation-error",
  "title": "Validation Error",
  "status": 422,
  "detail": "Request body contains invalid fields.",
  "errors": [
    {"field": "email", "message": "must be a valid email address"},
    {"field": "age", "message": "must be >= 0"}
  ]
}
```

## Pagination

Use cursor-based pagination for large datasets.
Offset-based is acceptable for small, stable datasets.

### Cursor-based (preferred)

```
GET /v1/orders?limit=20&cursor=eyJpZCI6MTAwfQ
```

Response:

```json
{
  "data": [...],
  "pagination": {
    "next_cursor": "eyJpZCI6MTIwfQ",
    "has_next": true,
    "limit": 20
  }
}
```

### Offset-based

```
GET /v1/orders?limit=20&offset=40
```

Response:

```json
{
  "data": [...],
  "pagination": {
    "total": 150,
    "limit": 20,
    "offset": 40
  }
}
```

## OpenAPI

- Use OpenAPI 3.1 specification
- Define reusable components in `components/schemas` and `components/responses`
- Include `description` for every endpoint, parameter, and schema property
- Define error responses using RFC 7807 schema

```yaml
components:
  schemas:
    ProblemDetail:
      type: object
      required: [type, title, status]
      properties:
        type:
          type: string
          format: uri-reference
        title:
          type: string
        status:
          type: integer
        detail:
          type: string
        instance:
          type: string
          format: uri-reference
```

## FastAPI Implementation

Return every error as `application/problem+json` with the fields above:

- Register the handler on Starlette's `HTTPException` (not FastAPI's), so router-level errors such as unknown-route 404s are covered too.
- Register a separate `RequestValidationError` handler that returns 422 with the `errors` array.
- Mount versioned routers with `APIRouter(prefix="/v1")`.
