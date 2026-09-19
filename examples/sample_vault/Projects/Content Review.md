---
tags: [project, ai, safety]
status: prototype
---
# Content Review Assistant

## Problem

Reviewers need evidence for each content decision, not only a model label.

## Workflow

The prototype extracts text, applies deterministic rules, asks a language model for structured reasoning, and routes high-risk or ambiguous cases to human review.

## Decision

Human review is the final gate for high-risk content. Model output alone cannot publish or reject material.

## Evaluation

The frozen evaluation set contains 120 synthetic examples. The acceptance metric is evidence recall, with false negatives reviewed separately.

Related: [[Knowledge Router]] and [[../Meetings/2026-07-18 Design Review]].

