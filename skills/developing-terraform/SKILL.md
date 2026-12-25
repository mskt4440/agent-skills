---
name: developing-terraform
description: >-
  Organization-specific Terraform conventions layered on top of terraform-style-guide.
  Covers custom naming, tagging strategy, file organization, and security hardening patterns that pass tflint and trivy scans.
  Use this skill whenever writing or reviewing Terraform code for AWS infrastructure — even if the user just says "create an S3 bucket" or "set up a VPC".
  This skill complements terraform-style-guide; both should be active together.
---

# Terraform Development Guidelines

This skill extends `terraform-style-guide` (HashiCorp official).
Follow all HashiCorp conventions first, then apply these additional rules.
When conflicts arise, this skill takes precedence.

For test writing patterns, see `terraform-test` skill.

## File Organization

### Root Module

- `terraform.tf` — `terraform` block (`required_version`, `required_providers`, `backend`)
- `providers.tf` — Provider configurations
- `locals.tf` — All `locals` blocks
- `data.tf` — Shared `data` sources used by multiple resources (e.g., `aws_caller_identity`, `aws_region`)
- `{feature}.tf` — Resources, feature-specific data sources (e.g., `aws_iam_policy_document`), and related logic

### Reusable Module

- `terraform.tf` — `terraform` block (`required_version` and `required_providers`, no `backend`)
- No `providers.tf` — providers are passed from the calling module
- `variables.tf` — Input variables
- `outputs.tf` — Output values
- `main.tf` — Primary resources, or split by logical group (e.g., `iam.tf`, `logs.tf`)
- `data.tf` — Data sources used within the module

## Version Constraints

Root modules and reusable modules share the core constraint and differ on providers.
Terraform runs plan or apply only when the root module and every child module accept the same Terraform and provider versions, so a reusable module’s constraints move in step with its callers.

### Root Module

Constrain `required_version` and every `required_providers` entry with the pessimistic operator `~>`.
Never use a bare `>=` or an unbounded constraint.
Granularity differs by target:

- Terraform core — patch granularity, `~> x.y.0`.
  Patch releases are picked up automatically, so moving to a new minor line requires raising `x.y` and becomes an explicit, reviewed change
- Providers — major granularity, `~> x.0`.
  Minor and patch releases float within the major line while `.terraform.lock.hcl` records the exact version in use, so builds stay reproducible without a constraint edit per minor release; only a major bump requires touching the constraint

```hcl
terraform {
  required_version = "~> 1.17.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}
```

- Keep the core constraint's third component at `0` even when the current release has a higher patch number — the constraint declares the allowed minor line, not the installed version
- Raise a constraint deliberately when adopting a new release line, then run `terraform init -upgrade` to refresh the lock file

### Reusable Module

Constrain `required_version` the same way as a root module, `~> x.y.0`, so the module declares the minor line it is validated on.
Constrain every `required_providers` entry with a lower bound and the next major as the upper bound: `~> x.y` when the lower bound is a `.0` patch release, otherwise `>= x.y.z, < (x+1).0.0`.

```hcl
terraform {
  required_version = "~> 1.17.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.75"
    }
    time = {
      source  = "hashicorp/time"
      version = ">= 0.14.2, < 1.0.0"
    }
  }
}
```

- Set each provider lower bound to the provider version the callers lock, and raise it when the callers’ baseline moves, so the module is never tested against an older provider than the one its callers run
- The provider upper bound keeps a new major release, which can remove or rename arguments, from being selected for the module before it is reviewed
- Move the module and its callers to a new core minor line together: merge the module change first so the callers’ upgrade changes can plan against it, then merge the callers promptly, because a caller still on the old line cannot run `terraform init` against the module’s default branch in between

## Naming Convention

AWS resource names follow: `"${var.system}-{component}-${var.environment}"`

```hcl
variable "system" {
  description = "System/project identifier used in resource naming"
  type        = string
}

variable "environment" {
  description = "Deployment environment"
  type        = string

  validation {
    condition     = contains(["dev", "stg", "prod", "sandbox", "demo"], var.environment)
    error_message = "Environment must be dev, stg, prod, sandbox, or demo."
  }
}
```

## Tagging Strategy

Use `default_tags` for common tags.
Add only resource-specific tags (like `Name`) on individual resources.
Never duplicate `default_tags` keys in resource `tags` — this causes plan diff issues.

```hcl
provider "aws" {
  region = var.region
  default_tags {
    tags = {
      System      = var.system
      Environment = var.environment
      ManagedBy   = "Terraform"
    }
  }
}

resource "aws_s3_bucket" "data" {
  bucket = "${var.system}-data-${var.environment}"
  tags = {
    Name = "${var.system}-data-${var.environment}"
  }
}
```

## Security Hardening

Generate code that passes `trivy config .` and `tflint` on first run.
Enable encryption, logging, and access restrictions by default.

### Required Security Defaults

