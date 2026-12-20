---
name: developing-python
description: >-
  Python development guidelines including uv package manager, pytest testing, mypy type checking, ruff linting, observability with Lambda Powertools and OpenTelemetry (ADOT), and coding conventions.
  Use when working with Python files — even simple scripts, Lambda handlers, or container applications.
---

# Python Development Guidelines

## Tools

Always use `uv` for package management.
Use `uv run` for project dependencies, `uvx` for standalone tools.

| Task | Command |
|------|---------|
| Init project | `uv init` |
| Add dependency | `uv add <package>` |
| Add dev dependency | `uv add --dev <package>` |
| Run tests | `uv run pytest` |
| Coverage | `uv run pytest --cov=src` |
| Type check | `uv run mypy src/` (add `mypy` as a dev dependency so it sees the project's packages) |
| Lint | `uvx ruff check src/` |
| Auto-fix | `uvx ruff check --fix src/` |

## Project Structure

```
project/
├── src/
│   └── package_name/
│       ├── __init__.py
│       └── module.py
├── tests/
│   ├── conftest.py
│   └── test_module.py
├── pyproject.toml
└── uv.lock
```

## Conventions

- Follow Google Python Style Guide
- Use mypy strict mode for type checking
- Add type hints to all function signatures
- Pin exact versions in production (`uv lock`)

## Testing

Follow TDD cycle (Red → Green → Refactor) and Arrange-Act-Assert pattern.
One assertion focus per test.
Cover edge cases before happy paths.

- pytest with fixtures for setup/teardown
- Mock external dependencies with `pytest-mock` or `unittest.mock`
- Isolate unit tests from I/O operations
- Naming: `test_should_{expected}_when_{condition}()`
- Parallel structure: `tests/` mirrors `src/`

## Observability

### Lambda (aws-lambda-powertools)

Powertools provides integrated Logger, Tracer, and Metrics.
Use all three together:

```python
from aws_lambda_powertools import Logger, Tracer, Metrics
from aws_lambda_powertools.metrics import MetricUnit
from aws_lambda_powertools.utilities.typing import LambdaContext

logger = Logger()
tracer = Tracer()
metrics = Metrics()

@logger.inject_lambda_context
@tracer.capture_lambda_handler
@metrics.log_metrics
def handler(event: dict, context: LambdaContext) -> dict:
    logger.info("Processing request", extra={"order_id": event["id"]})
    metrics.add_metric(name="OrdersProcessed", unit=MetricUnit.Count, value=1)
    return {"statusCode": 200}
```

Use `@tracer.capture_method` for subsegments inside the handler.

### Container (OpenTelemetry / ADOT)

Use `opentelemetry-sdk` with ADOT Collector as sidecar:

```python
from opentelemetry import trace, metrics
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.exporter.otlp.proto.grpc.metric_exporter import OTLPMetricExporter

# Traces
trace.set_tracer_provider(TracerProvider())
trace.get_tracer_provider().add_span_processor(
    BatchSpanProcessor(OTLPSpanExporter())
)

# Metrics
metrics.set_meter_provider(MeterProvider(
    metric_readers=[PeriodicExportingMetricReader(OTLPMetricExporter())]
))
```

For structured logging with OTEL trace context, add the current span's IDs to every entry:

```python
import structlog
from opentelemetry import trace


def add_trace_context(logger, method_name, event_dict):
    span_context = trace.get_current_span().get_span_context()
    if span_context.is_valid:
        event_dict["trace_id"] = format(span_context.trace_id, "032x")
        event_dict["span_id"] = format(span_context.span_id, "016x")
    return event_dict


structlog.configure(
    processors=[
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        add_trace_context,
        structlog.processors.JSONRenderer(),
    ]
)
logger = structlog.get_logger()
```

### Common Principles

- Always use structured JSON logs — never `print()` or unstructured strings
- Include correlation IDs (trace_id, request_id) in every log entry
- Metric names: `PascalCase` for CloudWatch, `snake_case` for Prometheus
- Avoid high-cardinality labels (no user IDs or request IDs as metric dimensions)
- Set log levels appropriately: DEBUG for dev, INFO for prod

## pyproject.toml Essentials

```toml
[project]
name = "my-project"
version = "0.1.0"
requires-python = ">=3.11"

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "-v --tb=short"

[tool.mypy]
strict = true

[tool.ruff]
target-version = "py311"
```
