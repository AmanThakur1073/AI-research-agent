# AI Research Agent — Portfolio Demo

## Project summary

A Python research agent that plans academic searches, checks arXiv metadata, analyzes excerpts, verifies individual assertions against paper passages, and produces a referenced Markdown report. The CLI and Streamlit interface share the research workflow.

## Architecture

```mermaid
flowchart TD
    A[CLI or Streamlit] --> B[Research planner]
    B --> C[Tavily search]
    C --> D[arXiv metadata checks]
    D --> E[Evidence analysis]
    E --> F{Follow-up needed?}
    F -->|Within round limit| C
    F -->|Finish| G[Paper and passage retrieval]
    G --> H[Assertion verification]
    H --> I[Markdown report]
    I --> J[SQLite history]
```

## Demonstration

1. Open Command Prompt in the project folder and activate the virtual environment.
2. Run `python -m unittest discover -s tests -v` to show the offline checks.
3. Launch the interface with `python -m streamlit run app.py`.
4. Enter `Compare retrieval latency in traditional RAG and Agentic RAG` and choose one follow-up round.
5. Start research and show the progress stages. Live runs can take several minutes and consume API quota.
6. Review a finding, its source and assertion quotes. Show the limitations and verification coverage.
7. Download the Markdown report and open the saved session from research history.

For a quick demonstration, open an existing report and its saved history entry. A fresh run requires configured Gemini and Tavily credentials and network access.

## Talking points

- Structured Pydantic responses organize planning and analysis.
- Version-aware checks flag potential withdrawals and preserve the cited paper version.
- Passage ranking and assertion checks connect claims to source text.
- SQLite stores completed runs and supports optional evidence reuse.
- Retries are bounded, and local JSON logs record application-level timings.
- Offline tests cover the workflow, source checks, PDF extraction, reporting and UI behavior.

## Limits

The agent currently supports modern arXiv sources. PDF fallback handles text-based arXiv PDFs when HTML is unavailable. Claim verdicts are model assessments and should be reviewed for important research. Exact normalized duplicate claims are merged; paraphrases can remain. The UI has been tested with simulated research responses. A live browser run with current API credentials remains a separate check.
