# Evaluation

Evaluated `output.csv`: 500 cases. Verdict = worst of the three axes (evidence, reasoning, decision). Produced by `code/evaluation/main.py`; no model calls.

| Axis | PASS | WARN | FAIL |
|---|---:|---:|---:|
| evidence | 500 | 0 | 0 |
| reasoning | 464 | 36 | 0 |
| decision | 499 | 1 | 0 |
| **verdict** | **463** | **37** | **0** |

Most common findings:

- 15 × reasoning: writer: copy reference … not in the ad copy; dropped
- 13 × reasoning: writer: rationale sentences with numbers not in the facts dropped …
- 2 × reasoning: writer: creative video uses numbers not in the facts …
- 2 × reasoning: writer: creative cites unknown ads_ad_…; dropped
- 2 × reasoning: writer: reference … is not a segment window; dropped
- 2 × reasoning: writer: creative creative uses numbers not in the facts …
- 2 × reasoning: writer: proposed decision_rule uses numbers not in the facts …
- 1 × reasoning: writer: creative overall uses numbers not in the facts …
- 1 × decision: fallback: invalid decisions: X does not belong to X/X
- 1 × reasoning: writer: copy reference …ll love this Christmas. Wrapped, ready and delivered straight to t
- 1 × reasoning: writer: baseline rationale kept
- 1 × reasoning: writer: creative copy uses numbers not in the facts …

## Sample requests: agreement with the worked plans

The same pipeline run on `sample_marketing_requests.csv` (sample_final.csv), compared with `sample_output.csv`. Sample verdicts: PASS 33, WARN 4, FAIL 0.

| Field | Agree |
|---|---:|
| allocations | 37/37 |
| unallocated | 37/37 |
| metrics | 37/37 |
| analyzed_comparisons | 37/37 |


## Verdicts

### case_36: WARN

Reason: writer: creative overall uses numbers not in the facts ['5,600', '6,160']

- evidence PASS: 6 refs: 6 resolve to this case, 0 after the cutoff; brief retrieved: target.md
- reasoning WARN: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: 1 adjudicated change(s) from the default rules; budget $125: allocated $125, unallocated $0; 44 contract checks

### case_37: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: puma.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $130: allocated $100, unallocated $30; 70 contract checks

### case_38: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: red-bull.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $145: allocated $145, unallocated $0; 46 contract checks

### case_41: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: cadbury.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $135: allocated $135, unallocated $0; 51 contract checks

### case_43: PASS

Reason: all checks passed

- evidence PASS: 6 refs: 6 resolve to this case, 0 after the cutoff; brief retrieved: samsung.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $160: allocated $160, unallocated $0; 45 contract checks

### case_44: WARN

Reason: writer: creative video uses numbers not in the facts ['4,400']; writer: rationale sentences with numbers not in the facts dropped ['4,000', '4,400']

- evidence PASS: 6 refs: 6 resolve to this case, 0 after the cutoff; brief retrieved: barnes-and-noble.md
- reasoning WARN: 3/3 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: 1 adjudicated change(s) from the default rules; budget $125: allocated $125, unallocated $0; 44 contract checks

### case_46: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: fanout.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $135: allocated $135, unallocated $0; 49 contract checks

### case_47: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: fanout.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $135: allocated $135, unallocated $0; 52 contract checks

### case_48: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: ramp.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $130: allocated $130, unallocated $0; 52 contract checks

### case_49: PASS

Reason: all checks passed

- evidence PASS: 9 refs: 9 resolve to this case, 0 after the cutoff; brief retrieved: amul.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $150: allocated $150, unallocated $0; 51 contract checks

### case_50: PASS

Reason: all checks passed

- evidence PASS: 11 refs: 11 resolve to this case, 0 after the cutoff; brief retrieved: ikea.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s); request prices a test
- decision PASS: 6 adjudicated change(s) from the default rules; budget $166: allocated $115, unallocated $51; 76 contract checks

### case_52: WARN

Reason: writer: copy reference 'The caption change is the only variation between arms in the completed A/B test' not in the ad copy; dropped

- evidence PASS: 12 refs: 12 resolve to this case, 0 after the cutoff; brief retrieved: amul.md
- reasoning WARN: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $150: allocated $150, unallocated $0; 60 contract checks

### case_54: WARN

Reason: writer: rationale sentences with numbers not in the facts dropped ['11']

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: samsung.md
- reasoning WARN: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $160: allocated $71, unallocated $89; 49 contract checks

### case_55: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: nvidia.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $120: allocated $60, unallocated $60; 53 contract checks

### case_57: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: att.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $145: allocated $145, unallocated $0; 49 contract checks

### case_58: PASS

Reason: all checks passed

- evidence PASS: 12 refs: 12 resolve to this case, 0 after the cutoff; brief retrieved: linkedin.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 62 contract checks

### case_59: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: chagee.md
- reasoning PASS: 2/2 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $135: allocated $0, unallocated $135; 38 contract checks

### case_60: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: amul.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $150: allocated $150, unallocated $0; 50 contract checks

### case_61: WARN

Reason: writer: copy reference 'Copy currently reads “Want to see how Battle Royale works? Eligible adults can open the DraftKings fantasy app and explore the format.”' not in the ad copy; dropped

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: draftkings.md
- reasoning WARN: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $140: allocated $140, unallocated $0; 48 contract checks

### case_62: PASS

Reason: all checks passed

- evidence PASS: 9 refs: 9 resolve to this case, 0 after the cutoff; brief retrieved: cursor.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $125: allocated $62, unallocated $63; 54 contract checks

### case_63: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: att.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $145: allocated $62, unallocated $83; 49 contract checks

### case_64: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: linkedin.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 49 contract checks

### case_65: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: fanout.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $135: allocated $135, unallocated $0; 48 contract checks

### case_67: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: bose.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $155: allocated $155, unallocated $0; 47 contract checks

### case_68: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: nike.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 51 contract checks

### case_70: PASS

Reason: all checks passed

- evidence PASS: 6 refs: 6 resolve to this case, 0 after the cutoff; brief retrieved: nike.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 44 contract checks

### case_71: PASS

Reason: all checks passed

- evidence PASS: 11 refs: 11 resolve to this case, 0 after the cutoff; brief retrieved: jbl.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $150: allocated $150, unallocated $0; 60 contract checks

### case_72: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: flipkart.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 52 contract checks

### case_73: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: cursor.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 52 contract checks

### case_74: PASS

Reason: all checks passed

- evidence PASS: 6 refs: 6 resolve to this case, 0 after the cutoff; brief retrieved: hersheys.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $160: allocated $160, unallocated $0; 44 contract checks

### case_75: WARN

Reason: writer: copy reference 'AI costs.' not in the ad copy; dropped

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: ramp.md
- reasoning WARN: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: 2 adjudicated change(s) from the default rules; budget $130: allocated $0, unallocated $130; 38 contract checks

### case_76: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: cadbury.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $135: allocated $135, unallocated $0; 47 contract checks

### case_77: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: nvidia.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 52 contract checks

### case_78: PASS

Reason: all checks passed

- evidence PASS: 9 refs: 9 resolve to this case, 0 after the cutoff; brief retrieved: nike.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: 1 adjudicated change(s) from the default rules; budget $125: allocated $125, unallocated $0; 56 contract checks

### case_80: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: stripe.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 2 proposed test(s)
- decision PASS: budget $140: allocated $140, unallocated $0; 56 contract checks

### case_81: PASS

Reason: all checks passed

- evidence PASS: 6 refs: 6 resolve to this case, 0 after the cutoff; brief retrieved: bose.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $155: allocated $155, unallocated $0; 45 contract checks

### case_82: PASS

Reason: all checks passed

- evidence PASS: 9 refs: 9 resolve to this case, 0 after the cutoff; brief retrieved: cursor.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 63 contract checks

### case_83: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: renault.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $155: allocated $77, unallocated $78; 52 contract checks

### case_85: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: puma.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $130: allocated $130, unallocated $0; 53 contract checks

### case_86: PASS

Reason: all checks passed

- evidence PASS: 11 refs: 11 resolve to this case, 0 after the cutoff; brief retrieved: hersheys.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $160: allocated $160, unallocated $0; 60 contract checks

### case_87: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: starbucks.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $130: allocated $65, unallocated $65; 48 contract checks

### case_88: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: ikea.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s); request prices a test
- decision PASS: 3 adjudicated change(s) from the default rules; budget $166: allocated $149, unallocated $17; 76 contract checks

### case_89: PASS

Reason: all checks passed

- evidence PASS: 9 refs: 9 resolve to this case, 0 after the cutoff; brief retrieved: dailyobjects.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $150: allocated $150, unallocated $0; 55 contract checks

### case_90: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: target.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 48 contract checks

