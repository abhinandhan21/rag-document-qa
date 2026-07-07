# Engineering Practices Guide

This guide describes the software engineering workflow used by the AuroraOS engineering team, based primarily out of the Austin and Krakow offices.

## Version Control and Branching

AuroraOS engineering uses a trunk-based development model on GitHub. Feature work happens on short-lived branches named `feature/<ticket-id>-<short-description>`, and branches are expected to merge back into `main` within 3 business days to avoid drift. Long-running feature branches are discouraged; large changes are instead built behind feature flags.

## Code Review Requirements

Every pull request requires at least one approval from a senior or staff engineer before merging, and PRs touching robot motion-planning or safety-critical code require two approvals, one of which must come from the Safety-Critical Systems team. CI must pass (unit tests, integration tests, and static analysis via `mypy` and `ruff`) before a PR can be merged. Reviewers are expected to respond to review requests within 1 business day.

## Testing Standards

AuroraOS targets a minimum of 80% unit-test coverage for new code, enforced by CI. Motion-planning and obstacle-avoidance modules additionally require simulation-based integration tests run against the in-house Gazebo-based robot simulator before any release candidate is cut. Flaky tests are tracked in a dedicated "quarantine" CI stage and must be fixed within 2 sprints or removed.

## Release Process

AuroraOS ships a new release to the fleet every two weeks on a Wednesday, following a staged rollout: first to the internal test fleet in Austin, then to a canary group of 5% of customer robots for 48 hours, then to the full fleet if no safety or stability regressions are detected. Rollbacks can be triggered within minutes via the AuroraOS fleet-management dashboard by any on-call engineer.

## On-Call Rotation

Engineering maintains a weekly on-call rotation covering both software incidents (AuroraOS backend and fleet dashboard) and fleet safety incidents. On-call engineers carry a PagerDuty pager and are expected to acknowledge Sev-1 pages within 15 minutes.

## Documentation Standards

All new services and major modules require a design document reviewed by at least one staff engineer before implementation begins, and a corresponding README covering setup, architecture, and operational runbooks before the first production deployment.
