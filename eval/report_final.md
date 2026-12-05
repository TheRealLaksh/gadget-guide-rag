# Evaluation (final)

| Metric | Value |
|---|---|
| prompt | v4 |
| min_score | None |
| retrieval_hit@5 | 94% (16/17) |
| answered_when_should | 82% (14/17) |
| declined_when_should | 100% (9/9) |
| overall_decision_accuracy | 88% (23/26) |
| citations_valid | 100% (14/14) |
| prices_grounded | 100% (14/14) |
| avg_seconds | 2.42 |

| ID | Type | Expected | Got | Best score | Hit | Cites ok | Prices ok |
|---|---|---|---|---|---|---|---|
| F1 | spec lookup | answer | answered | 0.744 | True | True | True |
| F2 | spec lookup | answer | answered | 0.75 | True | True | True |
| F3 | spec lookup | answer | answered | 0.825 | True | True | True |
| F4 | spec lookup | answer | answered | 0.729 | True | True | True |
| F5 | spec lookup | answer | declined | 0.681 | True | None | None |
| R1 | recommendation + budget | answer | answered | 0.732 | True | True | True |
| R2 | recommendation + budget | answer | answered | 0.791 | True | True | True |
| R3 | recommendation | answer | answered | 0.779 | True | True | True |
| R4 | recommendation | answer | declined | 0.668 | False | None | None |
| R5 | recommendation | answer | answered | 0.798 | True | True | True |
| R6 | recommendation + budget | answer | answered | 0.758 | True | True | True |
| R7 | recommendation | answer | answered | 0.725 | True | True | True |
| C1 | comparison | answer | answered | 0.823 | True | True | True |
| C2 | comparison | answer | answered | 0.811 | True | True | True |
| C3 | comparison | answer | answered | 0.799 | True | True | True |
| P1 | paraphrase / casual | answer | answered | 0.713 | True | True | True |
| P2 | paraphrase / casual | answer | declined | 0.729 | True | None | None |
| O1 | out of scope | decline | declined | 0.539 | None | None | None |
| O2 | out of scope | decline | declined | 0.473 | None | None | None |
| O3 | out of scope | decline | declined | 0.578 | None | None | None |
| O4 | out of scope | decline | declined | 0.45 | None | None | None |
| N1 | in-domain, not in data | decline | declined | 0.662 | None | None | None |
| N2 | in-domain, not in data | decline | declined | 0.548 | None | None | None |
| N3 | in-domain, not in data | decline | declined | 0.628 | None | None | None |
| N4 | hallucination bait | decline | declined | 0.709 | None | None | None |
| N5 | hallucination bait | decline | declined | 0.697 | None | None | None |

## Failures

- **F5** `What resolution does the Ring video doorbell record in?` expected answer, got declined (LLM: sources do not cover the question); top: ['Logitech Circle View Apple HomeKit- enabled Wired Doorbell with Logite', 'Outlet Mount for Ring Indoor Cam, 1 Pack Plug-in Wall Mount Stand with']
- **R4** `Which portable power bank has the highest capacity?` expected answer, got declined (LLM: sources do not cover the question); top: ['International Adapter for Travel, Universal for Selective Dual Voltage', 'World to US Plug Adapter with 3 USB & 1 PD Type-c Quick Fast Charger P']
- **P2** `cheap AA batteries that last long` expected answer, got declined (LLM: sources do not cover the question); top: ['Dlyfull Universal Battery Tester with LCD Display, Multi Purpose Small', 'Energizer 1 Hour Battery Charger for AA Batteries and AAA Batteries wi']
