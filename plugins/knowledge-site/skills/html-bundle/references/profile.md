# html-bundle semantic profile

This is a small local authoring profile, not a new HTML standard. Prefer an
existing bundle's compatible profile over silently migrating its vocabulary.
Put the profile for a new bundle in an HTML page inside its distributed
directory, either its root index or a dedicated `profile.html`. Its `#semantics`
section is the target of document `link[rel~="help"]` elements.

## Distribution and identity

A bundle is a directory tree with an entry `index.html`, concept documents,
optional subordinate indexes, a `tags.html` index when tags are used, and an
optional shared stylesheet. A collection may distribute several bundles with
one stylesheet and one profile. If shared files live above a bundle, distribute
that parent collection too; the nested directory alone is not self-contained.

URLs inside HTML use `/`, even when filesystem tools use another path
separator. Use document-relative URLs, not a `base` element or filesystem paths.
Keep filenames, URL casing, query strings, and fragment IDs consistent on
case-sensitive hosts.

| Location | Meaning |
| --- | --- |
| `html[data-bundle]` | Stable bundle identifier. |
| `main[data-document-kind]` | `concept`, `index`, or `tag-index`. |
| `main[data-concept-id]` | For a concept: bundle-relative file path, without `.html`. |
| `main[data-document-id]` | For a navigation document: its bundle-relative path, without `.html`. |
| `id` on a native element | Stable address within a document; unique in that document. |

Use exactly one main landmark and a clear first-level heading. A document's
`main > header` contains its title and optional visible document metadata.
Its remaining children contain the knowledge or index entries.

For HTML-native content, there is no separate Markdown/YAML authority, required
manifest, or generated content payload to synchronize.

## Metadata without duplication

| Representation | Authoritative value |
| --- | --- |
| `title` and `h1` | Browser and visible document title, respectively. This conventional duplication is intentional. |
| `meta[name="kb:type"]@content` | Concept type, a descriptive string. Required for concepts in this profile, not for indexes. |
| `p[data-description]` text | Short concept or index description. Mark an existing paragraph when it already serves this purpose. |
| `a[rel~="describes"]@href` | URI of the underlying asset, if any. This is not a canonical URI for the document. |
| `time[datetime]` | Known meaningful modification time, labeled in prose. Preserve timezone/precision; omit unknown dates. |
| Header `a[rel~="tag"]` text and href | Tag name and its category target. |
| `meta[name="kb:source"]@content` | Known originating source path or URI, when recording import provenance. Optional for original content. |
| `meta[name="kb:source-tags"]@content` | Exact original scalar tag string when importing a comma-separated representation. Not needed for HTML-native tags. |

The `kb:*` names are this profile's local metadata vocabulary, not built-in
HTML properties. Attribute markers such as `data-description` may be written
with no value or with `=""`. Presence identifies a role; the element text is
the value. Do not treat the empty string as the description or type itself.

Do not repeat this metadata in `data-resource`, multiple type fields, hidden
data islands, or repeated head/body panels. Avoid copying target metadata onto
anchors. Unknown metadata and extensions should survive round trips.

## Structural semantics

Native `section` elements and headings establish document hierarchy. Common
section fragment names are `schema`, `parameters`, and `citations`. Use a
non-duplicative `data-section="examples"` marker to classify a section with a
different title or fragment, such as `common-query-patterns`.

### Fields

`dl[data-fields]` contains `dt`/`dd` pairs:

- The term text is the field name. An inline `code` element is appropriate.
- The following definition contains its description.
- When a type is explicit, mark its visible token with `code[data-type]`.
- When a mode is explicit, mark its visible token with `code[data-mode]`.
- A missing type or mode is unknown, not an instruction to infer a default.
- A nested `dl[data-fields]` inside the definition describes that field's children.
- Put stable `field-*` fragments on terms. Use qualified names when generating
  fragments to avoid collisions between different records' `id` fields.

For extraction, associate a term only with its own following definition. Obtain
its type/mode from that definition excluding nested definition lists. Construct
its full path from enclosing field terms. If a child term already includes the
parent's full path, do not prefix it again.

A schema may instead use `table[data-fields]` with a caption and column headers.
Use `th[scope="row"]` for each field name, a visible `code[data-type]` in the
type cell, and a stable fragment on the row. Preserve documented constraints
and units in the appropriate visible cells or descriptions.

### Enumerations, examples, and other content

- `dl[data-enum]` maps term values to definitions. Term text is authoritative;
  do not repeat it in `data-enum-value` or `data[value]` when identical.
- `pre > code[data-language]` preserves example text. Native escaping, not
  Markdown fences or active imported HTML, protects `<`, `>`, and `&`.
- Use `ol` for ordered procedures, `ul` for unordered sets, `dl` for
  definitions, and tables for data with genuine row/column relationships.
- Use `details`/`summary` for optional background, not to make essential facts
  unavailable to readers or extractors.
- Meaning must survive removing the stylesheet, classes, and visual layout.

## Link relations

These are space-separated tokens; consumers must not require exact string
equality with the whole `rel` attribute.

| Relation | Direction and meaning |
| --- | --- |
| `up collection` | This document points to its immediate containing index. |
| `start` | This document points to its bundle entry. Omit a redundant self-link or a duplicate of the parent link. |
| `item` | An index points to a member concept or subdirectory index. |
| `collection` | A collection index points to a bundle or another collection. |
| `related` | A contextual link, without asserting a stronger domain relationship. |
| `describes` | The concept document points to the underlying asset it describes. |
| `tag` | The concept points to a category whose section lists that concept. |
| `external` | A link to an external source. It does not assert evidential support by itself. |
| `help` | A head link points to the local semantic profile. |
| `stylesheet` | A head link points to optional shared presentation. |

This profile uses both native HTML and registered Web Linking relations;
browsers need not interpret every relation token to follow a link.

When a needed relation is not covered, first consider an established registered
relation with the exact intended meaning. Otherwise document a local extension
and its direction, such as `a[rel~="related"][data-relation="depends-on"]`.
Define whether reciprocal maintenance or graph validation is required. Do not
derive a stronger relationship from folder placement, a tag, or vague prose.

## Evidence, uncertainty, and lifecycle extensions

Use `cite` for cited works and a hyperlink to their source. A citation section
provides document-level provenance. An ID on a claim plus an adjacent or
fragment-linked citation makes the narrower evidential scope explicit.
Source URLs alone are not proof that the linked source supports the claim.

Readable qualifications are authoritative: "inferred", "proposed", "observed on
this date", "not verified", and "conflicting sources" are distinct assertions.
Do not encode them only in a color, icon, or CSS class.

A bundle may add documented presence markers such as `data-inference` or
`data-reviewed`, or a `data-status` vocabulary such as `draft`, `active`, and
`deprecated`. These are optional local extensions, not required profile fields.
Use them only with explicit definitions and readable supporting text.

Keep changes proportionate. Renames, mergers, and retirement must account for
inbound links, section fragments, collection membership, and tag memberships.
A static tombstone explaining a successor is preferable to a broken offline
URL or a JavaScript redirect.
