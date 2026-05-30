# NeuroWise

Public code and aggregate materials for the Harvard Data Science Review manuscript:

**Reasoning Responsibly About Communication Breakdowns: An Interpretable Multi-Agent LLM Practice Environment for the Double Empathy Problem**

Albert Tang, Yifan Mo, Jie Li, Yue Su, Mengyuan Zhang, Sander L. Koole, Koen Hindriks, Jiahuan Pei.

NeuroWise is a multi-agent LLM practice environment for neurotypical users. Participants practiced a routine-disruption conversation with a simulated autistic partner named Alex. The NeuroWise condition added a Stress Bar, Interpreter, and Coach; the baseline condition used the partner agent only.

## Layout

- `src/neurowise/`: shared library, including prompts, survey config, stress estimator, and session logger.
- `apps/streamlit_neurowise/`, `apps/streamlit_baseline/`: the two study apps.
- `analysis/`: `compute_aggregates.py` (derives the aggregates from raw data) and `verify_manuscript_numbers.py` (checks the published aggregates against the manuscript).
- `data/aggregate/`: aggregate CSVs and JSON summaries for Tables 1, 2, S1 and the validation results.
- `validation/`: scripted stress-estimator validation corpus and outputs.
- `docs/`: data-sharing statement and study-material notes.

## Data sharing

Participants consented only to confidential research use, so this repository contains no participant-level data: no emails, session identifiers, transcripts, free-text responses, or row-level survey records. Only aggregate outputs, scripted (non-participant) validation materials, and the analysis code are public.

## Running the apps

```bash
pip install -r requirements.txt
export OPENAI_API_KEY="your-key"
streamlit run apps/streamlit_neurowise/app.py    # NeuroWise condition
streamlit run apps/streamlit_baseline/app.py     # baseline condition
```

Use any non-identifying session code when prompted.

## Reproducing the manuscript numbers

```bash
python analysis/verify_manuscript_numbers.py
```

Checks the aggregate files against the values reported in Tables 1, 2, S1, and the in-text statistics (age, Cronbach's α, Figure 2 means, the exploratory Wilcoxon test, the stress-estimator validation summary, and the Mann-Whitney z and r effect sizes).

`analysis/compute_aggregates.py` shows how the aggregates were derived from the raw participant CSVs. The raw CSVs are not distributed (see *Data sharing* above), so the script cannot be run directly from this repository. It is provided as documentation of the analysis pipeline.

## Cite

> Tang, A., Mo, Y., Li, J., Su, Y., Zhang, M., Koole, S. L., Hindriks, K., & Pei, J. (2026). Reasoning responsibly about communication breakdowns: An interpretable multi-agent LLM practice environment for the double empathy problem. *Harvard Data Science Review*. DOI: [to be assigned upon publication]

## License

MIT; see `LICENSE`.
