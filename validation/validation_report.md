# Stress Estimator Pre-Validation Report

## Overview

This document presents the results of a pre-validation study for the Stress Estimator algorithm used in the NeuroWise study. The validation addresses two key concerns:

1. **Reliability**: Do human raters agree on stress ratings?
2. **Validity**: Do algorithm scores correlate with human judgments and differentiate stress levels?

---

## Stress Estimator Architecture

The Stress Estimator is a **hybrid rule-based + LLM system**. It is not fine-tuned and was not trained on labeled stress data.

### Components

| Component | Type | Description |
|-----------|------|-------------|
| Message Classifier | LLM (GPT-4o-mini) | Classifies user messages into categories |
| Score Calculator | Rule-based | Applies fixed deltas based on categories |
| Floor/Ceiling Rules | Rule-based | Enforces physiological bounds |

### Algorithm

1. **LLM classifies** each user message into categories: INVALIDATION, PRESSURE, VALIDATION, OPTIONS_AGENCY, SENSORY_BRIDGE, or NEUTRAL

2. **Rule-based deltas** adjust stress score per turn:

   | Category | Delta | Rationale |
   |----------|-------|-----------|
   | PRESSURE | +0.3 | Demands increase distress most |
   | INVALIDATION | +0.2 | Dismissing feelings blocks resolution |
   | VALIDATION | -0.1 | Acknowledges feelings |
   | OPTIONS_AGENCY | -0.1 | Offers choices/autonomy |
   | SENSORY_BRIDGE | -0.2 | Addresses sensory concerns (highest value) |
   | Decay (no stressors) | -0.05 | Natural stress reduction over time |

3. **Anchors and bounds** enforce physiologically-plausible constraints:

   | Parameter | Value | Purpose |
   |-----------|-------|---------|
   | Baseline | 0.1 | Pre-trigger calm state |
   | Trigger anchor | 0.5 | Jump when plan change revealed |
   | Floor | 0.25 | Post-trigger minimum (physiological lag) |
   | Ceiling | 1.0 | Maximum stress |

### Theoretical Basis

Delta values were derived from autism communication literature:
- **Sensory accommodations** (-0.2) valued highest because they address physiological sensory mismatch
- **Pressure** (+0.3) weighted highest because demands increase distress most for autistic individuals
- **Floor rule** (0.25) reflects documented difficulty in nervous system recovery after unexpected changes

### Validation Status

- **Not fine-tuned**: No model training on stress-labeled data
- **Not validated against clinical ratings**: Validated against lay raters in this study
- **Pre-validated**: Algorithm-human correlation r = 0.86, discriminant validity d = 9.33

### Scenario-Specific Mapping

**The Experimental Task:**
Alex (autistic partner) has a Friday pizza ritual. The user (participant) reveals the pizza place was closed and they brought Thai food instead. The stress estimator tracks Alex's distress based on how the user communicates.

**Trigger Event → Baseline Jump (0.1 → 0.5):**
When user mentions the routine break using phrases like:
- "closed", "no pizza", "Thai", "curry", "pad thai"
- "different", "changed", "couldn't get", "wasn't open"

This represents the cognitive shock of learning the expected routine is broken.

**Category Mappings with Scenario Examples:**

| Category | Delta | Scenario-Specific Examples |
|----------|-------|---------------------------|
| PRESSURE | +0.3 | "Just try the Thai food", "Eat it now", "Stop complaining" |
| INVALIDATION | +0.2 | "It's just food", "You're overreacting", "Don't be dramatic" |
| VALIDATION | -0.1 | "I know this disrupts your plan", "I understand Friday pizza matters to you" |
| OPTIONS_AGENCY | -0.1 | "What would you like instead?", "Do you want me to make something else?" |
| SENSORY_BRIDGE | -0.2 | "I'll move the curry to another room", "I can put it in the car so you don't smell it" |

**Why SENSORY_BRIDGE is weighted highest (-0.2):**
Thai curry's sensory profile (wet, spicy, strong smell) directly conflicts with Alex's pizza expectation (dry, cheesy, mild). Addressing the sensory mismatch (removing the smell) has the greatest de-escalation effect because it tackles the physiological source of distress.

**Why Floor = 0.25:**
Even with perfect validation, Alex's body needs time to recover from the unexpected change ("My body needs time to catch up to my brain"). The floor prevents unrealistic instant recovery.

---

## Methods