### case_91: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: fanout.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s); request prices a test
- decision PASS: 1 adjudicated change(s) from the default rules; budget $174: allocated $147, unallocated $27; 75 contract checks

### case_93: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: apple.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: 1 adjudicated change(s) from the default rules; budget $155: allocated $155, unallocated $0; 58 contract checks

### case_94: PASS

Reason: all checks passed

- evidence PASS: 9 refs: 9 resolve to this case, 0 after the cutoff; brief retrieved: amul.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $150: allocated $150, unallocated $0; 51 contract checks

### case_99: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: red-bull.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $145: allocated $145, unallocated $0; 49 contract checks

### case_100: PASS

Reason: all checks passed

- evidence PASS: 12 refs: 12 resolve to this case, 0 after the cutoff; brief retrieved: hersheys.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $160: allocated $160, unallocated $0; 79 contract checks

### case_101: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: chagee.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: 1 adjudicated change(s) from the default rules; budget $135: allocated $135, unallocated $0; 51 contract checks

### case_102: PASS

Reason: all checks passed

- evidence PASS: 6 refs: 6 resolve to this case, 0 after the cutoff; brief retrieved: starbucks.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $130: allocated $130, unallocated $0; 45 contract checks

### case_103: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: ramp.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: 1 adjudicated change(s) from the default rules; budget $130: allocated $108, unallocated $22; 51 contract checks

### case_106: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: jbl.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $150: allocated $150, unallocated $0; 51 contract checks

### case_107: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: samsung.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $160: allocated $160, unallocated $0; 57 contract checks

### case_109: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: fanout.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $135: allocated $67, unallocated $68; 56 contract checks

### case_111: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: github.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $130: allocated $130, unallocated $0; 47 contract checks

### case_112: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: flipkart.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 52 contract checks

### case_113: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: fanout.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s); request prices a test
- decision PASS: 1 adjudicated change(s) from the default rules; budget $174: allocated $109, unallocated $65; 75 contract checks

### case_114: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: amazon.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $160: allocated $160, unallocated $0; 47 contract checks

### case_115: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: target.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 49 contract checks

### case_116: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: amul.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $150: allocated $150, unallocated $0; 48 contract checks

### case_117: PASS

Reason: all checks passed

- evidence PASS: 12 refs: 12 resolve to this case, 0 after the cutoff; brief retrieved: cadbury.md
- reasoning PASS: 8/8 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $135: allocated $135, unallocated $0; 73 contract checks

### case_118: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: apple.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $155: allocated $77, unallocated $78; 47 contract checks

### case_119: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: ramp.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $130: allocated $65, unallocated $65; 52 contract checks

### case_121: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: nike.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s); request prices a test
- decision PASS: 2 adjudicated change(s) from the default rules; budget $184: allocated $122, unallocated $62; 73 contract checks

### case_122: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: chagee.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s); request prices a test
- decision PASS: budget $176: allocated $139, unallocated $37; 75 contract checks

### case_123: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: chagee.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $135: allocated $135, unallocated $0; 51 contract checks

### case_124: WARN

Reason: writer: creative cites unknown ads_ad_114; dropped; writer: creative cites unknown ads_ad_113; dropped

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: lovable.md
- reasoning WARN: 3/3 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $145: allocated $72, unallocated $73; 51 contract checks

### case_126: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: lovable.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $145: allocated $145, unallocated $0; 58 contract checks

### case_127: WARN

Reason: fallback: invalid decisions: ad-limit_795 does not belong to scope_1122/ad_197

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: att.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision WARN: budget $145: allocated $145, unallocated $0; 58 contract checks

### case_128: WARN

Reason: writer: copy reference 'Added an opening line to the existing ad copy in the treatment arm' not in the ad copy; dropped

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: target.md
- reasoning WARN: 3/3 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 52 contract checks

### case_129: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: postman.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $140: allocated $70, unallocated $70; 49 contract checks

### case_131: WARN

Reason: writer: copy reference 'When you give a Garmin, they get new ways to track their health and wellness. And new reasons for holiday joy. Garmin fēnix 8 Smartwatch. Save $250.' not in the ad copy; dropped

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: target.md
- reasoning WARN: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 48 contract checks

### case_132: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: target.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 49 contract checks

### case_133: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: ramp.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $130: allocated $130, unallocated $0; 49 contract checks

### case_134: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: cadbury.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $135: allocated $135, unallocated $0; 51 contract checks

### case_135: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: fanout.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $135: allocated $135, unallocated $0; 47 contract checks

### case_138: PASS

Reason: all checks passed

- evidence PASS: 11 refs: 11 resolve to this case, 0 after the cutoff; brief retrieved: cadbury.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s); request prices a test
- decision PASS: 5 adjudicated change(s) from the default rules; budget $181: allocated $135, unallocated $46; 76 contract checks

### case_139: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: samsung.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $160: allocated $80, unallocated $80; 48 contract checks

### case_140: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: lovable.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $145: allocated $145, unallocated $0; 49 contract checks

### case_141: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: chagee.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $135: allocated $135, unallocated $0; 47 contract checks

### case_142: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: hersheys.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $160: allocated $160, unallocated $0; 49 contract checks

### case_143: WARN

Reason: writer: copy reference 'Copy line "Check the starter workflow before you publish."' not in the ad copy; dropped

- evidence PASS: 9 refs: 9 resolve to this case, 0 after the cutoff; brief retrieved: lovable.md
- reasoning WARN: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $145: allocated $145, unallocated $0; 62 contract checks

### case_145: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: nike.md
- reasoning PASS: 2/2 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $125: allocated $0, unallocated $125; 38 contract checks

### case_147: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: ramp.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $130: allocated $130, unallocated $0; 47 contract checks

### case_148: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: nvidia.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $60, unallocated $60; 50 contract checks

### case_149: PASS

Reason: all checks passed

- evidence PASS: 6 refs: 6 resolve to this case, 0 after the cutoff; brief retrieved: linkedin.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 45 contract checks

### case_150: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: barnes-and-noble.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $125: allocated $97, unallocated $28; 71 contract checks

### case_151: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: bose.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $155: allocated $155, unallocated $0; 47 contract checks

### case_152: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: dailyobjects.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $150: allocated $150, unallocated $0; 49 contract checks

### case_153: WARN

Reason: writer: rationale sentences with numbers not in the facts dropped ['72']

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: ramp.md
- reasoning WARN: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s); request prices a test
- decision PASS: 2 adjudicated change(s) from the default rules; budget $196: allocated $153, unallocated $43; 73 contract checks

### case_155: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: bose.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $155: allocated $155, unallocated $0; 47 contract checks

### case_156: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: target.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $125: allocated $97, unallocated $28; 71 contract checks

### case_157: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: puma.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $130: allocated $130, unallocated $0; 49 contract checks

### case_158: PASS

Reason: all checks passed

- evidence PASS: 6 refs: 6 resolve to this case, 0 after the cutoff; brief retrieved: bose.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: 1 adjudicated change(s) from the default rules; budget $155: allocated $155, unallocated $0; 45 contract checks

### case_160: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: cadbury.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $135: allocated $135, unallocated $0; 51 contract checks

### case_161: PASS

Reason: all checks passed

- evidence PASS: 11 refs: 11 resolve to this case, 0 after the cutoff; brief retrieved: nike.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 59 contract checks

### case_162: PASS

Reason: all checks passed

- evidence PASS: 9 refs: 9 resolve to this case, 0 after the cutoff; brief retrieved: renault.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: 1 adjudicated change(s) from the default rules; budget $155: allocated $155, unallocated $0; 52 contract checks

### case_164: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: ikea.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: 2 adjudicated change(s) from the default rules; budget $120: allocated $120, unallocated $0; 47 contract checks

### case_165: PASS

Reason: all checks passed

- evidence PASS: 9 refs: 9 resolve to this case, 0 after the cutoff; brief retrieved: cursor.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 63 contract checks

### case_166: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: lovable.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $145: allocated $145, unallocated $0; 51 contract checks

### case_168: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: att.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $145: allocated $72, unallocated $73; 51 contract checks

### case_169: PASS

Reason: all checks passed

- evidence PASS: 12 refs: 12 resolve to this case, 0 after the cutoff; brief retrieved: nvidia.md
- reasoning PASS: 8/8 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 73 contract checks

### case_170: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: stripe.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $140: allocated $140, unallocated $0; 51 contract checks

### case_171: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: red-bull.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $145: allocated $145, unallocated $0; 47 contract checks

### case_172: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: renault.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $155: allocated $77, unallocated $78; 52 contract checks

### case_173: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: red-bull.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $145: allocated $145, unallocated $0; 49 contract checks

### case_175: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: github.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $130: allocated $130, unallocated $0; 50 contract checks

### case_176: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: samsung.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $160: allocated $160, unallocated $0; 52 contract checks

### case_177: PASS

