def validate_assertions(assertions: list, passages: list) -> str:
    """Validate quotes and combine verdicts for a compound claim."""
    if not assertions:
        raise ValueError("No assertions were returned.")

    texts = [" ".join(p["text"].split()) for p in passages]
    verdicts = []
    for assertion in assertions:
        if not assertion["assertion"].strip():
            raise ValueError("An assertion is empty.")
        verdict = assertion["verdict"]
        if verdict not in ("supported", "contradicted", "insufficient"):
            raise ValueError("Invalid assertion verdict.")
        quote = " ".join(assertion["evidence_quote"].split())
        if verdict in ("supported", "contradicted"):
            if not quote or not any(quote in text for text in texts):
                raise ValueError("Evidence quote could not be verified.")
        verdicts.append(verdict)

    if "contradicted" in verdicts:
        return "contradicted"
    if "insufficient" in verdicts:
        return "insufficient"
    return "supported"
