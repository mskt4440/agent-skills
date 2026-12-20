---
name: developing-typescript
description: >-
  TypeScript/JavaScript development with Biome for formatting and linting, Vitest for testing, and CloudWatch RUM for frontend observability.
  Also covers k6 load testing patterns.
  Use when working with TS/JS/TSX/JSX files — including React components, k6 scripts, or frontend applications.
---

# TypeScript Development Guidelines

## Tools

### Biome (Format and Lint)

| Task | Command |
|------|---------|
| Format | `npx biome format --write src/` |
| Lint | `npx biome lint src/` |
| Auto-fix all | `npx biome check --write src/` |

### Vitest (Testing)

| Task | Command |
|------|---------|
| Run tests | `npx vitest` |
| Run once | `npx vitest run` |
| Coverage | `npx vitest run --coverage` |
| UI | `npx vitest --ui` |

## Testing

Follow TDD cycle (Red → Green → Refactor) and Arrange-Act-Assert pattern.
One assertion focus per test.
Cover edge cases before happy paths.

Use Vitest for all TypeScript testing.
Jest-compatible API with ESM-native performance.

### Unit Tests

```typescript
import { describe, it, expect } from "vitest";

describe("calculateTotal", () => {
  it("should sum items correctly", () => {
    expect(calculateTotal([100, 200, 300])).toBe(600);
  });

  it("should return 0 for empty array", () => {
    expect(calculateTotal([])).toBe(0);
  });
});
```

### React Component Tests

Use `@testing-library/react` with Vitest:

```typescript
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, it, expect, vi } from "vitest";

describe("Button", () => {
  it("should call onClick when clicked", async () => {
    const onClick = vi.fn();
    render(<Button onClick={onClick}>Submit</Button>);
    await userEvent.click(screen.getByRole("button", { name: "Submit" }));
    expect(onClick).toHaveBeenCalledOnce();
  });
});
```

### k6 Load Tests

k6 scripts use its own runtime.
k6 runs `.ts` files directly (`k6 run script.ts`); it strips types with esbuild but does not type-check them:

```typescript
import http from "k6/http";
import { check, sleep } from "k6";

export const options = {
  stages: [
    { duration: "30s", target: 20 },
    { duration: "1m", target: 20 },
    { duration: "10s", target: 0 },
  ],
  thresholds: {
    http_req_duration: ["p(95)<500"],
    http_req_failed: ["rate<0.01"],
  },
};

export default function () {
  const res = http.get("https://api.example.com/orders");
  check(res, {
    "status is 200": (r) => r.status === 200,
    "response time < 500ms": (r) => r.timings.duration < 500,
  });
  sleep(1);
}
```

## Observability

### Frontend (CloudWatch RUM)

```typescript
import { AwsRum, AwsRumConfig } from "aws-rum-web";

const config: AwsRumConfig = {
  sessionSampleRate: 1,
  identityPoolId: "us-west-2:xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  endpoint: "https://dataplane.rum.us-west-2.amazonaws.com",
  telemetries: ["performance", "errors", "http"],
  allowCookies: true,
  enableXRay: true,
};

const APPLICATION_ID = "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx";
const APPLICATION_VERSION = "1.0.0";
const APPLICATION_REGION = "us-west-2";

const awsRum = new AwsRum(APPLICATION_ID, APPLICATION_VERSION, APPLICATION_REGION, config);
```

Initialize RUM before React renders so it captures all page load metrics.

### Structured Logging

Use a structured logger such as `pino` rather than string concatenation:

```typescript
import pino from "pino";
const logger = pino({ level: "info" });
logger.info({ userId, orderId }, "Order placed");
```

### Common Principles

- Always use structured JSON logs
- Include correlation IDs (trace_id, request_id) in log entries
- Avoid high-cardinality labels in metrics
- Set log levels: DEBUG for dev, INFO for prod

## Conventions

- Prefer `type` over `interface` for object shapes (unless extending)
- Use `readonly` for immutable data
- Avoid `any` — use `unknown` and narrow with type guards
- Prefer `const` assertions for literal types