Reason: all checks passed

- evidence PASS: 6 refs: 6 resolve to this case, 0 after the cutoff; brief retrieved: barnes-and-noble.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 45 contract checks

### case_178: PASS

Reason: all checks passed

- evidence PASS: 12 refs: 12 resolve to this case, 0 after the cutoff; brief retrieved: nvidia.md
- reasoning PASS: 8/8 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 72 contract checks

### case_179: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: target.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 46 contract checks

### case_180: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: barnes-and-noble.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 49 contract checks

### case_182: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: ramp.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s); request prices a test
- decision PASS: 2 adjudicated change(s) from the default rules; budget $196: allocated $133, unallocated $63; 75 contract checks

### case_183: PASS

Reason: all checks passed

- evidence PASS: 12 refs: 12 resolve to this case, 0 after the cutoff; brief retrieved: barnes-and-noble.md
- reasoning PASS: 8/8 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 74 contract checks

### case_184: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: renault.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $155: allocated $155, unallocated $0; 54 contract checks

### case_188: PASS

Reason: all checks passed

- evidence PASS: 9 refs: 9 resolve to this case, 0 after the cutoff; brief retrieved: dailyobjects.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $150: allocated $150, unallocated $0; 52 contract checks

### case_189: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: github.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $130: allocated $130, unallocated $0; 47 contract checks

### case_190: PASS

Reason: all checks passed

- evidence PASS: 9 refs: 9 resolve to this case, 0 after the cutoff; brief retrieved: chagee.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $135: allocated $135, unallocated $0; 53 contract checks

### case_191: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: jbl.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $150: allocated $75, unallocated $75; 48 contract checks

### case_192: WARN

Reason: writer: reference 'segment 00:31–00:33 of delivery_2073' is not a segment window; dropped

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: jbl.md
- reasoning WARN: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $150: allocated $150, unallocated $0; 57 contract checks

### case_193: PASS

Reason: all checks passed

- evidence PASS: 9 refs: 9 resolve to this case, 0 after the cutoff; brief retrieved: chagee.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $135: allocated $135, unallocated $0; 53 contract checks

### case_195: PASS

Reason: all checks passed

- evidence PASS: 11 refs: 11 resolve to this case, 0 after the cutoff; brief retrieved: hersheys.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $160: allocated $150, unallocated $10; 77 contract checks

### case_196: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: amazon.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $160: allocated $160, unallocated $0; 53 contract checks

### case_197: WARN

Reason: writer: creative creative uses numbers not in the facts ['20']; writer: rationale sentences with numbers not in the facts dropped ['20']

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: renault.md
- reasoning WARN: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $155: allocated $69, unallocated $86; 48 contract checks

### case_198: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: amazon.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $160: allocated $160, unallocated $0; 49 contract checks

### case_199: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: barnes-and-noble.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 47 contract checks

### case_200: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: amazon.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $160: allocated $160, unallocated $0; 54 contract checks

### case_201: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: samsung.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $160: allocated $115, unallocated $45; 71 contract checks

### case_202: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: target.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 47 contract checks

### case_205: PASS

Reason: all checks passed

- evidence PASS: 11 refs: 11 resolve to this case, 0 after the cutoff; brief retrieved: draftkings.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $140: allocated $140, unallocated $0; 75 contract checks

### case_207: PASS

Reason: all checks passed

- evidence PASS: 11 refs: 11 resolve to this case, 0 after the cutoff; brief retrieved: linkedin.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 68 contract checks

### case_208: PASS

Reason: all checks passed

- evidence PASS: 12 refs: 12 resolve to this case, 0 after the cutoff; brief retrieved: att.md
- reasoning PASS: 8/8 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $145: allocated $145, unallocated $0; 73 contract checks

### case_209: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: ramp.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $130: allocated $130, unallocated $0; 47 contract checks

### case_210: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: cursor.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $125: allocated $62, unallocated $63; 51 contract checks

### case_211: PASS

Reason: all checks passed

- evidence PASS: 12 refs: 12 resolve to this case, 0 after the cutoff; brief retrieved: barnes-and-noble.md
- reasoning PASS: 8/8 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 73 contract checks

### case_212: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: bose.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $155: allocated $112, unallocated $43; 71 contract checks

### case_213: WARN

Reason: writer: copy reference 'Schedule a test post\nOpen the scheduled post preview\nScheduling checklist' not in the ad copy; dropped

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: fanout.md
- reasoning WARN: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $135: allocated $135, unallocated $0; 49 contract checks

### case_214: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: flipkart.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 49 contract checks

### case_215: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: amazon.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $160: allocated $160, unallocated $0; 49 contract checks

### case_216: PASS

Reason: all checks passed

- evidence PASS: 11 refs: 11 resolve to this case, 0 after the cutoff; brief retrieved: samsung.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $160: allocated $160, unallocated $0; 60 contract checks

### case_217: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: linkedin.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 49 contract checks

### case_218: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: amazon.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $160: allocated $160, unallocated $0; 47 contract checks

### case_219: WARN

Reason: writer: copy reference 'Original caption copy' not in the ad copy; dropped; writer: copy reference 'Current caption copy includes the added line; revert to original.' not in the ad copy; dropped

- evidence PASS: 11 refs: 11 resolve to this case, 0 after the cutoff; brief retrieved: starbucks.md
- reasoning WARN: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $130: allocated $130, unallocated $0; 58 contract checks

### case_221: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: github.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $130: allocated $130, unallocated $0; 65 contract checks

### case_222: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: barnes-and-noble.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 54 contract checks

### case_224: PASS

Reason: all checks passed

- evidence PASS: 11 refs: 11 resolve to this case, 0 after the cutoff; brief retrieved: puma.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $130: allocated $120, unallocated $10; 75 contract checks

### case_225: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: amul.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $150: allocated $75, unallocated $75; 49 contract checks

### case_226: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: renault.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $155: allocated $155, unallocated $0; 50 contract checks

### case_227: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: bose.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $155: allocated $77, unallocated $78; 48 contract checks

### case_228: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: lovable.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $145: allocated $145, unallocated $0; 58 contract checks

### case_229: WARN

Reason: writer: copy reference '"Find something they\'ll love this Christmas. Wrapped, ready and delivered straight to their door. Gifts they\'ll actually love..."' not in the ad copy; dropped

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: cadbury.md
- reasoning WARN: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $135: allocated $135, unallocated $0; 48 contract checks

### case_231: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: postman.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $140: allocated $140, unallocated $0; 46 contract checks

### case_232: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: chagee.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $135: allocated $67, unallocated $68; 57 contract checks

### case_233: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: att.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s); request prices a test
- decision PASS: 1 adjudicated change(s) from the default rules; budget $215: allocated $171, unallocated $44; 75 contract checks

### case_234: PASS

Reason: all checks passed

- evidence PASS: 12 refs: 12 resolve to this case, 0 after the cutoff; brief retrieved: lovable.md
- reasoning PASS: 8/8 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $145: allocated $145, unallocated $0; 73 contract checks

### case_235: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: ramp.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $130: allocated $65, unallocated $65; 51 contract checks

### case_236: PASS

Reason: all checks passed

- evidence PASS: 9 refs: 9 resolve to this case, 0 after the cutoff; brief retrieved: starbucks.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $130: allocated $130, unallocated $0; 55 contract checks

### case_237: PASS

Reason: all checks passed

- evidence PASS: 9 refs: 9 resolve to this case, 0 after the cutoff; brief retrieved: cadbury.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $135: allocated $135, unallocated $0; 52 contract checks

### case_238: PASS

Reason: all checks passed

- evidence PASS: 6 refs: 6 resolve to this case, 0 after the cutoff; brief retrieved: puma.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $130: allocated $130, unallocated $0; 45 contract checks

### case_240: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: cursor.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 52 contract checks

### case_241: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: postman.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: 1 adjudicated change(s) from the default rules; budget $140: allocated $140, unallocated $0; 58 contract checks

### case_242: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: puma.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $130: allocated $130, unallocated $0; 49 contract checks

### case_243: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: bose.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $155: allocated $155, unallocated $0; 47 contract checks

### case_244: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: postman.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $140: allocated $140, unallocated $0; 51 contract checks

### case_245: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: dailyobjects.md
- reasoning PASS: 2/2 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $150: allocated $0, unallocated $150; 38 contract checks

### case_246: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: cursor.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 58 contract checks

### case_247: WARN

Reason: writer: rationale sentences with numbers not in the facts dropped ['12', '13', '17']; writer: baseline rationale kept

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: linkedin.md
- reasoning WARN: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $53, unallocated $67; 49 contract checks

### case_249: WARN

Reason: writer: proposed decision_rule uses numbers not in the facts ['15.00']

- evidence PASS: 11 refs: 11 resolve to this case, 0 after the cutoff; brief retrieved: starbucks.md
- reasoning WARN: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $130: allocated $130, unallocated $0; 58 contract checks

