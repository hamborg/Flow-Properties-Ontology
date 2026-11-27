# Flow Properties Ontology (FPO)

**Namespace:** `https://w3id.org/fpo#` · **Prefix:** `fpo` · **Version:** 0.2.0 (draft) · **Licence:** [CC BY 4.0](LICENSE)

The Flow Properties Ontology describes the capacity- and size-related properties of HVAC components, such as
the length of a duct, the design airflow rate of a fan, the Kvs of a valve or the pressure drop over a segment.
It extends the [Flow Systems Ontology (FSO)](https://w3id.org/fso), which describes the components of a system
and how they connect, and works with the [Building Topology Ontology (BOT)](https://w3id.org/bot).

Every property is a node of its own that carries a value and a unit:

```turtle
ex:duct-01 a fso:Segment ;
    fpo:hasLength ex:duct-01-length .

ex:duct-01-length a fpo:Length ;
    fpo:hasValue "6.5"^^xsd:decimal ;
    fpo:hasUnit "m" .
```

See [`examples/duct-and-fan.ttl`](examples/duct-and-fan.ttl) for a complete example.

## Repository layout

| Path | What it is |
|---|---|
| `fpo.ttl` | The ontology. This is the only file to edit. |
| `versions/` | Earlier versions, kept unchanged (0.1.0 is the version described in the paper). |
| `examples/` | Example data using FPO with FSO and BOT. |
| `scripts/build.py` | Builds the documentation site and all serializations into `docs/`. |
| `w3id/` | Draft redirect rules for `https://w3id.org/fpo`. |
| `CHANGELOG.md` | What changed between versions. |

## Building the documentation locally

```bash
pip install -r scripts/requirements.txt
python scripts/build.py
# open docs/index.html
```

On GitHub, `.github/workflows/publish.yml` does the same on every push to `main` and publishes `docs/` with
GitHub Pages. One-time setup: Settings → Pages → Source: **GitHub Actions**.

## Making a release

1. Edit `fpo.ttl`. Update `owl:versionInfo`, `owl:versionIRI`, `owl:priorVersion` and `dcterms:modified`.
2. Copy the previous release into `versions/fpo-<old version>.ttl`.
3. Add the changes to `CHANGELOG.md`.
4. Push to `main`, and tag the commit with `v<version>`.

## Citation

Kücükavci, A., Seidenschnur, M., Pauwels, P., Rasmussen, M. H., & Hviid, C. A. (2024). Efficient management and
compliance check of HVAC information in the building design phase using semantic web technologies.
*Semantic Web*, 15(5), 1959–1989. https://doi.org/10.3233/SW-243595

## Authors

Ali Kücükavci, Mads Holten Rasmussen, Christian Anker Hviid (creators); Mikki Seidenschnur, Pieter Pauwels (contributors).