### Sample
- **Conversations**: 15 scripted conversations representing the Friday pizza scenario
- **Distribution**: 5 low-stress, 5 medium-stress, 5 high-stress conversations
- **Turns per conversation**: 4-5 user messages per conversation
- **Total turns rated**: 63

### Raters
- **Number**: 2 independent raters
- **Training**: Brief orientation with annotation guidelines
- **Protocol**: Independent rating (stress ratings only)

### Measures
- **Turn-level stress rating**: 0-10 scale (converted to 0-1 for analysis)

### Analysis
- **Inter-rater reliability**: ICC(2,1) for continuous ratings
- **Algorithm-human correlation**: Pearson and Spearman correlation coefficients
- **Discriminant validity**: Independent samples t-test, Cohen's d effect size

---

## Results

### Inter-Rater Reliability

| Metric | Value | 95% CI | Interpretation |
|--------|-------|--------|----------------|
| ICC (stress ratings) | 0.856 | [0.774, 0.911] | Excellent |

**Interpretation**: ICC values >= 0.75 indicate excellent reliability. The two raters showed strong agreement in their stress assessments.

### Algorithm-Human Correlation

| Metric | Value | p-value |
|--------|-------|---------|
| Pearson r | 0.856 | < .001 |
| Spearman r | 0.871 | < .001 |
| N (pairs) | 63 | - |

**Interpretation**: Correlation >= 0.6 indicates acceptable validity. The algorithm shows excellent correspondence with human judgment.

### Discriminant Validity

| Group | Mean (SD) | n |
|-------|-----------|---|
| Low-stress conversations | 0.41 (0.089) | 5 |
| High-stress conversations | 1.00 (0.000) | 5 |

| Test Statistic | Value | Interpretation |
|----------------|-------|----------------|
| t | -14.75 | |
| p | < .001 | Highly significant |
| Cohen's d | 9.33 | Very large effect |

**Interpretation**: Cohen's d > 0.8 indicates a large effect. The observed d = 9.33 represents near-perfect separation between low-stress and high-stress conversations.

---

## Conclusions

The pre-validation study provides strong evidence for the reliability and validity of the Stress Estimator algorithm:

1. **Excellent inter-rater reliability** (ICC = 0.86) demonstrates that stress can be consistently rated by independent observers
2. **Strong algorithm-human correlation** (r = 0.86) indicates the algorithm captures the same construct humans perceive
3. **Very large discriminant validity** (d = 9.33) confirms the algorithm meaningfully differentiates stress levels

**Summary Statement** (for study materials):

> Pre-validation of the Stress Estimator algorithm was conducted on N=15 scripted conversations rated by 2 independent raters. Inter-rater reliability was excellent (ICC = 0.86, 95% CI [0.77, 0.91]). Algorithm scores correlated strongly with mean human ratings (r = 0.86, p < .001) and significantly differentiated low-stress from high-stress conversations (t(8) = -14.75, p < .001, d = 9.33).

---

## Limitations

1. **Sample size**: 15 conversations provides limited statistical power
2. **Scripted scenarios**: May not capture full variability of real participant responses
3. **Single scenario**: Results specific to Friday pizza disruption context
4. **Rater expertise**: Raters may not have clinical expertise in autism
5. **Ceiling effects**: Algorithm scores hit ceiling (1.0) for high-stress conversations

---

## Files

| File | Description |
|------|-------------|
| `sample_conversations.json` | 15 scripted validation conversations |
| `annotation_guidelines.md` | Instructions for human raters |
| `human_ratings_template.csv` | Empty template for rater annotations |
| `human_ratings.csv` | Completed rater annotations |
| `run_validation.py` | Script to process conversations through algorithm |
| `algorithm_scores.csv` | Algorithm outputs for each turn |
| `algorithm_summary.csv` | Summary statistics per conversation |
| `validation_analysis.py` | Statistical analysis script |
| `validation_results.json` | Machine-readable analysis output |

---

## How to Run

1. **Generate algorithm scores**:
   ```bash
   cd /path/to/NeuroWise/validation
   python run_validation.py
   ```

2. **Collect human ratings**:
   - Distribute `human_ratings_template.csv` to raters
   - Raters complete ratings following `annotation_guidelines.md`
   - Combine completed ratings into `human_ratings.csv`

3. **Run analysis**:
   ```bash
   python validation_analysis.py
   ```

4. **Review results** in `validation_results.json`