Generate code that prevents these common trivy/tflint findings.
Each resource must include these configurations unless explicitly overridden by the user.

**trivy:**

1. **S3**: public access block, encryption, versioning, logging
2. **Security Group**: no unrestricted ingress (0.0.0.0/0), especially on ports 22/3389
3. **RDS**: encryption enabled, no public access, backup retention
4. **CloudWatch Log Group**: encryption with KMS
5. **VPC**: flow logs enabled
6. **Lambda**: tracing enabled, DLQ configured
7. **IAM**: no wildcard actions/resources in policies

**tflint:**

1. **Invalid instance types** — use current-gen types (t3, m6i, etc.), not deprecated ones
2. **Invalid AMI IDs** — use data sources, not hardcoded AMI IDs
3. **Missing variable types** — every variable needs explicit `type`
4. **Missing descriptions** — every variable and output needs `description`

### TFLint Setup

```hcl
# .tflint.hcl
plugin "aws" {
  enabled = true
  version = "0.45.0"  # example — check latest at github.com/terraform-linters/tflint-ruleset-aws/releases
  source  = "github.com/terraform-linters/tflint-ruleset-aws"
}
```

### Trivy Suppression

Use only when a finding is intentionally accepted.
Always include a justification comment.

```hcl
#trivy:ignore:AVD-AWS-0089
resource "aws_s3_bucket" "logs" {
  # justification: logging bucket does not need its own logging
}
```

## Locals Usage

Avoid creating `locals` that are only used within a single file.
Inline the expression directly at the usage site instead.

Use `locals` only when:
- The same expression is used across **multiple files**
- The expression is complex enough that a name significantly improves readability
- The value is a **computed aggregate** (e.g., merging maps, building lists from other resources)

## State Management

Use S3 backend with encryption.
Externalize backend config per environment:

```hcl
terraform {
  backend "s3" {
    encrypt = true
  }
}
```

```bash
terraform init -backend-config=sandbox.tfbackend
```

Name backend files after the environment (`<env>.tfbackend`) and put them in the repository root or `terraform/`.
CI uses its own backend file, `ci.tfbackend` or `<env>.ci.tfbackend`.
When the project has `.tfvars` files, also pass the matching `-var-file`.

## Validation Workflow

Run all steps in order after writing or modifying Terraform code.
Do not skip any step.

1. `terraform init -backend=false && terraform validate` — skips the backend, so it needs no AWS credentials
2. `tflint --init && tflint`
3. `trivy config . --severity HIGH,CRITICAL`
4. `terraform test`

### Plan

When the repository's MR/PR pipeline runs `terraform plan`, read the plan from that job.
Do not run a local plan first, and do not ask the user for an AWS sign-in to make one possible: the pipeline plans with its own role, so the change can be checked from a host without AWS credentials.

1. Confirm in the CI definition, including any template it includes, that the plan job runs for this MR/PR's target branch; some repositories plan only for environment branches
2. After the MR/PR opens and the job finishes, read the job log and report every resource to be created, updated, replaced, or destroyed.
   A successful job only means that the plan ran, and a plan that destroys resources succeeds too
3. After a later push, or when the target branch has moved, use the plan from a new pipeline run instead of the earlier one

Two kinds of change need more than reading the plan:

- Refactoring: accept it only when the plan creates, updates, and destroys nothing.
  If any resource changes, stop and report it instead of explaining it away.
- Shared module: also read a plan of each caller, because the module repository's own pipeline does not show what the change does to them.

Run `terraform plan` locally only when no pipeline plan covers the change, such as a root module that is applied by hand, or when the user asks for it.

## Subagent Orchestration

Test-first parallel code generation.
Use this flow for multi-file generation with several independent logical groups.
For a single resource or a change confined to one or two files, work directly without subagents.

### Phase 1: Plan (main agent)
1. Look up the required resources in the provider documentation on the Terraform Registry
2. Design resource dependencies and logical grouping
3. Generate scaffold: `terraform.tf` (including `backend`), `providers.tf`, `variables.tf`
4. Define resource logical names and outputs

### Phase 2: Test Generation (subagents, parallel)
Generate unit tests per logical group.
One file per subagent.
Include the `terraform-test` and `developing-terraform` SKILL.md content in each subagent prompt.

### Phase 3: Code Generation (subagents, parallel)
Implement resources to pass the tests.
One file per subagent; co-locate dependent resources in the same subagent.
Include the `terraform-style-guide` and `developing-terraform` SKILL.md content, the test file, and the provider docs in each subagent prompt.

### Phase 4: Validate (main agent)
Run Validation Workflow above.

### Phase 5: Fix (conditional)
- tflint/trivy findings → spawn subagent with error + affected file
- Test failures → spawn subagent with test output + affected file

## Post-Apply

- When Terraform cannot fully configure a resource, document manual CLI/console steps as comments in the .tf file
- Remove `moved` blocks after successful apply and state migration
- After `terraform state rm`, confirm whether the real resource should be deleted or imported elsewhere
