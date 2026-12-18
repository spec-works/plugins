# Authoring examples

These examples show patterns, not a mandatory template. Replace fictional
content with verified knowledge. Omit unsupported metadata and unused sections.
Paths inside HTML are URLs, so they use forward slashes.

## Small bundle

```text
commerce/
  index.html           Entry, collection links, and #semantics profile.
  tags.html            Cross-cutting category sections.
  bundle.css           Optional shared stylesheet.
  tables/
    index.html
    orders.html
    customers.html
  metrics/
    index.html
    completed-orders.html
```

The root links to `tables/index.html` and `metrics/index.html`, not every detail
page. A directory index links to each member. Minimal parent navigation lets
readers climb the hierarchy without repeating a site-wide menu on every page.

## New concept

For `tables/orders.html`, introduce a concept like this:

```html
<!doctype html>
<html lang="en" data-bundle="commerce">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Orders</title>
  <meta name="kb:type" content="Table">
  <link rel="stylesheet" href="../bundle.css">
  <link rel="help" href="../index.html#semantics">
</head>
<body>
  <nav aria-label="Parent collection">
    <a rel="up collection" href="index.html">Tables</a> |
    <a rel="start" href="../index.html">Bundle</a>
  </nav>
  <main data-document-kind="concept" data-concept-id="tables/orders">
    <header>
      <h1>Orders</h1>
      <p data-description>One row per completed customer order.</p>
      <ul aria-label="Tags">
        <li><a rel="tag" href="../tags.html#tag-sales">sales</a></li>
      </ul>
    </header>
    <p>Each order belongs to a
      <a rel="related" href="customers.html">customer</a>.</p>
    <section id="schema">
      <h2>Schema</h2>
      <dl data-fields>
        <dt id="field-order-id"><code>order_id</code></dt>
        <dd><code data-type>STRING</code>. Unique order identifier.</dd>
        <dt id="field-customer-id"><code>customer_id</code></dt>
        <dd><code data-type>STRING</code>. Identifies the
          <a rel="related" href="customers.html#field-customer-id">customer</a>.</dd>
      </dl>
    </section>
  </main>
</body>
</html>
```

The example omits a resource URI, source, citation, and timestamp because none is
known here. When known, add an asset link such as
`<a rel="describes" href="https://example.org/catalog/orders">Resource</a>`.
Use an actual source time in a labeled `time[datetime]`; never copy a fictional
example timestamp into a real concept.

If a later body paragraph repeats the description verbatim, mark that paragraph
with `data-description` instead of maintaining two copies.

## Collection membership and tags

Inside the `main` of `tables/index.html`, use an ordinary member list:

```html
<ul>
  <li><a rel="item" href="orders.html">Orders</a> - Completed orders.</li>
  <li><a rel="item" href="customers.html">Customers</a> - Customer identities.</li>
</ul>
```

Its `main` has `data-document-kind="index" data-document-id="tables/index"`;
its parent link points to `../index.html`. The bundle root has
`data-document-id="index"` and links to this directory with `rel="item"`.
Include a link to `tags.html` when tags are used.

The concept's `rel="tag"` link and this section of `tags.html` are reciprocal:

```html
<section id="tag-sales">
  <h2>sales</h2>
  <ul>
    <li><a rel="item" href="tables/orders.html">Orders</a></li>
  </ul>
</section>
```

The tag index's `main` has
`data-document-kind="tag-index" data-document-id="tags"`.
Do not repeat `data-tag="sales"` or the order concept's type on these elements.

## Nested fields, enumerations, and examples

```html
<dl data-fields>
  <dt id="field-items"><code>items</code></dt>
  <dd><code data-type>RECORD</code> <code data-mode>REPEATED</code>.
    Line items on the order.
    <dl data-fields>
      <dt id="field-items-product-id"><code>product_id</code></dt>
      <dd><code data-type>STRING</code>. The product identifier.</dd>
      <dt id="field-items-quantity"><code>quantity</code></dt>
      <dd><code data-type>INTEGER</code>. Number purchased.</dd>
    </dl>
  </dd>
</dl>
```

The nested paths are `items.product_id` and `items.quantity`. If the source
already calls a child `items.quantity`, retain that term without constructing
`items.items.quantity`. Do not infer `REQUIRED` from an example's presence.

```html
<dl data-enum>
  <dt id="status-completed"><code>completed</code></dt>
  <dd>The order has completed successfully.</dd>
  <dt id="status-cancelled"><code>cancelled</code></dt>
  <dd>The order was cancelled.</dd>
</dl>

<section id="examples" data-section="examples">
  <h2>Examples</h2>
  <pre><code data-language="sql">SELECT order_id
FROM orders
WHERE customer_id IS NOT NULL;
</code></pre>
</section>
```

An example query is illustrative; do not claim it was executed or validated
against a live system unless it actually was.

## Stronger relationships

If the bundle's local HTML profile defines `depends-on` as a directed dependency:

```html
<p>This metric depends on
  <a rel="related" data-relation="depends-on"
     href="../tables/orders.html">completed orders</a>.</p>
```

Do not invent a join key, direction, or dependency merely because two documents
mention one another. Put a substantial relationship with its own qualifications,
conditions, or evidence in a concept of its own if that makes it easier to use.

## Scoped evidence and qualifications

This fictional claim shows citation scope, not an assertion about a real system:

```html
<p id="retention">Orders are retained for seven years under the
  <cite><a rel="external" href="https://example.org/retention-policy">
    retention policy</a></cite>.</p>
<aside>
  <p>This statement describes the documented policy, not independently
    verified production behavior.</p>
</aside>
```

A separate citation list can point back to `#retention` when that is clearer.
Document-level references do not imply that every assertion in the document has
been verified. If recording an inference, explain both the supporting evidence
and the inference in readable prose.

## Retiring an old identity

Keep an old file as a short static document when incoming links need to survive:

```html
<main data-document-kind="concept" data-concept-id="metrics/order-count">
  <header><h1>Order count (retired)</h1></header>
  <p>This definition was split because it conflated all orders with completed
    orders. Use
    <a rel="related" href="completed-orders.html">Completed orders</a>
    for completed-order reporting.</p>
</main>
```

The complete tombstone also retains the document shell, concept type, and
minimal navigation. Preserve important old fragment IDs where practical.
Historical content or evidence belongs in version history or an explicitly
archived document; do not silently relabel an old claim as a new one.
