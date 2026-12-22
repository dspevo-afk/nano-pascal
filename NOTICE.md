# Provenance and terms

This repository combines two upstream projects. Preserve both notices when redistributing.

- [Strata](https://github.com/Niko1221/Strata) by Niko1221 and the Strata contributors. See [LICENSE-Strata](LICENSE-Strata) for the MIT terms. The reference tree for the patch was the Strata archive identified as a4ef6f0 from [RubenTorney/Strata](https://github.com/RubenTorney/Strata).
- [P100 Strata Special Kernels](https://github.com/zzzprojectpage/P100-Strata-Special-Kernels/tree/main/nemochonk-95b-ud-q4-k-xl) by zzzprojectpage. Its Q4 bundle supplied the Pascal kernel work and related engine modifications. See [LICENSE](LICENSE) for the full MITNC-1.0 terms. Section 2 applies to derivative work, including benchmarks. This is a custom license with an exclusion covering Anthropic and other defined parties.

The combined distribution and local modifications are provided subject to LICENSE. Original MIT rights in the upstream Strata code remain intact. The combined patch includes both upstream Pascal work and local tuning. The local changes include four-lane scheduling, cache handling, GPU dispatch and pipeline changes. This is an independent community build.

The bundled draft-65536.bin contains a little-endian uint32 count followed by 65,536 unique uint32 Tekken token indices. The ranking used local code, Python standard library sources and manual pages, with preference for common token IDs. It contains no model tensors or conversation text. Use it only with the matching tokenizer.

The model, tokenizer assets, vision projector and CUDA toolkit are distributed separately under their own terms.
