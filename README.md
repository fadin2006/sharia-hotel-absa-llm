# Sharia hotel reviews: aspect-based sentiment analysis with LLMs and cost-optimised learning

Project page: `docs/index.html` (GitHub Pages) · Video walkthrough: `video/` · Status: **in development** · Final results are confidential and still under review for improvement; this repository shows methods, the standard and demos.

## What the project does
Guests write about more than rooms and breakfast. In Sharia-compliant (Muslim-friendly) hotels they also write about prayer rooms, halal food, ablution areas, prayer-time help and privacy. This project turns those reviews into:
1. **Aspects** (what the guest talks about) and **sentiment per aspect** (how they feel),
2. **Syariah relevance** with 13 defined subaspects, detected with cost-sensitive learning,
3. **Decisions**: which improvements to fund within a budget, then tracking whether sentiment changes.

## Pipeline
| Step | Method | Status |
|---|---|---|
| 1. Data collection | Selenium scraper for Google Maps reviews (the Places API returns only 5 reviews per hotel); first 22,370 reviews of 16 hotels; current corpus 67,917 cleaned comments from 82 hotels; registry of 150 hotels in 46 countries | done; registry prepared |
| 2. Cleaning | normalisation, spell-checking, stop words and negations inside a scikit-learn `Pipeline` | done |
| 3. Aspect discovery | BERTopic (sentence-transformer embeddings, c-TF-IDF) and LDA with coherence-based tuning | done; topic names under review |
| 4. Sentiment labels | VADER baseline vs stars; k-means (TF-IDF) selects representative comments for manual labels; staged labelling rounds 40 → 200 → 1,000 → 5,000 → 25,000; earlier weighted vote of VADER, TextBlob, Flair and transformers | in progress |
| 5. Classifiers | SVM and BiLSTM, SMOTE, 10-fold CV, Wilcoxon test | being re-run on a leakage-free split |
| 6. Syariah relevance | rule screening (454 provisional relevant reviews), cost-sensitive SVM with a 15-model weight sweep | screening done; training awaits annotations |
| 7. **LLM-based ABSA** | schema-constrained LLM annotation with evidence spans and self-consistency (`src/llm_absa.py`) | **in development** |
| 8. Decision layer | budget-constrained selection of improvements (`src/budget_optimizer.py`) | method demo |

## Standards followed for LLM-based sentiment analysis
1. **Task definition from the ABSA benchmarks:** aspect category + polarity per review, as in SemEval-2014 Task 4 and SemEval-2016 Task 5 (Pontiki et al., 2014; 2016), extended with the project's 13 Syariah subaspects (`CODEBOOK` v0.1.0).
2. **Constrained output:** the LLM must return JSON with a fixed aspect list and polarity set; answers that fail the schema are dropped, not repaired.
3. **Evidence required:** every aspect needs an exact text span from the review, so each label can be audited. A hotel name or the word "Syariah" alone is not evidence.
4. **Reproducibility:** fixed prompt and few-shot examples in code, temperature 0, model name and version logged, k-sample self-consistency with an agreement score.
5. **Human gold standard first:** two independent reviewers annotate a 325-review pilot (train 193 / validation 68 / test 64), disagreements adjudicated, agreement reported with Cohen's kappa. No accuracy is claimed before that.
6. **Leakage control:** whole reviews and identical texts stay in one split; hotel-held-out testing; the test set stays sealed until prompts, thresholds and weights are frozen.
7. **Metrics that match the decision:** macro-F1 and per-aspect precision/recall, plus **expected error cost** with explicit false-positive and false-negative costs.
8. **Baselines:** the LLM is compared with the lexicon, transformer and SVM/BiLSTM models of steps 4–5 on the same split (cf. Zhang et al., 2023, on LLM sentiment benchmarks).
9. **Documentation:** a datasheet for the data and a model card for each model (Gebru et al., 2021; Mitchell et al., 2019); reviewer names and IDs are not published.

## Cost-optimised weighted learning
Errors do not cost the same. Missing a halal-compliance complaint may cost a hotel more than a false alarm. The rare class gets a weight `w`, and `w` is chosen by the lowest **out-of-fold error cost** `FP_COST·FP + FN_COST·FN`, with the same costs for every candidate (`src/cost_weighting.py`, grid 1–20). The weights can be set for each use case: risk monitoring (missed negatives costly) or alerting (false alarms costly). For markets the same idea scores a headline such as "OPEC+ signals deeper cuts as demand outlook weakens" as a bullish supply signal and a bearish demand signal, weighted by the cost of a wrong call.

## Run the demos
```bash
pip install -r requirements.txt
python src/llm_absa.py          # offline demo with stored LLM answers (no API key)
python src/cost_weighting.py    # weight sweep on SYNTHETIC data, shows the mechanism only
python src/budget_optimizer.py  # knapsack plan with ILLUSTRATIVE costs and gains
```
To use a real LLM, pass any chat function `chat(messages) -> str` to `annotate()`.

## Status and honesty notes
- Ongoing research towards a journal article.
- Earlier SVM/BiLSTM scores used a split that leaked data and are **not reported**. Human validation is pending, so the repository shows methods and demos, not accuracy claims.
- The demo outputs are from stored example answers, synthetic data and illustrative numbers, as labelled.
- The review corpus is not redistributed (platform terms and reviewer privacy).

## References
- Pontiki, M., et al. (2014). SemEval-2014 Task 4: Aspect Based Sentiment Analysis. *SemEval 2014*. https://aclanthology.org/S14-2004
- Pontiki, M., et al. (2016). SemEval-2016 Task 5: Aspect Based Sentiment Analysis. *SemEval 2016*, 19–30. https://aclanthology.org/S16-1002
- Grootendorst, M. (2022). BERTopic: Neural topic modeling with a class-based TF-IDF procedure. arXiv:2203.05794.
- Zhang, W., Deng, Y., Liu, B., Pan, S. J., & Bing, L. (2023). Sentiment analysis in the era of large language models: A reality check. arXiv:2305.15005.
- Mitchell, M., et al. (2019). Model cards for model reporting. *FAT\* 2019*. https://doi.org/10.1145/3287560.3287596
- Gebru, T., et al. (2021). Datasheets for datasets. *Communications of the ACM*, 64(12). https://doi.org/10.1145/3458723
- Jan, B., Andriansyah, A., Muna, M. F., & Aljamaan, H. (2025). A survey of sentiment analysis in halal tourism using machine learning and lexicon approaches. *Engineering Headway*, 27, 825–844. https://doi.org/10.4028/p-dv2yrq
