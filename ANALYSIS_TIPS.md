# How to Record, View, and Draw Conclusions from Model Errors

A short guide for seeing trends across model errors and turning them into conclusions.

---

## 1. Record your findings in one place

- **Keep a simple “research log”** (e.g. `heart_analysis_notes.md` or a doc):
  - Date, what you ran (e.g. “heart_error_analysis.py with default CSV”).
  - One or two sentences: “TabPFN had N errors; most were when true label = 1.”
  - Any pattern you notice: “Errors tend to have high `oldpeak`” or “CatBoost and XGBoost often agree when they’re wrong.”
- **Use the CSVs the script writes** (e.g. `heart_tabpfn_errors.csv`) as your “source of truth” for which rows failed. Open them in Excel/Google Sheets to sort by a column (e.g. `age`, `chol`) and see if errors cluster.

---

## 2. See trends across models (what to look at first)

After you run the script, use these in order:

1. **Summary table (top of script output)**  
   - Error counts and error rates per model.  
   - **Trend:** Which model fails most often on this dataset?

2. **Errors by true label**  
   - “When the true answer was 0 (no disease), how many errors? When it was 1 (disease)?”  
   - **Trend:** Do errors cluster on one class (e.g. more false positives vs false negatives)?

3. **Disagreement matrix**  
   - Who was right when someone was wrong? (e.g. “TabPFN correct, CatBoost wrong” vs “CatBoost correct, TabPFN wrong”).  
   - **Trend:** In disagreements, does one model usually win, or do they fail on different kinds of rows?

4. **Feature summaries for error rows vs correct rows**  
   - The script prints mean (and optionally median) of each feature for “model wrong” vs “model right”.  
   - **Trend:** Do error rows have higher/lower `age`, `chol`, `oldpeak`, etc.? That suggests those features might be related to where the model struggles.

---

## 3. Turn trends into conclusions and ideas

- **One trend → one sentence.**  
  Example: “TabPFN makes more errors when true label is 1” or “Error rows have higher average `oldpeak` than correct rows.”

- **Compare across models.**  
  Example: “When TabPFN is wrong, CatBoost is often right, and those rows tend to have …” That becomes a candidate explanation (e.g. “TabPFN may be underfitting the disease class” or “Boosting handles high‑oldpeak cases better”).

- **One idea per dataset, then compare datasets.**  
  For heart, write 1–3 short conclusions. Later, when you run the same pipeline on pima or arrhythmia, check if the same kind of pattern appears (e.g. “errors on minority class”) or not. That becomes a “when does this happen?” story.

- **Keep a small “hypotheses” list.**  
  - Hypothesis: “TabPFN’s errors concentrate on rows with extreme feature X.”  
  - Evidence: “Mean X in error rows = …, in correct rows = …; I looked at the CSVs and …”  
  - Conclusion: “Supported” / “Not supported” / “Unclear, need to check …”

---

## 4. Practical workflow

1. Run the script once; read the **summary** and **disagreement matrix** at the top.
2. Open the saved error CSVs; sort by 2–3 features you care about (e.g. `age`, `chol`, `oldpeak`) and see if error rows cluster.
3. In your notes, write: (a) 2–3 trends, (b) 1–2 possible explanations, (c) one thing you’d check next (e.g. “same analysis on pima” or “plot age vs oldpeak for errors”).
4. Repeat for another dataset or another model and compare.

You don’t need fancy tools—the script’s summary tables plus the CSVs and a short written log are enough to record and see trends and move toward conclusions.
