# 50 reproducible pipeline experiments

These are 50 experiment configurations, not 50 autonomous clinical systems. Every pipeline predicts the pre-specified respiratory-support escalation outcome and uses the same patient-level split, prediction timestamp, leakage policy, calibration assessment, subgroup analysis, and safety review. No pipeline prescribes medication.

## A. Baselines and structured data

1. Majority-class prevalence baseline.
2. Logistic regression using age, sex, and history only.
3. Logistic regression using first ambulance vital signs.
4. Logistic regression using vital-sign trends during the first 10 minutes.
5. Random forest using history and first observations.
6. Gradient boosting using structured ambulance variables.
7. Explainable generalized additive model using structured variables.
8. Decision tree baseline with maximum depth selected by validation.
9. Calibrated logistic regression with class weighting.
10. Structured model with missingness indicators and no imputation-only assumptions.

## B. History and clinical context

11. History-only COPD/asthma/heart-failure model.
12. History plus prior NIV/intubation and home oxygen.
13. History plus prior ICU respiratory-support episodes.
14. History plus smoking, allergies, and home medications.
15. History plus chief complaint and scene context.
16. Full history model with interpretable coefficients.
17. History ablation: remove COPD variables.
18. History ablation: remove prior respiratory-support variables.
19. History interaction model: COPD by oxygen requirement.
20. History interaction model: heart failure by B-lines when POCUS exists.

## C. Physiologic monitoring

21. SpO2 and oxygen-device model.
22. Respiratory-rate and work-of-breathing model.
23. Heart-rate and blood-pressure trend model.
24. ECG rhythm summary plus structured observations.
25. Capnography EtCO2 level plus trend model.
26. Capnography waveform-quality and apnea-feature model.
27. ECG plus capnography model.
28. Structured monitoring model with slope, variability, and worst-value features.
29. Structured monitoring model with time-aware recurrent or sequence representation.
30. Monitoring model with treatment-response windows, restricted to post-baseline data in a dynamic analysis.

## D. POCUS and lung sounds

31. Lung POCUS structured findings only.
32. Cardiac POCUS structured findings only.
33. Lung plus cardiac POCUS model.
34. POCUS plus structured ambulance observations.
35. POCUS quality-aware model including operator and image-quality fields.
36. POCUS ablation: remove B-lines and test remaining findings.
37. Clinician-labelled lung-sound model.
38. Lung-sound audio-feature model in secure storage only.
39. Lung sounds plus POCUS model.
40. POCUS and lung-sound missingness-aware model.

## E. Blood gas, intervention, and full multimodal fusion

41. ABG/VBG model with explicit arterial-versus-venous indicator.
42. Blood gas plus lactate/electrolyte model.
43. Blood gas plus structured monitoring model.
44. Full structured early model: history, vitals, ECG, capnography, POCUS, and lung sounds.
45. Full early model plus ABG/VBG where available.
46. Early multimodal late-fusion model with one calibrated submodel per modality.
47. Early multimodal stacked model with out-of-fold predictions.
48. Dynamic multimodal model using repeated observations and intervention response.
49. Missing-modality stress test: remove each modality at inference time.
50. External-validation pipeline on a separate EMS site or later time period.

## Required evaluation for every pipeline

- Patient-level train/validation/test split.
- Temporal holdout where dates are valid and governed.
- AUROC and AUPRC, with confidence intervals.
- Calibration intercept, calibration slope, and calibration plot.
- Sensitivity, specificity, PPV, and NPV at pre-specified thresholds.
- Decision-curve or clinical-utility analysis.
- COPD, asthma, heart-failure, age, sex, and missingness subgroup checks.
- Error review for false negatives and false positives.
- Modality availability and technical-quality reporting.
- No clinical deployment claim without prospective validation and governance approval.

## Recommended execution order

Start with pipelines 1–10, then 21–30, then 31–40, and only after data quality is established run 41–50. The primary comparison should be pipelines 4, 25, 34, 39, 44, 45, 47, 49, and 50. This shows whether the more expensive modalities add clinically meaningful value beyond a transparent vital-sign baseline.
