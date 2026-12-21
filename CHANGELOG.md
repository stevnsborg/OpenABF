# Changelog

## Unreleased

- Initial package skeleton and documentation scaffolding.
- Core data model, one class per module with helpers in supporting modules:
  `ABF` (association), `Unit`, `UnitType` (andel / erhverv), `Tenure`
  (owned / rental) and an `openabf.errors` hierarchy.
- OIS lookup by BFE number: `OISClient` protocol, `OISRecord`,
  `InMemoryOISClient`, and `ABF.from_bfe(name, bfe_numbers, client)` to build an
  association automatically. `Unit` gains an optional `bfe` field.
- `DatafordelerOISClient`: live OIS client over Datafordeler's BBR GraphQL
  (API key, retries, error mapping). Query/field names still need verifying
  against the live schema.