### case_250: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: ramp.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $130: allocated $130, unallocated $0; 52 contract checks

### case_251: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: hersheys.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $160: allocated $160, unallocated $0; 53 contract checks

### case_253: PASS

Reason: all checks passed

- evidence PASS: 6 refs: 6 resolve to this case, 0 after the cutoff; brief retrieved: red-bull.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $145: allocated $145, unallocated $0; 45 contract checks

### case_254: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: hersheys.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $160: allocated $80, unallocated $80; 47 contract checks

### case_255: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: fanout.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $135: allocated $135, unallocated $0; 49 contract checks

### case_256: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: flipkart.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $95, unallocated $25; 71 contract checks

### case_257: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: draftkings.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $140: allocated $140, unallocated $0; 48 contract checks

### case_258: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: stripe.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $140: allocated $105, unallocated $35; 72 contract checks

### case_260: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: nvidia.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $120: allocated $60, unallocated $60; 53 contract checks

### case_261: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: ikea.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $95, unallocated $25; 71 contract checks

### case_263: PASS

Reason: all checks passed

- evidence PASS: 9 refs: 9 resolve to this case, 0 after the cutoff; brief retrieved: fanout.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $135: allocated $67, unallocated $68; 54 contract checks

### case_264: WARN

Reason: writer: copy reference 'Copy field of ad_25' not in the ad copy; dropped

- evidence PASS: 9 refs: 9 resolve to this case, 0 after the cutoff; brief retrieved: postman.md
- reasoning WARN: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $140: allocated $140, unallocated $0; 62 contract checks

### case_265: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: dailyobjects.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $150: allocated $110, unallocated $40; 71 contract checks

### case_266: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: ramp.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $130: allocated $100, unallocated $30; 71 contract checks

### case_267: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: nvidia.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 48 contract checks

### case_268: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: github.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $130: allocated $130, unallocated $0; 58 contract checks

### case_270: PASS

Reason: all checks passed

- evidence PASS: 12 refs: 12 resolve to this case, 0 after the cutoff; brief retrieved: chagee.md
- reasoning PASS: 8/8 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $135: allocated $135, unallocated $0; 74 contract checks

### case_272: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: target.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 47 contract checks

### case_273: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: barnes-and-noble.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 49 contract checks

### case_274: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: ikea.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 48 contract checks

### case_275: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: renault.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $155: allocated $130, unallocated $25; 49 contract checks

### case_276: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: nvidia.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 51 contract checks

### case_277: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: github.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $130: allocated $130, unallocated $0; 49 contract checks

### case_281: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: cursor.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $125: allocated $62, unallocated $63; 50 contract checks

### case_282: WARN

Reason: writer: rationale sentences with numbers not in the facts dropped ['0.1704', '0.2168', '25', '32']

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: dailyobjects.md
- reasoning WARN: 2/2 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $150: allocated $0, unallocated $150; 40 contract checks

### case_283: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: samsung.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $160: allocated $160, unallocated $0; 51 contract checks

### case_285: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: bose.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $155: allocated $155, unallocated $0; 49 contract checks

### case_287: PASS

Reason: all checks passed

- evidence PASS: 9 refs: 9 resolve to this case, 0 after the cutoff; brief retrieved: amul.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $150: allocated $150, unallocated $0; 51 contract checks

### case_288: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: att.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $145: allocated $145, unallocated $0; 49 contract checks

### case_289: PASS

Reason: all checks passed

- evidence PASS: 12 refs: 12 resolve to this case, 0 after the cutoff; brief retrieved: cursor.md
- reasoning PASS: 8/8 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 75 contract checks

### case_290: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: hersheys.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $160: allocated $80, unallocated $80; 49 contract checks

### case_291: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: hersheys.md
- reasoning PASS: 2/2 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $160: allocated $0, unallocated $160; 38 contract checks

### case_293: WARN

Reason: writer: rationale sentences with numbers not in the facts dropped ['15', '6.67']

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: starbucks.md
- reasoning WARN: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 71 contract checks

### case_294: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: att.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $145: allocated $145, unallocated $0; 52 contract checks

### case_295: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: ikea.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 49 contract checks

### case_296: PASS

Reason: all checks passed

- evidence PASS: 6 refs: 6 resolve to this case, 0 after the cutoff; brief retrieved: bose.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: 1 adjudicated change(s) from the default rules; budget $155: allocated $155, unallocated $0; 46 contract checks

### case_297: PASS

Reason: all checks passed

- evidence PASS: 12 refs: 12 resolve to this case, 0 after the cutoff; brief retrieved: hersheys.md
- reasoning PASS: 8/8 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $160: allocated $160, unallocated $0; 73 contract checks

### case_298: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: dailyobjects.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $150: allocated $75, unallocated $75; 47 contract checks

### case_299: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: cursor.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 50 contract checks

### case_300: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: stripe.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $140: allocated $140, unallocated $0; 51 contract checks

### case_302: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: jbl.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $150: allocated $150, unallocated $0; 53 contract checks

### case_303: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: dailyobjects.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $150: allocated $150, unallocated $0; 51 contract checks

### case_304: WARN

Reason: writer: creative copy uses numbers not in the facts ['12']

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: bose.md
- reasoning WARN: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $155: allocated $155, unallocated $0; 49 contract checks

### case_305: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: ikea.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 58 contract checks

### case_306: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: draftkings.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $140: allocated $140, unallocated $0; 49 contract checks

### case_307: WARN

Reason: writer: creative video uses numbers not in the facts ['13']; writer: rationale sentences with numbers not in the facts dropped ['13']

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: samsung.md
- reasoning WARN: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $160: allocated $75, unallocated $85; 49 contract checks

### case_308: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: linkedin.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $55, unallocated $65; 50 contract checks

### case_309: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: apple.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $155: allocated $155, unallocated $0; 47 contract checks

### case_311: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: linkedin.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $60, unallocated $60; 48 contract checks

### case_312: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: red-bull.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $145: allocated $145, unallocated $0; 50 contract checks

### case_313: PASS

Reason: all checks passed

- evidence PASS: 11 refs: 11 resolve to this case, 0 after the cutoff; brief retrieved: amazon.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $160: allocated $160, unallocated $0; 77 contract checks

### case_314: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: github.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $130: allocated $130, unallocated $0; 49 contract checks

### case_315: PASS

Reason: all checks passed

- evidence PASS: 6 refs: 6 resolve to this case, 0 after the cutoff; brief retrieved: jbl.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $150: allocated $150, unallocated $0; 45 contract checks

### case_316: PASS

Reason: all checks passed

- evidence PASS: 11 refs: 11 resolve to this case, 0 after the cutoff; brief retrieved: postman.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $140: allocated $140, unallocated $0; 64 contract checks

### case_317: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: att.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $145: allocated $145, unallocated $0; 52 contract checks

### case_318: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: apple.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $155: allocated $155, unallocated $0; 52 contract checks

### case_319: PASS

Reason: all checks passed

- evidence PASS: 11 refs: 11 resolve to this case, 0 after the cutoff; brief retrieved: apple.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $155: allocated $155, unallocated $0; 75 contract checks

### case_320: PASS

Reason: all checks passed

- evidence PASS: 12 refs: 12 resolve to this case, 0 after the cutoff; brief retrieved: jbl.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $150: allocated $140, unallocated $10; 76 contract checks

### case_322: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: chagee.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $135: allocated $135, unallocated $0; 47 contract checks

### case_323: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: ikea.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: 2 adjudicated change(s) from the default rules; budget $120: allocated $120, unallocated $0; 47 contract checks

### case_325: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: nvidia.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 49 contract checks

### case_326: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: fanout.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $135: allocated $135, unallocated $0; 47 contract checks

### case_327: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: flipkart.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $60, unallocated $60; 48 contract checks

### case_328: PASS

Reason: all checks passed

- evidence PASS: 11 refs: 11 resolve to this case, 0 after the cutoff; brief retrieved: jbl.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $150: allocated $150, unallocated $0; 73 contract checks

### case_329: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: amul.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $150: allocated $150, unallocated $0; 50 contract checks

### case_330: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: cadbury.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $135: allocated $102, unallocated $33; 71 contract checks

### case_331: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: flipkart.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 49 contract checks

### case_332: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: nvidia.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 65 contract checks

### case_333: PASS

Reason: all checks passed

- evidence PASS: 9 refs: 9 resolve to this case, 0 after the cutoff; brief retrieved: amul.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $150: allocated $150, unallocated $0; 63 contract checks

### case_334: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: cadbury.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $135: allocated $102, unallocated $33; 70 contract checks

### case_335: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: dailyobjects.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $150: allocated $75, unallocated $75; 49 contract checks

