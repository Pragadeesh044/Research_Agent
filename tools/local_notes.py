"""Local-only research ledger; no caller-controlled filesystem paths."""
import json
from datetime import datetime, timezone
from pathlib import Path
from langchain_core.tools import tool

LEDGER = Path(__file__).resolve().parents[1] / 'research_notes.jsonl'

@tool
def save_research_note(topic: str, finding: str, source_urls: list[str]) -> str:
    """Append a research finding and its actual source URLs to the local ledger. Use only when persistence is requested; never invent sources. Empty URLs are allowed for unsourced notes."""
    try:
        record = dict(topic=topic, finding=finding, source_urls=source_urls,
                      timestamp=datetime.now(timezone.utc).isoformat())
        with LEDGER.open('a', encoding='utf-8') as file:
            file.write(json.dumps(record, ensure_ascii=False) + '\n')
        return 'Saved research note successfully.'
    except (OSError, ValueError) as exc:
        return f'Unable to save note: {exc}'

@tool
def search_local_notes(query: str, limit: int = 5) -> str:
    """Search previously saved local research notes by keyword before web research. Results may be outdated. Limit controls the number of matching records returned."""
    try:
        matches = []
        with LEDGER.open(encoding='utf-8') as file:
            for line in file:
                try:
                    record = json.loads(line)
                except ValueError:
                    continue
                if query.casefold() in json.dumps(record, ensure_ascii=False).casefold():
                    matches.append(record)
        return json.dumps(matches[-max(1, min(limit, 20)):], ensure_ascii=False)
    except FileNotFoundError:
        return 'No local notes yet.'
    except (OSError, ValueError) as exc:
        return f'Unable to read notes: {exc}'
