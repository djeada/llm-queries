## What changed?

Describe the change and why it belongs in this repository.

## Content lifecycle

- [ ] Evergreen
- [ ] Version-sensitive
- [ ] Experimental evaluation
- [ ] Dated / historical snapshot
- [ ] Project / experiment
- [ ] Repository maintenance

If a content file was added, moved, or reclassified, update
`content-registry.json` and run `make generate`.

For active version-sensitive content, include a real **Last verified** date in
the document and registry. Do not bump the date without checking the
instructions.

## Validation

- [ ] `make check` passes
- [ ] The file belongs in the chosen directory
- [ ] Current product/version claims were checked against primary sources
- [ ] Historical material has a visible status banner and a source URL
- [ ] New evaluations have observable pass criteria