### case_336: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: draftkings.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $140: allocated $140, unallocated $0; 49 contract checks

### case_337: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: postman.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $140: allocated $140, unallocated $0; 52 contract checks

### case_339: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: barnes-and-noble.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 47 contract checks

### case_340: PASS

Reason: all checks passed

- evidence PASS: 12 refs: 12 resolve to this case, 0 after the cutoff; brief retrieved: lovable.md
- reasoning PASS: 8/8 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $145: allocated $145, unallocated $0; 73 contract checks

### case_342: PASS

Reason: all checks passed

- evidence PASS: 12 refs: 12 resolve to this case, 0 after the cutoff; brief retrieved: chagee.md
- reasoning PASS: 8/8 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $135: allocated $135, unallocated $0; 73 contract checks

### case_343: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: amazon.md
- reasoning PASS: 2/2 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $160: allocated $0, unallocated $160; 38 contract checks

### case_346: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: nike.md
- reasoning PASS: 2/2 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $125: allocated $0, unallocated $125; 38 contract checks

### case_347: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: apple.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $155: allocated $155, unallocated $0; 51 contract checks

### case_348: PASS

Reason: all checks passed

- evidence PASS: 6 refs: 6 resolve to this case, 0 after the cutoff; brief retrieved: dailyobjects.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $150: allocated $150, unallocated $0; 44 contract checks

### case_349: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: postman.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $140: allocated $140, unallocated $0; 48 contract checks

### case_350: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: amazon.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $160: allocated $160, unallocated $0; 49 contract checks

### case_351: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: apple.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $155: allocated $155, unallocated $0; 49 contract checks

### case_352: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: att.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s); request prices a test
- decision PASS: 1 adjudicated change(s) from the default rules; budget $215: allocated $144, unallocated $71; 73 contract checks

### case_353: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: stripe.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $140: allocated $105, unallocated $35; 73 contract checks

### case_354: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: ramp.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $130: allocated $130, unallocated $0; 49 contract checks

### case_355: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: github.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $130: allocated $130, unallocated $0; 57 contract checks

### case_358: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: github.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $130: allocated $130, unallocated $0; 47 contract checks

### case_359: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: jbl.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $150: allocated $150, unallocated $0; 51 contract checks

### case_360: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: red-bull.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $145: allocated $145, unallocated $0; 46 contract checks

### case_361: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: flipkart.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 47 contract checks

### case_362: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: apple.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $155: allocated $155, unallocated $0; 50 contract checks

### case_364: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: bose.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $155: allocated $155, unallocated $0; 49 contract checks

### case_365: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: hersheys.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $160: allocated $160, unallocated $0; 50 contract checks

### case_366: PASS

Reason: all checks passed

- evidence PASS: 9 refs: 9 resolve to this case, 0 after the cutoff; brief retrieved: att.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $145: allocated $72, unallocated $73; 53 contract checks

### case_367: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: starbucks.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: 1 adjudicated change(s) from the default rules; budget $130: allocated $65, unallocated $65; 49 contract checks

### case_370: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: samsung.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $160: allocated $80, unallocated $80; 48 contract checks

### case_371: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: renault.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $155: allocated $155, unallocated $0; 51 contract checks

### case_372: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: jbl.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $150: allocated $150, unallocated $0; 49 contract checks

### case_374: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: dailyobjects.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s); request prices a test
- decision PASS: 3 adjudicated change(s) from the default rules; budget $207: allocated $170, unallocated $37; 74 contract checks

### case_375: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: lovable.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $145: allocated $145, unallocated $0; 65 contract checks

### case_376: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: stripe.md
- reasoning PASS: 2/2 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: 2 adjudicated change(s) from the default rules; budget $140: allocated $0, unallocated $140; 43 contract checks

### case_377: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: starbucks.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $130: allocated $130, unallocated $0; 51 contract checks

### case_378: PASS

Reason: all checks passed

- evidence PASS: 9 refs: 9 resolve to this case, 0 after the cutoff; brief retrieved: chagee.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $135: allocated $135, unallocated $0; 54 contract checks

### case_379: PASS

Reason: all checks passed

- evidence PASS: 11 refs: 11 resolve to this case, 0 after the cutoff; brief retrieved: cursor.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 60 contract checks

### case_380: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: cadbury.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $135: allocated $135, unallocated $0; 47 contract checks

### case_382: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: stripe.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $140: allocated $140, unallocated $0; 50 contract checks

### case_383: PASS

Reason: all checks passed

- evidence PASS: 9 refs: 9 resolve to this case, 0 after the cutoff; brief retrieved: flipkart.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 63 contract checks

### case_384: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: nike.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 51 contract checks

### case_385: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: puma.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: 1 adjudicated change(s) from the default rules; budget $130: allocated $65, unallocated $65; 49 contract checks

### case_386: PASS

Reason: all checks passed

- evidence PASS: 9 refs: 9 resolve to this case, 0 after the cutoff; brief retrieved: stripe.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $140: allocated $140, unallocated $0; 62 contract checks

### case_387: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: amazon.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $160: allocated $160, unallocated $0; 49 contract checks

### case_388: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: flipkart.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: 1 adjudicated change(s) from the default rules; budget $120: allocated $120, unallocated $0; 58 contract checks

### case_389: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: ramp.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $130: allocated $130, unallocated $0; 47 contract checks

### case_390: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: jbl.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $150: allocated $75, unallocated $75; 48 contract checks

### case_391: WARN

Reason: writer: reference 'window 00:06–00:08 shows CTA click rate 0.96 per 100 starts' is not a segment window; dropped

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: amazon.md
- reasoning WARN: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $160: allocated $160, unallocated $0; 57 contract checks

### case_392: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: postman.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $140: allocated $140, unallocated $0; 65 contract checks

### case_393: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: ikea.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 52 contract checks

### case_394: PASS

Reason: all checks passed

- evidence PASS: 11 refs: 11 resolve to this case, 0 after the cutoff; brief retrieved: starbucks.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $130: allocated $130, unallocated $0; 60 contract checks

### case_395: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: flipkart.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 47 contract checks

### case_396: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: nvidia.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $95, unallocated $25; 71 contract checks

### case_397: WARN

Reason: writer: creative cites unknown ads; dropped

- evidence PASS: 11 refs: 11 resolve to this case, 0 after the cutoff; brief retrieved: hersheys.md
- reasoning WARN: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $160: allocated $160, unallocated $0; 60 contract checks

### case_398: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: cursor.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 52 contract checks

### case_399: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: bose.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $155: allocated $155, unallocated $0; 54 contract checks

### case_400: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: nvidia.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 49 contract checks

### case_401: PASS

Reason: all checks passed

- evidence PASS: 9 refs: 9 resolve to this case, 0 after the cutoff; brief retrieved: nvidia.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 65 contract checks

### case_402: PASS

Reason: all checks passed

- evidence PASS: 12 refs: 12 resolve to this case, 0 after the cutoff; brief retrieved: red-bull.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $145: allocated $135, unallocated $10; 77 contract checks

### case_404: PASS

Reason: all checks passed

- evidence PASS: 11 refs: 11 resolve to this case, 0 after the cutoff; brief retrieved: red-bull.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $145: allocated $145, unallocated $0; 76 contract checks

### case_406: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: lovable.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $145: allocated $72, unallocated $73; 52 contract checks

### case_407: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: barnes-and-noble.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 51 contract checks

### case_408: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: lovable.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $145: allocated $145, unallocated $0; 46 contract checks

### case_409: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: ikea.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 59 contract checks

### case_411: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: flipkart.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 52 contract checks

### case_412: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: starbucks.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $130: allocated $130, unallocated $0; 57 contract checks

### case_413: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: hersheys.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $160: allocated $160, unallocated $0; 49 contract checks

### case_414: PASS

Reason: all checks passed

- evidence PASS: 11 refs: 11 resolve to this case, 0 after the cutoff; brief retrieved: nike.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s); request prices a test
- decision PASS: 2 adjudicated change(s) from the default rules; budget $184: allocated $143, unallocated $41; 76 contract checks

### case_415: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: red-bull.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $145: allocated $145, unallocated $0; 53 contract checks

### case_416: WARN

Reason: writer: copy reference 'draft creative question: ‘should test mode be shown before the first payment interaction?’' not in the ad copy; dropped

- evidence PASS: 9 refs: 9 resolve to this case, 0 after the cutoff; brief retrieved: stripe.md
- reasoning WARN: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $140: allocated $140, unallocated $0; 62 contract checks

### case_417: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: postman.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $140: allocated $140, unallocated $0; 46 contract checks

### case_418: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: amul.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $150: allocated $150, unallocated $0; 47 contract checks

### case_419: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: ikea.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $95, unallocated $25; 71 contract checks

### case_421: PASS

Reason: all checks passed

