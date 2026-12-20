# Terraform Module README

These norms add to the general norms in `SKILL.md` for the README of a Terraform module.

## Section layout

Default to these sections: Scope, Inputs, Outputs, Usage, Constraints.

## What to leave out

- Do not write what the official documentation covers: service specifications, API behavior, console procedures, or lists of supported Regions.
- Do not write what the source shows: version constraints are in `terraform.tf`, input validation conditions are in `variables.tf`, and derivations are in code comments.
- Do not write behavior that is self-evident from Terraform itself, such as unmanaged resources not appearing in a plan, apply not changing them, in-place updates, or a module outputting the ARNs of the resources it creates.

## Values in examples

Put a value's retrieval method as a comment in the HCL example, at the line where the value is set.
