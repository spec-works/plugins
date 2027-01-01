# RepoRFC

RepoRFC is a repository-local RFC process for teams that want stable,
implementable specifications without importing the full IETF publication
process.

It packages one coherent workflow:

- write and review drafts;
- publish immutable, numbered RFCs;
- keep mutable lifecycle metadata in one HTML registry;
- record design rationale in ADRs;
- publish replacements and errata without rewriting history; and
- validate identifiers, links, checksums, and lifecycle state in CI.

RepoRFC is intentionally opinionated. It is not an IETF publication process,
does not claim IETF consensus, and must yield to repository-specific governance.

## Install

From Copilot:

```text
/plugin marketplace add spec-works/plugins
/plugin install reporfc@spec-works-plugins
```

Or install the source repository directly:

```text
copilot plugin install spec-works/RepoRFC
```

## Use

Ask the agent to:

```text
Set up RepoRFC in this repository.
```

The `reporfc` skill can also draft, review, publish, replace, or retire an RFC,
and update the required registry and conformance checks together.

Pull-request CI should invoke the validator with the base branch, such as
`python tools/validate_rfcs.py --base-ref origin/main`, so edits or deletions to
published RFCs are rejected automatically.

## Package

```text
plugin.json
skills/
  reporfc/
    SKILL.md
    references/
      draft-template.html
      published-template.html
      registry-template.html
      validate_rfcs.py
```