- evidence PASS: 6 refs: 6 resolve to this case, 0 after the cutoff; brief retrieved: postman.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $140: allocated $140, unallocated $0; 45 contract checks

### case_422: PASS

Reason: all checks passed

- evidence PASS: 6 refs: 6 resolve to this case, 0 after the cutoff; brief retrieved: ikea.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 44 contract checks

### case_423: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: draftkings.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: 1 adjudicated change(s) from the default rules; budget $140: allocated $70, unallocated $70; 49 contract checks

### case_424: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: nvidia.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 56 contract checks

### case_425: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: puma.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $130: allocated $130, unallocated $0; 49 contract checks

### case_426: PASS

Reason: all checks passed

- evidence PASS: 12 refs: 12 resolve to this case, 0 after the cutoff; brief retrieved: cadbury.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s); request prices a test; request sets a result deadline
- decision PASS: 1 adjudicated change(s) from the default rules; budget $181: allocated $135, unallocated $46; 75 contract checks

### case_427: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: cursor.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 2 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 55 contract checks

### case_429: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: stripe.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $140: allocated $0, unallocated $140; 42 contract checks

### case_430: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: red-bull.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $145: allocated $107, unallocated $38; 71 contract checks

### case_431: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: postman.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $140: allocated $140, unallocated $0; 47 contract checks

### case_432: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: cadbury.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $135: allocated $67, unallocated $68; 52 contract checks

### case_433: WARN

Reason: request gives test prices but 'current_copy vs new_copy' lacks cost/budget fields; request gives a result deadline but 'current_copy vs new_copy' lacks fits_deadline; writer: rationale sentences with numbers not in the facts dropped ['5.6']

- evidence PASS: 9 refs: 9 resolve to this case, 0 after the cutoff; brief retrieved: postman.md
- reasoning WARN: 2/2 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s); request prices a test; request sets a result deadline
- decision PASS: budget $140: allocated $110, unallocated $30; 46 contract checks

### case_434: PASS

Reason: all checks passed

- evidence PASS: 9 refs: 9 resolve to this case, 0 after the cutoff; brief retrieved: draftkings.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $140: allocated $140, unallocated $0; 52 contract checks

### case_435: PASS

Reason: all checks passed

- evidence PASS: 11 refs: 11 resolve to this case, 0 after the cutoff; brief retrieved: amazon.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $160: allocated $160, unallocated $0; 61 contract checks

### case_436: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: red-bull.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: 1 adjudicated change(s) from the default rules; budget $145: allocated $72, unallocated $73; 48 contract checks

### case_437: PASS

Reason: all checks passed

- evidence PASS: 9 refs: 9 resolve to this case, 0 after the cutoff; brief retrieved: hersheys.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $160: allocated $160, unallocated $0; 55 contract checks

### case_438: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: fanout.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $135: allocated $135, unallocated $0; 52 contract checks

### case_440: WARN

Reason: writer: creative creative uses numbers not in the facts ['12']; writer: rationale sentences with numbers not in the facts dropped ['12']

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: att.md
- reasoning WARN: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $145: allocated $65, unallocated $80; 48 contract checks

### case_441: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: nvidia.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $95, unallocated $25; 70 contract checks

### case_442: WARN

Reason: writer: creative text uses numbers not in the facts ['5.56']; writer: rationale sentences with numbers not in the facts dropped ['5.56', '6.67']

- evidence PASS: 11 refs: 11 resolve to this case, 0 after the cutoff; brief retrieved: starbucks.md
- reasoning WARN: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 72 contract checks

### case_443: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: draftkings.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $140: allocated $140, unallocated $0; 49 contract checks

### case_444: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: flipkart.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $95, unallocated $25; 71 contract checks

### case_446: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: chagee.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s); request prices a test
- decision PASS: 1 adjudicated change(s) from the default rules; budget $176: allocated $122, unallocated $54; 74 contract checks

### case_447: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: ikea.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 49 contract checks

### case_448: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: puma.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $130: allocated $130, unallocated $0; 49 contract checks

### case_449: PASS

Reason: all checks passed

- evidence PASS: 11 refs: 11 resolve to this case, 0 after the cutoff; brief retrieved: nike.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 59 contract checks

### case_450: PASS

Reason: all checks passed

- evidence PASS: 12 refs: 12 resolve to this case, 0 after the cutoff; brief retrieved: hersheys.md
- reasoning PASS: 8/8 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $160: allocated $160, unallocated $0; 73 contract checks

### case_451: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: barnes-and-noble.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 50 contract checks

### case_452: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: amul.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $150: allocated $150, unallocated $0; 49 contract checks

### case_453: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: puma.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $130: allocated $130, unallocated $0; 46 contract checks

### case_454: PASS

Reason: all checks passed

- evidence PASS: 9 refs: 9 resolve to this case, 0 after the cutoff; brief retrieved: apple.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: 1 adjudicated change(s) from the default rules; budget $155: allocated $155, unallocated $0; 56 contract checks

### case_455: PASS

Reason: all checks passed

- evidence PASS: 9 refs: 9 resolve to this case, 0 after the cutoff; brief retrieved: flipkart.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: 1 adjudicated change(s) from the default rules; budget $120: allocated $120, unallocated $0; 56 contract checks

### case_456: PASS

Reason: all checks passed

- evidence PASS: 11 refs: 11 resolve to this case, 0 after the cutoff; brief retrieved: samsung.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $160: allocated $160, unallocated $0; 60 contract checks

### case_457: PASS

Reason: all checks passed

- evidence PASS: 11 refs: 11 resolve to this case, 0 after the cutoff; brief retrieved: amul.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $150: allocated $150, unallocated $0; 59 contract checks

### case_458: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: barnes-and-noble.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 53 contract checks

### case_459: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: postman.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s); request prices a test
- decision PASS: 4 adjudicated change(s) from the default rules; budget $140: allocated $110, unallocated $30; 59 contract checks

### case_460: PASS

Reason: all checks passed

- evidence PASS: 12 refs: 12 resolve to this case, 0 after the cutoff; brief retrieved: bose.md
- reasoning PASS: 8/8 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $155: allocated $155, unallocated $0; 72 contract checks

### case_461: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: puma.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $130: allocated $130, unallocated $0; 46 contract checks

### case_462: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: target.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $125: allocated $62, unallocated $63; 49 contract checks

### case_463: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: nike.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $125: allocated $97, unallocated $28; 71 contract checks

### case_464: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: target.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 49 contract checks

### case_465: PASS

Reason: all checks passed

- evidence PASS: 11 refs: 11 resolve to this case, 0 after the cutoff; brief retrieved: apple.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $155: allocated $145, unallocated $10; 73 contract checks

### case_466: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: target.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 46 contract checks

### case_467: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: starbucks.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $130: allocated $130, unallocated $0; 50 contract checks

### case_468: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: bose.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $155: allocated $155, unallocated $0; 50 contract checks

### case_469: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: apple.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $155: allocated $155, unallocated $0; 49 contract checks

### case_470: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: chagee.md
- reasoning PASS: 2/2 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $135: allocated $0, unallocated $135; 38 contract checks

### case_471: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: dailyobjects.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $150: allocated $150, unallocated $0; 53 contract checks

### case_472: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: barnes-and-noble.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $125: allocated $97, unallocated $28; 71 contract checks

### case_473: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: apple.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: 1 adjudicated change(s) from the default rules; budget $155: allocated $77, unallocated $78; 48 contract checks

### case_474: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: bose.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $155: allocated $155, unallocated $0; 53 contract checks

### case_477: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: starbucks.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $130: allocated $57, unallocated $73; 49 contract checks

### case_479: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: jbl.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $150: allocated $150, unallocated $0; 53 contract checks

### case_480: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: fanout.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $135: allocated $135, unallocated $0; 49 contract checks

### case_481: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: stripe.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $140: allocated $140, unallocated $0; 48 contract checks

### case_482: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: chagee.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $135: allocated $67, unallocated $68; 53 contract checks

### case_483: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: red-bull.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $145: allocated $145, unallocated $0; 50 contract checks

### case_484: PASS

Reason: all checks passed

- evidence PASS: 9 refs: 9 resolve to this case, 0 after the cutoff; brief retrieved: draftkings.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $140: allocated $140, unallocated $0; 51 contract checks

### case_485: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: nvidia.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 49 contract checks

### case_486: WARN

Reason: writer: copy reference 'The treatment ad copy includes the new opening line and CTA "Learn More" that delivered 189 outcomes.' not in the ad copy; dropped; writer: copy reference 'Control ad copy lacked the opening line and used CTA "Install Now"; its performance was 91 outcomes at $6.75 per outcome.' not in the ad copy; dropped

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: draftkings.md
- reasoning WARN: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $140: allocated $140, unallocated $0; 50 contract checks

### case_487: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: ikea.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $60, unallocated $60; 47 contract checks

