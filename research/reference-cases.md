# Synthetic development exercises

These hand calculations illustrate the seven revision 1 candidates in `registry/candidates/reference` using the settings and challenges in `research/references.psv`. They provide no scientific qualification or source verification. Assume complete frames, distinct observation IDs, aligned units and complete capture unless a case says otherwise. Each row uses its own data.

## Elapsed duration

- **Response interval.** On one monotonic millisecond clock, request A starts at 1,870 ms and its reply arrives at 2,125 ms. The span is 2,125 − 1,870 = **255 ms**.
- **Task interval.** A suspend-inclusive monotonic clock records task B from 15,000 ms to 105,000 ms, including a pause. The span is 90,000 ms ÷ 1,000 = **90 s**.
- **Challenge.** A matched end at 299 ms precedes its start at 300 ms on the same clock. **Reject the pair** because the event order fails. Taking an absolute difference would hide the reversal.

## Eligible event count

- **Eligible requests.** Of requests A, B and C, only A and C meet the admission rule. The intersection contains A and C, giving **2 requests**.
- **Scored items.** Items I and J both have a final score of zero. K was skipped. Counting items with a final score gives **2 items** because zero is a recorded score.
- **Challenge.** Two logs report eligible requests {A, B} and {B, C}. The shared request key identifies the same B in both. Their union is {A, B, C}, giving **3 requests**.

## Eligible proportion

- **Successful requests.** A and C succeeded among eligible requests A, B and C. The share is **2/3**.
- **Retained requirements.** Of four baseline requirements, R1 and R4 survive review. The retained share is **2/4 = 1/2**.
- **Challenge.** Eligible IDs are {A, B} and reported successes are {C}. **Reject the input** because C is ineligible even though the counts suggest a plausible fraction. With both sets confirmed empty the result instead is **undefined** because the divisor is zero.

## Event rate per exposure

Use intervals that include the start and exclude the end. Times below are hours from a common origin.

- **Transactions per hour.** A single service has coverage [0, 2) and [1, 3). Their union covers 3 hours. Transactions at 0, 1, 1.5, 2, 2.5 and 2.75 give 6/3 = **2 transactions per service-hour**.
- **Events per device-day.** Device A contributes [0, 24) and B contributes [0, 12). A records events at 5 and 20, B at 5. Exposure is (24 + 12)/24 = 3/2 device-days. The rate is 3 ÷ (3/2) = **2 events per device-day**.
- **Challenge.** B contributes only [0, 12), yet its submitted count includes an event at hour 12. **Reject the input** because the event falls outside B's exposure even if another device remains under observation.

## Finite sample arithmetic mean

- **Completion duration.** Three equally weighted tasks take 2, 2 and 8 s. Both short tasks count, so (2 + 2 + 8)/3 = **4 s**.
- **Transaction expenditure.** Two equally weighted purchases cost 125 and 250 cents in the same currency. The mean is 375/2 = **187.5 cents** before rounding.
- **Challenge.** One batch has a single 2 s task. Another has three 10 s tasks. Equal weighting of the two batch means gives 6 s. **Reject 6 s** for the task mean because the batches differ in size. The four individual readings give (2 + 30)/4 = **8 s**.

## Inverse empirical quantile

- **Completion duration.** At p = 3/4, four tasks take 9, 2, 5 and 5 s. Sorted readings are 2, 5, 5, 9. Rank 3 selects **5 s** because both tied readings count.
- **Transaction expenditure.** At p = 2/5, three purchases cost 700, 100 and 400 cents. The first rank reaching 2/5 is 2 because 1/3 < 2/5 ≤ 2/3. The selected expenditure is **400 cents**.
- **Challenge.** For 1, 3, 9 and 12 s at p = 1/2, rank 2 reaches half the sample. Return **3 s**. Averaging ranks 2 and 3 gives 6 s under a different estimator.

## Anchored ordinal judgment

For these exercises assume a fixed trained panel and a common administration per item. Instrument suitability is stipulated solely for the calculation.

- **Usability assessment.** Form U1 orders blocked < assisted < independent. Raters A and B both report assisted for the same task. Both map to position 2, so return **assisted**.
- **Inspection rubric.** Form I1 orders absent < partial < complete. Inspectors A, B and C each report complete for the same checklist item. All map to position 3, so return **complete**.
- **Challenge.** On I1, A reports absent, B reports complete and C is unavailable. Preserve all three responses and return **conflict**. The two known responses disagree. Their average position of 2 cannot establish partial.
