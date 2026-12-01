# Changelog

All notable changes to the Flow Properties Ontology are listed here.
Versions follow [semantic versioning](https://semver.org/); before 1.0.0, any release may change existing terms.

## [Unreleased]

### Changed
- Metadata only: contributors now match the Zenodo record (Mikki Seidenschnur and Lasse Hamborg as editors, Mads Holten Rasmussen as supervisor); Pieter Pauwels stays in the paper citation. Added the Zenodo DOI (`dcterms:identifier`, README, CITATION.cff) and `.zenodo.json`, so later releases keep the authors, roles, affiliations and ORCIDs.

## [0.2.0] – 2026-12-01 (first public release, [doi:10.5281/zenodo.24712656](https://doi.org/10.5281/zenodo.24712656))

The first published version. It corrects errors in the version described in the paper
(0.1.0). The changes below can break data written against 0.1.0.

### Renamed
- `fpo:Heigth` → `fpo:Height` (spelling).
- `fpo:DesignVolumen` → `fpo:DesignVolume` and `fpo:hasDesignVolumen` → `fpo:hasDesignVolume` (spelling).

### Added
- `fpo:InnerDiameter`: the range of `fpo:hasInnerDiameter`, which pointed to no class in 0.1.0.
- `fpo:WallThickness` and `fpo:hasWallThickness`, used in the paper's segment example (Figure 6).
- `fpo:AirTerminalType` and `fpo:hasAirTerminalType`, used by the paper's SHACL rule set.
- Labels and definitions for `fpo:CountedEfficiency`, `fpo:FlowType`, `fpo:hasFlowType` and `fpo:hasVolume`, which had none.
- Domain (`fpo:Property`) and range (`xsd:string`) for `fpo:hasDesignCondition`; domain for `fpo:hasCurve`.
- `rdfs:isDefinedBy` on every term.

### Changed
- `fpo:hasValue` now accepts any literal. In 0.1.0 its range was the union of `xsd:double`, `xsd:string` and `xsd:time`. `xsd:time` is not an OWL 2 datatype (reasoners such as HermiT reject the ontology), and the union made `xsd:decimal` and `xsd:integer` values inconsistent, including the paper's own example.
- `fpo:hasInnerDiameter`, `fpo:hasVolume`, `fpo:hasFlowType` and `fpo:hasCountedEfficiency` are now functional, asymmetric and irreflexive, like the other single-valued properties.
- `fpo:hasCurve` is functional, like `fpo:hasValue`.
- `fpo:hasInnerDiameter` is disjoint with `fpo:hasWidth` and `fpo:hasHeight`, like `fpo:hasOuterDiameter`.
- Corrected definitions that described the wrong quantity:
  - `fpo:Velocity` was defined as volume per time (a flow rate); it is now the speed of the fluid.
  - `fpo:UAValue` was defined per unit area; it is now the heat transfer coefficient multiplied by the area.
  - `fpo:FlowRate` said "per unit"; it now says "per unit time".
  - `fpo:KvCondenser`, `fpo:KvEvaporator`, `fpo:KvPrimary` and `fpo:KvSecondary` described a regulating valve; they now describe the heat pump or heat exchanger side they belong to.
- Corrected comments that named the wrong subject (`fpo:hasKvEvaporator` "relates kv to …") and fixed typos ("exhanger", "effeciency", "conducitvity", "recircled", "volumen").
- Consistent labels: classes in sentence case, properties in lower case, abbreviations (COP, Kv, Kvs, EER, UA) as written.
- Metadata: title is now "Flow Properties Ontology", as in the paper. Licence changed from CC BY 1.0 to CC BY 4.0. The vann namespace was wrong (`https://vocab.org/vann/` → `http://purl.org/vocab/vann/`). Dates are typed `xsd:date`. `owl:priorVersion` is an IRI. Added the paper as `dcterms:bibliographicCitation`, plus contributors Mikki Seidenschnur and Pieter Pauwels.

### Removed
- The unused declarations of `xsd:time` and the `vs:term_status` annotation property.

## [0.1.0] – 2021-12-06

The version described in Kücükavci et al. (2024), *Semantic Web* 15(5), [doi:10.3233/SW-243595](https://doi.org/10.3233/SW-243595).
Kept unchanged in [`versions/fpo-0.1.0.ttl`](versions/fpo-0.1.0.ttl).