### case_488: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: renault.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $155: allocated $155, unallocated $0; 52 contract checks

### case_490: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: renault.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s); request prices a test
- decision PASS: 1 adjudicated change(s) from the default rules; budget $204: allocated $163, unallocated $41; 73 contract checks

### case_491: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: linkedin.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 49 contract checks

### case_492: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: bose.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: 1 adjudicated change(s) from the default rules; budget $155: allocated $77, unallocated $78; 49 contract checks

### case_494: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: target.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 51 contract checks

### case_495: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: linkedin.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 65 contract checks

### case_497: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: lovable.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $145: allocated $145, unallocated $0; 46 contract checks

### case_498: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: red-bull.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $145: allocated $72, unallocated $73; 47 contract checks

### case_499: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: samsung.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $160: allocated $160, unallocated $0; 50 contract checks

### case_500: PASS

Reason: all checks passed

- evidence PASS: 11 refs: 11 resolve to this case, 0 after the cutoff; brief retrieved: github.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $130: allocated $130, unallocated $0; 68 contract checks

### case_501: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: draftkings.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $140: allocated $140, unallocated $0; 52 contract checks

### case_502: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: ikea.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 48 contract checks

### case_503: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: cursor.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 53 contract checks

### case_505: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: jbl.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $150: allocated $110, unallocated $40; 71 contract checks

### case_507: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: apple.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $155: allocated $155, unallocated $0; 47 contract checks

### case_510: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: linkedin.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 47 contract checks

### case_512: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: target.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $125: allocated $97, unallocated $28; 71 contract checks

### case_513: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: chagee.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: 1 adjudicated change(s) from the default rules; budget $135: allocated $0, unallocated $135; 41 contract checks

### case_514: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: nike.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $125: allocated $62, unallocated $63; 49 contract checks

### case_515: PASS

Reason: all checks passed

- evidence PASS: 11 refs: 11 resolve to this case, 0 after the cutoff; brief retrieved: amul.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $150: allocated $150, unallocated $0; 67 contract checks

### case_516: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: target.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 47 contract checks

### case_517: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: dailyobjects.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $150: allocated $150, unallocated $0; 49 contract checks

### case_518: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: hersheys.md
- reasoning PASS: 2/2 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $160: allocated $0, unallocated $160; 38 contract checks

### case_519: PASS

Reason: all checks passed

- evidence PASS: 11 refs: 11 resolve to this case, 0 after the cutoff; brief retrieved: postman.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $140: allocated $140, unallocated $0; 63 contract checks

### case_520: PASS

Reason: all checks passed

- evidence PASS: 9 refs: 9 resolve to this case, 0 after the cutoff; brief retrieved: starbucks.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $130: allocated $60, unallocated $70; 51 contract checks

### case_521: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: renault.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $155: allocated $155, unallocated $0; 49 contract checks

### case_522: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: nike.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $125: allocated $62, unallocated $63; 46 contract checks

### case_523: PASS

Reason: all checks passed

- evidence PASS: 9 refs: 9 resolve to this case, 0 after the cutoff; brief retrieved: flipkart.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 64 contract checks

### case_525: WARN

Reason: writer: creative cites unknown campaign; dropped

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: stripe.md
- reasoning WARN: 3/3 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $140: allocated $70, unallocated $70; 52 contract checks

### case_526: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: puma.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $130: allocated $100, unallocated $30; 71 contract checks

### case_528: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: puma.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $130: allocated $130, unallocated $0; 53 contract checks

### case_529: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: nike.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $125: allocated $97, unallocated $28; 70 contract checks

### case_531: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: stripe.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $140: allocated $140, unallocated $0; 53 contract checks

### case_532: PASS

Reason: all checks passed

- evidence PASS: 6 refs: 6 resolve to this case, 0 after the cutoff; brief retrieved: target.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: 1 adjudicated change(s) from the default rules; budget $125: allocated $125, unallocated $0; 44 contract checks

### case_533: PASS

Reason: all checks passed

- evidence PASS: 11 refs: 11 resolve to this case, 0 after the cutoff; brief retrieved: samsung.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $160: allocated $150, unallocated $10; 75 contract checks

### case_534: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: linkedin.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 49 contract checks

### case_535: PASS

Reason: all checks passed

- evidence PASS: 6 refs: 6 resolve to this case, 0 after the cutoff; brief retrieved: draftkings.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $140: allocated $140, unallocated $0; 45 contract checks

### case_536: PASS

Reason: all checks passed

- evidence PASS: 11 refs: 11 resolve to this case, 0 after the cutoff; brief retrieved: stripe.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $140: allocated $140, unallocated $0; 60 contract checks

### case_537: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: ramp.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $130: allocated $100, unallocated $30; 71 contract checks

### case_538: PASS

Reason: all checks passed

- evidence PASS: 12 refs: 12 resolve to this case, 0 after the cutoff; brief retrieved: cadbury.md
- reasoning PASS: 8/8 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $135: allocated $135, unallocated $0; 73 contract checks

### case_539: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: ikea.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 50 contract checks

### case_541: PASS

Reason: all checks passed

- evidence PASS: 11 refs: 11 resolve to this case, 0 after the cutoff; brief retrieved: github.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $130: allocated $130, unallocated $0; 59 contract checks

### case_542: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: stripe.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $140: allocated $140, unallocated $0; 48 contract checks

### case_543: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: flipkart.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 49 contract checks

### case_544: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: jbl.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $150: allocated $150, unallocated $0; 48 contract checks

### case_545: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: puma.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $130: allocated $65, unallocated $65; 48 contract checks

### case_546: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: att.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $145: allocated $107, unallocated $38; 71 contract checks

### case_547: PASS

Reason: all checks passed

- evidence PASS: 12 refs: 12 resolve to this case, 0 after the cutoff; brief retrieved: bose.md
- reasoning PASS: 8/8 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $155: allocated $155, unallocated $0; 73 contract checks

### case_548: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: lovable.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $145: allocated $145, unallocated $0; 47 contract checks

### case_550: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: target.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 53 contract checks

### case_551: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: cursor.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 50 contract checks

### case_552: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: draftkings.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $140: allocated $105, unallocated $35; 71 contract checks

### case_553: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: github.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $130: allocated $130, unallocated $0; 47 contract checks

### case_554: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: lovable.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $145: allocated $145, unallocated $0; 47 contract checks

### case_555: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: draftkings.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $140: allocated $70, unallocated $70; 50 contract checks

### case_556: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: att.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $145: allocated $107, unallocated $38; 71 contract checks

### case_557: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: barnes-and-noble.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: 1 adjudicated change(s) from the default rules; budget $125: allocated $62, unallocated $63; 49 contract checks

### case_559: PASS

Reason: all checks passed

- evidence PASS: 9 refs: 9 resolve to this case, 0 after the cutoff; brief retrieved: barnes-and-noble.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $125: allocated $62, unallocated $63; 53 contract checks

### case_561: PASS

Reason: all checks passed

- evidence PASS: 9 refs: 9 resolve to this case, 0 after the cutoff; brief retrieved: red-bull.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $145: allocated $145, unallocated $0; 55 contract checks

### case_562: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: ramp.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $130: allocated $130, unallocated $0; 47 contract checks

### case_565: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: linkedin.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 57 contract checks

### case_567: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: apple.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $155: allocated $155, unallocated $0; 48 contract checks

### case_568: PASS

Reason: all checks passed

- evidence PASS: 6 refs: 6 resolve to this case, 0 after the cutoff; brief retrieved: target.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 45 contract checks

### case_569: PASS

Reason: all checks passed

- evidence PASS: 6 refs: 6 resolve to this case, 0 after the cutoff; brief retrieved: barnes-and-noble.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: 1 adjudicated change(s) from the default rules; budget $125: allocated $125, unallocated $0; 44 contract checks

### case_570: PASS

Reason: all checks passed

- evidence PASS: 9 refs: 9 resolve to this case, 0 after the cutoff; brief retrieved: starbucks.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: 1 adjudicated change(s) from the default rules; budget $130: allocated $130, unallocated $0; 55 contract checks

### case_571: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: cadbury.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $135: allocated $67, unallocated $68; 51 contract checks

### case_572: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: linkedin.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 47 contract checks

### case_573: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: lovable.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $145: allocated $145, unallocated $0; 49 contract checks

### case_574: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: dailyobjects.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $150: allocated $150, unallocated $0; 50 contract checks

### case_575: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: dailyobjects.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $150: allocated $110, unallocated $40; 70 contract checks

### case_576: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: fanout.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: 1 adjudicated change(s) from the default rules; budget $135: allocated $67, unallocated $68; 49 contract checks

### case_577: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: barnes-and-noble.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 47 contract checks

### case_578: PASS

Reason: all checks passed

