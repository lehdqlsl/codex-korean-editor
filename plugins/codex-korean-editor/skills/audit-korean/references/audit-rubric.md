# Korean revision audit rubric

## Verdicts

- `PASS`: no material semantic or protected-element difference.
- `PASS WITH WARNINGS`: meaning is intact, but change rate, tone movement, or a minor structural difference deserves review.
- `FAIL`: at least one critical or material discrepancy remains.

## Severity

### Critical

- a number, date, quantity, price, unit, URL, path, code span, command, citation, or direct quotation was lost or changed;
- a claim was added or removed;
- a condition, exception, negation, comparison, actor, or causal relation changed;
- uncertain language became certain, or a promise became stronger;
- legal, security, financial, medical, or operational scope changed.

### Material

- paragraph logic or list membership changed;
- the subject or responsible actor became ambiguous;
- register changed enough to affect the relationship with the reader;
- emphasis moved in a way that changes the practical takeaway;
- a technical term was replaced with a less precise synonym.

### Minor

- an awkward but meaning-preserving phrase remains;
- punctuation, spacing, or local rhythm could be improved;
- a heading or transition is less consistent without changing interpretation.

Minor naturalness issues alone do not fail a fidelity audit.

## Comparison method

1. Read the source once for its claims and stance before looking closely at wording.
2. Read the revision and summarize its claims independently.
3. Compare factual atoms and protected tokens.
4. Compare qualifiers: possibility, obligation, frequency, scope, and exceptions.
5. Compare discourse: topic order, contrast, cause, evidence, and conclusion.
6. Compare voice: speaker, audience, politeness, confidence, and emotional intensity.
7. Cite only the shortest spans needed to prove a discrepancy.

Do not flag a paraphrase merely because its words differ. Flag it only when a reasonable reader could take away a different fact, obligation, attitude, or decision.

## Safe correction

Recommend the smallest correction that restores the source meaning. Do not rewrite unaffected surrounding prose or introduce an alternative style preference during an audit.
