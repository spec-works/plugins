---
name: reporfc
description: >-
  Establish and operate RepoRFC, a repository-local process for drafting,
  reviewing, publishing, replacing, and validating immutable RFCs. Use when a
  team wants an "RFC process in a box" with an HTML lifecycle registry, ADR
  linkage, immutable publications, and CI checks.
---

# RepoRFC

RepoRFC supplies a complete, opinionated RFC lifecycle for a repository. It is a
local process, not an IETF publication process, and must never be represented as
IETF consensus or as an official IETF artifact.

Use the supplied references as the source of truth:

- [registry template](references/registry-template.html);
- [draft template](references/draft-template.html);
- [published template](references/published-template.html); and
- [validation script](references/validate_rfcs.py).

## Establish repository precedence

Before installing or changing the process:

1. Read the repository's contributing, specification, documentation, ADR,
   governance, security, and CI guidance.
2. Confirm whether the repository permits a new document lifecycle.
3. Resolve conflicts in favor of the repository's established rules.
4. Use RepoRFC only for the RFC contract and its lifecycle; do not silently
   migrate unrelated documentation or redesign existing ADR policy.

State which repository guidance you followed and any intentional deviations.

## Install the process

Create only the files needed by the repository:

```text
rfcs/
  index.html
  drafts/
    draft-<stable-id>.html
  published/
    rfc-<number>.html
  errata/
    rfc-<number>-erratum-<number>.html
tools/
  validate_rfcs.py
```

Copy the reference templates into the corresponding locations. Keep
`index.html` as the authoritative lifecycle registry. Do not create parallel
JSON, YAML, or front-matter registries containing the same lifecycle facts.

Connect the validator to the repository's existing CI system. The workflow must
run `python tools/validate_rfcs.py` when the registry or an RFC changes. Require
review from the repository's designated publication owners; use CODEOWNERS when
the repository supports it.

For pull-request CI, pass the base commit or base branch as `--base-ref`, for
example `python tools/validate_rfcs.py --base-ref origin/main`. This rejects
modifications, renames, and deletions of existing published RFCs and errata;
adding a newly published RFC is allowed. Check out enough Git history for the
merge-base comparison to work.

Empty directories are not artifacts that need placeholders. Existing published
RFCs are never rewritten during installation.

## Use distinct document types

- **RFC**: the independently implementable contract.
- **ADR**: the historical record of why a decision was selected.
- **Design or product document**: options, rollout, ownership, success measures,
  and open review questions while a design is still being shaped.

An RFC may link to relevant ADR sections, and an ADR may link to the RFC version
that implements its decision. Do not split normative requirements between
them. The RFC must be independently implementable.

## Draft an RFC

Use a stable descriptive identifier such as `draft-secret-management`. Until
publication:

- the path remains under `rfcs/drafts/`;
- the document has no RFC number;
- the registry identifies it as `draft`;
- substantive changes are allowed through normal review; and
- implementation-drift checks do not apply.

Draft the RFC as an implementation contract. Prefer:

1. abstract;
2. status and scope;
3. terminology and requirement levels;
4. normative behavior and data models;
5. algorithms, state, and lifecycle behavior;
6. error and recovery behavior;
7. security, privacy, and operational considerations;
8. references; and
9. conformance criteria.

Use `MUST`, `MUST NOT`, `SHOULD`, `SHOULD NOT`, and `MAY` only for normative
requirements. Define BCP 14 terms locally and apply the repository's convention
for RFC 2119 and RFC 8174.

For each normative requirement, make the following answerable:

- Which component is responsible?
- At what boundary or lifecycle point does the rule apply?
- What input or state causes the rule?
- What output, failure, or side effect is required?
- How can an implementation prove conformance?

Prefer explicit algorithms, state transitions, examples, failure tables, and
conformance criteria to vague requirements.

## Review and publish

Before publication, verify:

- repository guidance and publication authority;
- scope, audience, and document type;
- distinguishable normative and non-normative language;
- security and trust boundaries;
- failure, recovery, and operational behavior;
- stable, version-specific references;
- complete lifecycle metadata;
- implementation acceptance or conformance criteria; and
- separate ADR or non-normative material for rationale.

Publication is an explicit transition:

1. Obtain the required owner approval.
2. Assign the next RFC number exactly once.
3. Move the final draft to `rfcs/published/rfc-0001.html`.
4. Replace draft lifecycle language with publication metadata.
5. Compute the published file's SHA-256 checksum.
6. Add or update the registry entry with status `published`.
7. Preserve a `rel="version-history"` link to the registry entry.
8. Run the validator and inspect the final diff.

The published body is immutable. Registry metadata may continue to change.

## Correct, replace, and supersede

Never silently rewrite a published RFC.

- **Editorial errata:** use an erratum document when the repository explicitly
  permits errata and the correction cannot affect conformance.
- **Technical correction:** publish a successor RFC; preserve the predecessor.
- **Replacement:** identify the replaced RFC, summarize changes, and link both
  directions through the mutable registry.
- **Superseded:** retain the predecessor and change only its registry status and
  successor metadata.
- **Withdrawal:** mark the RFC in the registry as `withdrawn` with a reason and,
  if applicable, an authorized successor.

An erratum must not alter normative behavior. A normative or technical change
requires a replacement RFC.

## Maintain the registry

`rfcs/index.html` is the only lifecycle authority. Each document entry has:

- a stable fragment ID;
- the document path;
- current status;
- title and description;
- creation/publication dates when known;
- predecessor or successor links;
- registry and errata links; and
- the SHA-256 checksum of every published or superseded body.

Use semantic HTML and native link relationships. Published RFC documents may
link to the registry but must not contain a second mutable lifecycle record.

## Validate a change

Run:

```text
python tools/validate_rfcs.py
```

The validator must pass before review. It checks registry uniqueness, known
statuses, local document links, orphan documents, checksums, draft numbering,
published immutability metadata, and RFC-number uniqueness. With `--base-ref`,
it also rejects post-publication edits and deletions. Also inspect
representative HTML as a local document: links, fragments, headings, and
narrow-screen readability must work.

Summarize the affected RFCs, registry changes, validation results, and any
unresolved governance or evidence gap. Do not claim compatibility, conformance,
or IETF status unless the changed documents establish it.
