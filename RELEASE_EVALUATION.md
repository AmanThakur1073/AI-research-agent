# Release Evaluation

## Current recommendation

Ready for a portfolio demonstration with the limitations below. The automated suite and simulated UI workflow pass. A fresh live evaluation across several distinct objectives remains advisable before relying on the agent for consequential research.

## Verification

- 31 offline tests passed in the latest full suite.
- Streamlit AppTest covered submission, report display, download controls, history and invalid input using simulated research responses.
- The earlier synthetic claim evaluation scored 8/9. It predates assertion-level verification and should be rerun to measure the updated verifier.
- Existing reports demonstrate report generation. One recorded completed run took approximately 9 minutes 17 seconds, with Gemini accounting for 518 of 557 seconds. Timings vary with provider response times.

## Quality improvements completed

- Matching claims are merged before verification and citations are retained.
- Coverage distinguishes generated findings, unique findings, unique findings checked and completed source checks.
- Compound claims are split into assertions. All assertions must receive support for the overall verdict to be supported.
- Quotes are checked against supplied passages, with PDF page references when available.

## Release checklist

- [x] CLI and Streamlit interface
- [x] Markdown reports, source links and history
- [x] Bounded follow-up searches and API retries
- [x] SQLite research memory and optional evidence reuse
- [x] Offline unit, integration and UI tests
- [x] Local performance summaries
- [x] Portfolio demonstration guide
- [ ] Reevaluate the updated verifier on a larger set of realistic passages.
- [ ] Review reports for scope, paraphrased duplicates and unsupported claims.
- [ ] Run a live browser workflow with current API credentials and review its report.

## Limitations

Source status checks use metadata warning phrases and require review of important sources. Assertion extraction and support judgments come from the model and can be incomplete. Matching text alone does not establish that a claim is true. Source support is limited to modern arXiv identifiers, and scanned PDFs require OCR that is not implemented. API usage and billing are not measured. SDK internal retries are outside the application counters.
