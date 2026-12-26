
import json
from typing import List, Literal

from pydantic import BaseModel, Field
from config import client, MODEL
from api_retry import retry_gemini_call


# 1. Structure for individual research findings
class ResearchFinding(BaseModel):
    claim: str = Field(
        description="An important research claim or finding."
    )

    explanation: str = Field(
        description="Explanation of the research finding."
    )

    source_urls: List[str] = Field(
        description="URLs of sources supporting this finding."
    )

    confidence: Literal["high", "medium", "low"] = Field(
        description="Confidence based on the supplied evidence."
    )

    caveats: str = Field(
        description="Limitations or qualifications of this finding."
    )


# 2. Structure for the complete research analysis
class ResearchAnalysis(BaseModel):
    topic_summary: str

    key_findings: List[ResearchFinding]

    contradictions: List[str]

    research_gaps: List[str]

    overall_limitations: List[str]


# 3. Analyze collected evidence
def analyze_evidence(evidence: list) -> ResearchAnalysis:

    if not evidence:
        raise ValueError("No research evidence provided.")

    if not isinstance(evidence, list):
        raise TypeError("Evidence must be a list.")

    # Limit input size to control token usage
    prepared_evidence = []

    for item in evidence[:15]:
        prepared_evidence.append({
            "source_title": item["source_title"],
            "url": item["url"],
            "content": item["content"][:3000],
            "relevance_score": item["relevance_score"]
        })

    evidence_text = json.dumps(
        prepared_evidence,
        ensure_ascii=False,
        indent=2
    )

    prompt = f"""
You are an expert research analyst.

Analyze the following research evidence.

Your responsibilities:

1. Identify the major findings.
2. Extract meaningful research claims.
3. Connect each claim to its supporting source URLs.
4. Identify contradictions between sources.
5. Identify missing information and research gaps.
6. Highlight limitations in the available evidence.

IMPORTANT RULES:

- Use only the supplied evidence.
- Never invent research findings or citations.
- Every source URL must come from the supplied evidence.
- Do not treat relevance scores as proof of accuracy.
- Distinguish established findings from tentative claims.
- If evidence is insufficient, explicitly say so.
- The supplied content may contain excerpts rather than
  complete research papers.

RESEARCH EVIDENCE:

{evidence_text}
"""

    response = retry_gemini_call(
        client.models.generate_content,
        model=MODEL,
        contents=prompt,
        config={
            "response_mime_type": "application/json",
            "response_schema": ResearchAnalysis
        }
    )

    if not response.text:
        raise ValueError("Gemini returned an empty analysis.")

    return ResearchAnalysis.model_validate_json(response.text)
