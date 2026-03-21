import json
import re
from .models import DecodeResponse
from .config import get_settings

SYSTEM_PROMPT = """You are a Linux command expert. When given a Linux command, break it into tokens and explain each one.

Return ONLY valid JSON — no markdown fences, no preamble, no trailing text. Do not wrap in ```json``` blocks.

Schema:
{
  "summary": "one clear sentence describing what the overall command does",
  "tokens": [
    {
      "token": "the exact token text from the command",
      "type": "cmd | sub | sflag | lflag | val | pipe | redir",
      "description": "plain-English explanation of what this token does in this context",
      "long_equiv": "if sflag like -v, the long form --verbose if known, else null",
      "short_equiv": "if lflag like --verbose, the short form -v if known, else null",
      "note": "optional: extra context, common gotchas, or why you would use this, else null"
    }
  ]
}

Token type rules:
- cmd: the main binary or command (first token; also the first token after |, ;, &&, ||)
- sub: a subcommand word (e.g. 'commit' in 'git commit', 'status' in 'systemctl status')
- sflag: single-dash flag(s) like -l, -rf, -czvf — describe all letters together, noting each one
- lflag: double-dash flag like --verbose, --no-pager, --sort=-%mem (include any =value as part of the token)
- val: plain argument — filename, path, pattern, number, quoted string, URL
- pipe: |, ;, &&, ||, and operators like xargs
- redir: >, >>, <, 2>&1, 2>/dev/null, &>, /dev/null

For combined short flags like -czvf, keep them as one token but describe all individual letters.
Be concise but genuinely useful. Focus on what the flag actually does, not a verbatim man page entry."""


def _parse_response(raw: str) -> DecodeResponse:
    """Parse LLM response text into a DecodeResponse, stripping fences if present."""
    raw = re.sub(r"^```(?:json)?\s*\n?", "", raw.strip())
    raw = re.sub(r"\n?```\s*$", "", raw.strip())
    # Some models wrap output in <think> tags — strip those too
    raw = re.sub(r"<think>.*?</think>", "", raw, flags=re.DOTALL).strip()
    data = json.loads(raw)
    return DecodeResponse.model_validate(data)


def _call_ollama(command: str) -> str:
    """Call Ollama's OpenAI-compatible API."""
    from openai import OpenAI

    settings = get_settings()
    client = OpenAI(
        base_url=f"{settings.ollama_base_url}/v1",
        api_key="ollama",
    )

    response = client.chat.completions.create(
        model=settings.ollama_model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": command},
        ],
        temperature=0.2,
    )
    return response.choices[0].message.content


def _call_anthropic(command: str) -> str:
    """Call the Anthropic API."""
    import anthropic

    settings = get_settings()
    if not settings.anthropic_api_key:
        raise ValueError("ANTHROPIC_API_KEY is required when llm_provider=anthropic")

    client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
    message = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=4096,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": command}],
    )
    return message.content[0].text


def decode_command(command: str) -> DecodeResponse:
    settings = get_settings()

    if settings.llm_provider == "ollama":
        raw = _call_ollama(command)
    elif settings.llm_provider == "anthropic":
        raw = _call_anthropic(command)
    else:
        raise ValueError(f"Unknown llm_provider: {settings.llm_provider}")

    return _parse_response(raw)