- evidence PASS: 9 refs: 9 resolve to this case, 0 after the cutoff; brief retrieved: stripe.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $140: allocated $70, unallocated $70; 54 contract checks

### case_579: PASS

Reason: all checks passed

- evidence PASS: 9 refs: 9 resolve to this case, 0 after the cutoff; brief retrieved: postman.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: 1 adjudicated change(s) from the default rules; budget $140: allocated $140, unallocated $0; 56 contract checks

### case_580: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: amazon.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $160: allocated $160, unallocated $0; 47 contract checks

### case_581: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: red-bull.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $145: allocated $145, unallocated $0; 49 contract checks

### case_582: PASS

Reason: all checks passed

- evidence PASS: 9 refs: 9 resolve to this case, 0 after the cutoff; brief retrieved: amul.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $150: allocated $150, unallocated $0; 50 contract checks

### case_584: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: samsung.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $160: allocated $115, unallocated $45; 70 contract checks

### case_585: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: jbl.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $150: allocated $110, unallocated $40; 70 contract checks

### case_586: WARN

Reason: writer: rationale sentences with numbers not in the facts dropped ['19']

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: renault.md
- reasoning WARN: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $155: allocated $73, unallocated $82; 50 contract checks

### case_587: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: fanout.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $135: allocated $135, unallocated $0; 49 contract checks

### case_588: WARN

Reason: writer: copy reference 'Current copy: "See available sizes for the Nike Air Monarch IV before ordering."' not in the ad copy; dropped

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: nike.md
- reasoning WARN: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: 1 adjudicated change(s) from the default rules; budget $125: allocated $125, unallocated $0; 58 contract checks

### case_589: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: barnes-and-noble.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 49 contract checks

### case_590: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: linkedin.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 47 contract checks

### case_591: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: bose.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $155: allocated $112, unallocated $43; 70 contract checks

### case_592: PASS

Reason: all checks passed

- evidence PASS: 11 refs: 11 resolve to this case, 0 after the cutoff; brief retrieved: renault.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s); request prices a test
- decision PASS: 1 adjudicated change(s) from the default rules; budget $204: allocated $147, unallocated $57; 76 contract checks

### case_593: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: github.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $130: allocated $130, unallocated $0; 49 contract checks

### case_595: PASS

Reason: all checks passed

- evidence PASS: 9 refs: 9 resolve to this case, 0 after the cutoff; brief retrieved: amul.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $150: allocated $150, unallocated $0; 51 contract checks

### case_596: PASS

Reason: all checks passed

- evidence PASS: 11 refs: 11 resolve to this case, 0 after the cutoff; brief retrieved: samsung.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $160: allocated $160, unallocated $0; 59 contract checks

### case_597: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: target.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $125: allocated $62, unallocated $63; 47 contract checks

### case_598: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: dailyobjects.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s); request prices a test
- decision PASS: 2 adjudicated change(s) from the default rules; budget $207: allocated $142, unallocated $65; 73 contract checks

### case_599: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: fanout.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $135: allocated $135, unallocated $0; 47 contract checks

### case_600: WARN

Reason: writer: copy reference 'New copy focusing on first session clarity.' not in the ad copy; dropped

- evidence PASS: 11 refs: 11 resolve to this case, 0 after the cutoff; brief retrieved: draftkings.md
- reasoning WARN: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $140: allocated $130, unallocated $10; 73 contract checks

### case_601: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: starbucks.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $130: allocated $130, unallocated $0; 52 contract checks

### case_602: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: linkedin.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 49 contract checks

### case_603: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: red-bull.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $145: allocated $145, unallocated $0; 49 contract checks

### case_604: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: amul.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $150: allocated $150, unallocated $0; 49 contract checks

### case_605: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: red-bull.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $145: allocated $107, unallocated $38; 71 contract checks

### case_606: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: barnes-and-noble.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 49 contract checks

### case_607: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: apple.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $155: allocated $155, unallocated $0; 49 contract checks

### case_608: PASS

Reason: all checks passed

- evidence PASS: 12 refs: 12 resolve to this case, 0 after the cutoff; brief retrieved: att.md
- reasoning PASS: 8/8 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $145: allocated $145, unallocated $0; 73 contract checks

### case_609: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: github.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $130: allocated $65, unallocated $65; 50 contract checks

### case_610: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: bose.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $155: allocated $155, unallocated $0; 47 contract checks

### case_611: WARN

Reason: writer: proposed decision_rule uses numbers not in the facts ['3.5']

- evidence PASS: 12 refs: 12 resolve to this case, 0 after the cutoff; brief retrieved: cursor.md
- reasoning WARN: 8/8 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 74 contract checks

### case_612: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: att.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $145: allocated $145, unallocated $0; 58 contract checks

### case_613: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: lovable.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $145: allocated $145, unallocated $0; 51 contract checks

### case_614: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: cadbury.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $135: allocated $135, unallocated $0; 62 contract checks

### case_617: PASS

Reason: all checks passed

- evidence PASS: 9 refs: 9 resolve to this case, 0 after the cutoff; brief retrieved: nike.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $125: allocated $125, unallocated $0; 52 contract checks

### case_618: PASS

Reason: all checks passed

- evidence PASS: 11 refs: 11 resolve to this case, 0 after the cutoff; brief retrieved: samsung.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $160: allocated $160, unallocated $0; 73 contract checks

### case_619: PASS

Reason: all checks passed

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: amazon.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $160: allocated $80, unallocated $80; 48 contract checks

### case_620: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: draftkings.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $140: allocated $105, unallocated $35; 70 contract checks

### case_621: PASS

Reason: all checks passed

- evidence PASS: 6 refs: 6 resolve to this case, 0 after the cutoff; brief retrieved: flipkart.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 45 contract checks

### case_622: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: puma.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $130: allocated $130, unallocated $0; 50 contract checks

### case_624: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: jbl.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $150: allocated $150, unallocated $0; 49 contract checks

### case_625: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: renault.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: 1 adjudicated change(s) from the default rules; budget $155: allocated $128, unallocated $27; 53 contract checks

### case_626: WARN

Reason: writer: rationale sentences with numbers not in the facts dropped ['26', '34']

- evidence PASS: 7 refs: 7 resolve to this case, 0 after the cutoff; brief retrieved: amazon.md
- reasoning WARN: 2/2 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $160: allocated $0, unallocated $160; 38 contract checks

### case_627: PASS

Reason: all checks passed

- evidence PASS: 11 refs: 11 resolve to this case, 0 after the cutoff; brief retrieved: github.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $130: allocated $130, unallocated $0; 60 contract checks

### case_628: PASS

Reason: all checks passed

- evidence PASS: 11 refs: 11 resolve to this case, 0 after the cutoff; brief retrieved: amazon.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $160: allocated $150, unallocated $10; 76 contract checks

### case_629: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: renault.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: 1 adjudicated change(s) from the default rules; budget $155: allocated $77, unallocated $78; 52 contract checks

### case_631: PASS

Reason: all checks passed

- evidence PASS: 11 refs: 11 resolve to this case, 0 after the cutoff; brief retrieved: puma.md
- reasoning PASS: 6/6 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $130: allocated $130, unallocated $0; 76 contract checks

### case_632: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: renault.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $155: allocated $155, unallocated $0; 54 contract checks

### case_634: PASS

Reason: all checks passed

- evidence PASS: 6 refs: 6 resolve to this case, 0 after the cutoff; brief retrieved: apple.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $155: allocated $155, unallocated $0; 45 contract checks

### case_635: PASS

Reason: all checks passed

- evidence PASS: 6 refs: 6 resolve to this case, 0 after the cutoff; brief retrieved: github.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 0 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $130: allocated $130, unallocated $0; 45 contract checks

### case_638: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: amul.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $150: allocated $150, unallocated $0; 58 contract checks

### case_639: PASS

Reason: all checks passed

- evidence PASS: 12 refs: 12 resolve to this case, 0 after the cutoff; brief retrieved: amul.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $150: allocated $150, unallocated $0; 61 contract checks

### case_640: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: flipkart.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 51 contract checks

### case_641: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: flipkart.md
- reasoning PASS: 4/4 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 0 proposed test(s)
- decision PASS: budget $120: allocated $120, unallocated $0; 51 contract checks

### case_642: PASS

Reason: all checks passed

- evidence PASS: 10 refs: 10 resolve to this case, 0 after the cutoff; brief retrieved: stripe.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $140: allocated $140, unallocated $0; 58 contract checks

### case_643: PASS

Reason: all checks passed

- evidence PASS: 8 refs: 8 resolve to this case, 0 after the cutoff; brief retrieved: stripe.md
- reasoning PASS: 3/3 confirmed metric values recomputed from cited records; 1 analyzed comparison(s), 1 proposed test(s)
- decision PASS: budget $140: allocated $140, unallocated $0; 54 contract checks

