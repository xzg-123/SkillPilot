# Upstream assets and attribution

SkillPilot is an independent product-experiment portfolio built *on top of*
published research assets. It does not claim authorship of those assets.

## SR-Agents and SRA-Bench

- **Upstream:** [oneal2000/SR-Agents](https://github.com/oneal2000/SR-Agents)
- **Pinned local research checkout used for this work:**
  `277fd8d2bbd7d3b81a5cf4ffa6e87e18c7906e4f`
- **Upstream code license:** MIT, copyright (c) 2026 Weihang Su.
- **Benchmark publisher:** [WeihangSu/SRA-Bench on Hugging Face](https://huggingface.co/datasets/WeihangSu/SRA-Bench)

SR-Agents supplies the baseline retrieval/inference/evaluation toolkit.
SRA-Bench supplies the benchmark instances and the 26,262-skill corpus used
in the frozen experiments. Neither the SR-Agents source tree nor SRA-Bench
data is redistributed by this repository. This avoids misrepresenting the
upstream work as original and leaves data access and any downstream terms with
the publisher. Obtain the current files directly from the upstream links and
observe their repository license, dataset card, and any source-dataset terms.

Please cite the upstream work when using it:

```bibtex
@article{su2026skill,
  title={Skill Retrieval Augmentation for Agentic AI},
  author={Su, Weihang and Long, Jianming and Ai, Qingyao and Tang, Yichen and Wang, Changyue and Tu, Yiteng and Liu, Yiqun},
  journal={arXiv preprint arXiv:2604.24594},
  year={2026}
}
```

## SkillSight

- **Upstream:** [xiaojinying/SkillSight](https://github.com/xiaojinying/SkillSight)
- **Pinned local research checkout used for feasibility work:**
  `0e3ac863a161501a46149c46f59ddf7960e2c71f`

The Phase 4 feasibility exploration used SkillSight as an untouched upstream
retrieval implementation. Its public repository asks users to follow the
licenses and terms of dependencies, models, and datasets; it does not state a
standalone open-source license in its README. Consequently, its source,
vendored SR-Agents copy, data, caches, and model files are deliberately not
included here. The small `phase4/skillsight/adapter.py` integration boundary
and its contracts are original SkillPilot work; they require the upstream
checkout to execute.

## Scope of this repository's MIT license

The root [LICENSE](LICENSE) applies only to original SkillPilot code and
documentation in this repository. It does not relicense any upstream code,
benchmark data, model weights, or other third-party material.
