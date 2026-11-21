# Decision Record Audit

Independent Arcfront hiring proof of work. This offline prototype checks a synthetic software-import decision record before it could become an evaluation fixture.

```sh
python audit.py
python audit.py --test
```

Python standard library only. Ten tests cover valid records, empty records, duplicate IDs, broken parent chains, missing decisions or evidence references, stale outcome links, predicted rather than observed outcomes, missing outcome evidence, and the semantic limitation.

The example follows a failed import from retry to schema correction and an observed run. A deliberately stale outcome is flagged for review.

## Scope

Arcfront's owner site describes Decision Arc Data as turns from situation to outcome. This small slice checks whether revision and outcome references line up structurally. It does not use Arcfront data or connect to its systems. All records are synthetic.

## Limits

Nonempty evidence references are not verified evidence. An observed status is an input label, not an independently measured result. Passing checks says nothing about whether decisions are correct, evidence supports them, the workflow is complete, or an outcome is safe. The prototype expects schema-conforming records and needs input validation before accepting arbitrary JSON. Domain reviewers, evidence retrieval and semantic rubrics remain separate work.
