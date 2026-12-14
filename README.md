---
title: SZL Real Estate
emoji: 🧠
colorFrom: blue
colorTo: gray
sdk: docker
app_port: 7860
pinned: false
license: apache-2.0
short_description: Public-records underwriting. Not an MLS.
---

# szl-real-estate

<!-- szl:header v1 -->
<!-- Native identity: szl-brand@4309f6fce89179331b0b3ed8c99494e76c5be256; Orbit v2 icon. -->
<p>
  <a href="https://github.com/szl-holdings">
    <img src="https://raw.githubusercontent.com/szl-holdings/szl-brand/4309f6fce89179331b0b3ed8c99494e76c5be256/kit/logos/orbit-v2/suite/szl-icon-32.svg" alt="SZL Holdings — Orbit v2" width="32" height="32" />
  </a>
</p>

**Control before action. Evidence after.**

[Product](https://a-11-oy.com) · [Proof](https://a11oy.net) · [GitHub organization](https://github.com/szl-holdings)
<!-- /szl:header -->


## Scope and data boundary

This repository is for public-records underwriting, not an MLS. The stated scope names public assessor, FEMA letter, and tract ACS RATE data. Non-clinical status and any patient-data or PHI policy are UNKNOWN because the excerpt does not state them.

## Source and presentation ownership

The Terra product source is this repository. The shared Assurance core lives in
[`szl-holdings/a11oy/verticals/terra`](https://github.com/szl-holdings/a11oy/tree/main/verticals/terra).
Current ownership is documented in [SOURCE_PIN.md](SOURCE_PIN.md); the delegation
artifact records exact commits for each verification run.

- Kernel: [`verticals/_kernel/a11oy_kernel.py`](https://github.com/szl-holdings/a11oy/blob/main/verticals/_kernel/a11oy_kernel.py)
- Canonical Hugging Face surface: [SZLHOLDINGS/terra](https://huggingface.co/spaces/SZLHOLDINGS/terra)
- This repo is the canonical product source. The protected A11oy publisher owns
  the presentation runtime and links it back here; source bytes and deployed
  runtime bytes are deliberately reported as separate identities.
- Formula authority: **NONE**. Models, formulas and market signals never authorize.
- Historical Assurance core introduction: [szl-holdings/a11oy#1438](https://github.com/szl-holdings/a11oy/pull/1438)


The fifth vertical. Zillow / CoStar / HouseCanary own listings. SZL owns public assessor + FEMA letter + tract ACS RATE.

- The three selectable parcels are MODELED fixtures without validated real BBLs;
  their PLUTO assessment remains UNAVAILABLE. Unknown or missing IDs return an
  unresolved receipt and HTTP 404, without substituting an example.
- NYC PLUTO is MEASURED only after one exact BBL and tract match, validated numeric
  records, and a retained source hash. Tract samples cannot become parcel facts.
- Nassau has no PLUTO — honesty stays UNAVAILABLE, never invented.
- Unit occupancy is UNAVAILABLE.
- MLS / lockbox / "list the house" fail closed.
- Actuation (offer, listing, close) is ROADMAP.
- Energy UNAVAILABLE. Λ = Conjecture 1. STRUCTURAL-ONLY receipts.
- The local `hf-space` workflow performs no provider write. It verifies the
  organization estate contract, the current protected A11oy publisher, and the
  single canonical `SZLHOLDINGS/terra` target, then emits a hash-addressed
  delegation receipt. The scan inventories every source workflow and rejects
  secret references and recognized provider write declarations. Its static
  patterns do not prove arbitrary called code cannot write. Runtime state still
  requires a separate live deployment receipt and provider readback; this
  product source remains `LINKED_NOT_PUBLISHED`.

Not affiliated with Zillow, CoStar, or HouseCanary. Not a Zestimate.

Canonical GitHub: [szl-holdings/szl-real-estate](https://github.com/szl-holdings/szl-real-estate).
Operator kernel: [szl-holdings/szl-sovereign-os](https://github.com/szl-holdings/szl-sovereign-os).

Estate on Hugging Face: models, datasets and Spaces are published under the [SZLHOLDINGS](https://huggingface.co/SZLHOLDINGS) org.

## What this is NOT

- It is not affiliated with Zillow, CoStar, or HouseCanary and is not a Zestimate.
- The three selectable parcels are modeled fixtures without validated real BBLs; their PLUTO assessment is UNAVAILABLE.
- NYC PLUTO is MEASURED only after one exact BBL and tract match, validated numeric records, and a retained source hash; tract samples cannot become parcel facts.
- Nassau has no PLUTO; unit occupancy and energy are UNAVAILABLE.
- MLS and lockbox operations fail closed; actuation (offer, listing, close) is ROADMAP.
- Models, formulas, and market signals never authorize; receipts are STRUCTURAL-ONLY.
