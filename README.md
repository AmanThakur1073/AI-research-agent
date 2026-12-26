# AI Research Agent

A Python research assistant that plans searches with Gemini, collects academic evidence through Tavily, checks arXiv metadata, evaluates claims against retrieved paper passages, and writes a Markdown report.

## Setup on Windows

From Command Prompt in the project folder:

```cmd
python -m venv venv
venv\Scripts\activate
python -m pip install -r requirements.txt
```

Use Python 3.10 or newer. If you already have the project's virtual environment, activate it and install the requirements there.

Create a local `.env` file using `.env.example` as a guide. Set your Gemini API key, a Gemini model ID available to your account, and your Tavily API key. Keep the file private.

## Run

Start interactively:

```cmd
python main.py
```

Or pass an objective:

```cmd
python main.py "Compare Agentic RAG and traditional RAG architectures"
python main.py "Compare RAG evaluation methods" --max-rounds 2
```

Use `--max-rounds 0` to skip follow-up searches. Objectives must contain 15 to 2,000 characters. Reports are written to the current directory as `research_report_<timestamp>.md`.

The existing `python run_research_report.py` command also runs the default objective.

Live runs use Gemini, Tavily and arXiv. They require network access and may consume paid API quota. The runner currently executes one initial task and limits verification to five claim and source pairs.

## Tests and manual checks

Run the offline unit tests from the project root:

```cmd
python -m unittest discover -s tests -v
```

The scripts in `manual_checks/` are earlier development checks. Some make live API calls. Run one explicitly from the project root, for example:

```cmd
python -m manual_checks.check_paper_status
python -m manual_checks.check_search
```

## Project layout

- `main.py` — command-line interface
- `run_research_report.py` — report workflow and verification limits
- `research_runner.py`, `research_loop.py` — bounded research and follow-up decisions
- `planner.py`, `executor.py`, `tools/web_search.py` — planning and search
- `source_verifier.py` — arXiv metadata and version checks
- `evidence_analyzer.py` — structured analysis of search excerpts
- `paper_reader.py`, `passage_locator.py` — paper text and passage retrieval
- `claim_verifier.py`, `finding_verifier.py` — claim assessment and paper cache
- `report_generator.py` — Markdown output
- `tests/` — offline unit tests
- `manual_checks/` — explicitly run development checks

## Limitations

Source checks currently support modern arXiv identifiers. A provisional source has no detected warning phrases in checked metadata. It still needs review. Other sources and unavailable metadata are held for review.

Passage ranking uses keyword overlap. Gemini assesses support from selected passages, and quote matching checks that the quote appears in the supplied text. Important claims should be reviewed against the original paper. Versions of the same paper count as one paper for deduplication. HTML extraction may include navigation text and omit mathematical formatting. For arXiv papers, PDF extraction is used when HTML is unavailable (HTTP 404 or 410) or empty. PDF page numbers are included in verification records and reports. Scanned PDFs require OCR, which is not implemented. Other PDF sources remain unsupported.

## Research memory

Completed runs are stored in `memory/research.sqlite3`. Reuse the latest evidence for the same objective with

```cmd
python main.py "Compare Agentic RAG and traditional RAG architectures" --reuse-evidence
```

Reuse skips initial planning and search when a saved run is available. Source metadata is checked again, and follow-up searches may still run. The database contains objectives, evidence, queries and report paths.
## Performance summaries

Each report run writes a JSON summary under `logs/`. It records elapsed time,
application-level attempts, failures and retries for Gemini, Tavily and arXiv.
The counters exclude retries performed internally by provider SDKs and do not
measure token usage or billing. Summaries omit prompts and credentials.

## Streamlit interface

From the project root with the virtual environment activated:

```cmd
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

The interface accepts an objective, controls follow-up rounds, shows research
stages, and offers Markdown downloads and saved session history. Live research
uses your configured API accounts and may incur usage charges.
## Portfolio and release

See [Portfolio demo](PORTFOLIO_DEMO.md) and [Release evaluation](RELEASE_EVALUATION.md).
