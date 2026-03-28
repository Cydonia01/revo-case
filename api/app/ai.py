import json
import os
import re

import google.generativeai as genai


def _ensure_five_points(points: list[str], fallback_label: str) -> list[str]:
    cleaned = [
        p.strip().lstrip("- ").strip()
        for p in points
        if isinstance(p, str) and p.strip()
    ]
    cleaned = cleaned[:5]
    while len(cleaned) < 5:
        cleaned.append(f"{fallback_label} point {len(cleaned) + 1}.")
    return cleaned


def _extract_json(text: str) -> dict:
    match = re.search(r"\{.*\}", text, flags=re.DOTALL)
    if not match:
        raise ValueError("Model response did not contain JSON.")
    return json.loads(match.group(0))


def generate_company_report(company_name: str, hq_info: str, website: str) -> dict:
    api_key = os.getenv("GEMINI_API_KEY")
    model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

    if not api_key:
        raise ValueError("GEMINI_API_KEY is not set.")

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(model_name)

    prompt = f"""
                You are a strict JSON generator.
                Given this company:
                - Name: {company_name}
                - HQ: {hq_info}
                - Website: {website}

                Return only valid JSON with this exact schema:
                {{
                "main_summary": ["short bullet", "short bullet", "short bullet", "short bullet", "short bullet"],
                "competitors": [
                    {{"name": "Competitor 1", "summary": ["short bullet", "short bullet", "short bullet", "short bullet", "short bullet"]}},
                    {{"name": "Competitor 2", "summary": ["short bullet", "short bullet", "short bullet", "short bullet", "short bullet"]}},
                    {{"name": "Competitor 3", "summary": ["short bullet", "short bullet", "short bullet", "short bullet", "short bullet"]}},
                    {{"name": "Competitor 4", "summary": ["short bullet", "short bullet", "short bullet", "short bullet", "short bullet"]}},
                    {{"name": "Competitor 5", "summary": ["short bullet", "short bullet", "short bullet", "short bullet", "short bullet"]}}
                ]
                }}

                Rules:
                - Exactly 5 competitors.
                - Exactly 5 short bullet points per summary.
                - Keep bullets concise and factual.
                - Output JSON only.
            """

    response = model.generate_content(prompt)
    raw_text = response.text or "{}"
    data = _extract_json(raw_text)

    main_summary = _ensure_five_points(
        data.get("main_summary", []), f"{company_name} summary"
    )

    competitors = []
    for idx, comp in enumerate(data.get("competitors", [])[:5], start=1):
        name = str(comp.get("name", f"Competitor {idx}")).strip() or f"Competitor {idx}"
        summary = _ensure_five_points(comp.get("summary", []), f"{name} summary")
        competitors.append({"name": name, "summary": summary})

    while len(competitors) < 5:
        idx = len(competitors) + 1
        name = f"Competitor {idx}"
        competitors.append(
            {
                "name": name,
                "summary": _ensure_five_points([], f"{name} summary"),
            }
        )

    return {"main_summary": main_summary, "competitors": competitors}
