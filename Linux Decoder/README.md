# Linux Command Decoder

A CLI and REST API that takes any Linux command and breaks it down token by token — base commands, subcommands, short and long flags, arguments, pipes, and redirects, each with a plain-English explanation.

Runs locally with [Ollama](https://ollama.com) (default, free) or with the Anthropic API.

Built with Python, Rich, Typer, FastAPI, and Ollama/Anthropic.

---

## Features

- Color-coded terminal output via Rich
- Supports combined short flags like `-czvf` (explains each letter)
- Shows short/long flag equivalents (`-v` ↔ `--verbose`)
- Interactive mode for decoding multiple commands in one session
- Accepts piped input (`cat commands.txt | python main.py`)
- Runs locally with Ollama — no API key needed
- Optional Anthropic API support for cloud-based decoding
- FastAPI backend with Pydantic validation and rate limiting
- Clean error responses — no stack traces exposed in the API

---

## Quickstart

**1. Install Ollama and pull a model**

```bash
# Install Ollama: https://ollama.com
ollama pull llama3.1:8b
```

**2. Clone and set up a virtual environment**

```bash
git clone https://github.com/E-Conners-Lab/Linux_Decoder.git
cd Linux_Decoder
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**3. Configure**

```bash
cp .env.example .env
# Default config uses Ollama — no changes needed if Ollama is running
```

**4. Decode a command**

```bash
python main.py "ss -tulnp | grep LISTEN"
python main.py "find /var/log -type f -name '*.log' -mtime +30 -exec ls -lh {} \;"
python main.py "tar -czvf backup.tar.gz /home/user --exclude=*.tmp"
```

**5. Interactive mode**

```bash
python main.py --interactive
```

**6. Pipe a list of commands**

```bash
cat commands.txt | python main.py
```

---

## Choosing a Model

Set `OLLAMA_MODEL` in your `.env` to any model you have pulled in Ollama. Any model that can follow structured JSON output works — pick one that fits your hardware:

```bash
OLLAMA_MODEL=llama3.1:8b      # Fast, good for most commands
OLLAMA_MODEL=gemma4:12b       # Strong reasoning, moderate hardware
OLLAMA_MODEL=qwen3:30b        # More accurate, slower
OLLAMA_MODEL=llama3.1:70b     # Best accuracy, needs strong hardware
```

To see what you have available: `ollama list`

Better model + better hardware = better results.

---

## API Server

Start the server:

```bash
python main.py --serve
# or
uvicorn decoder.api:app --reload
```

Decode a command via the API:

```bash
curl -X POST http://localhost:8000/decode \
  -H "Content-Type: application/json" \
  -d '{"command": "ps aux --sort=-%mem | head -20"}'
```

Interactive API docs: [http://localhost:8000/docs](http://localhost:8000/docs)

---

## Project Structure

```
linux-cmd-decoder/
├── decoder/
│   ├── __init__.py
│   ├── api.py        # FastAPI app
│   ├── cli.py        # Typer CLI (used by API internally)
│   ├── client.py     # LLM integration (Ollama / Anthropic)
│   ├── config.py     # Settings via pydantic-settings
│   ├── display.py    # Rich terminal rendering
│   └── models.py     # Pydantic models
├── main.py           # Entry point (CLI + server)
├── decoder.sh        # Quick launcher for interactive mode
├── requirements.txt
├── .env.example
└── .gitignore
```

---

## API Reference

### `POST /decode`

**Request body:**

```json
{ "command": "journalctl -u nginx --since '1 hour ago' -n 50" }
```

**Response:**

```json
{
  "summary": "Show the last 50 log lines from the nginx service produced in the last hour.",
  "tokens": [
    {
      "token": "journalctl",
      "type": "cmd",
      "description": "Query the systemd journal — the central log store on systemd-based Linux systems.",
      "long_equiv": null,
      "short_equiv": null,
      "note": null
    },
    {
      "token": "-u",
      "type": "sflag",
      "description": "Filter journal entries by systemd unit name.",
      "long_equiv": "--unit",
      "short_equiv": null,
      "note": null
    }
  ]
}
```

**Rate limit:** 20 requests per minute per IP.

---

## Environment Variables

| Variable | Required | Default | Description |
|---|---|---|---|
| `LLM_PROVIDER` | No | `ollama` | `ollama` (local) or `anthropic` (cloud) |
| `OLLAMA_BASE_URL` | No | `http://localhost:11434` | Ollama server URL |
| `OLLAMA_MODEL` | No | `llama3.1:8b` | Ollama model to use |
| `ANTHROPIC_API_KEY` | Only if provider=anthropic | — | Your Anthropic API key |
| `API_HOST` | No | `127.0.0.1` | Host for the API server |
| `API_PORT` | No | `8000` | Port for the API server |

---

## Token Types

| Type | Color | Description |
|---|---|---|
| `cmd` | green | Base command / binary |
| `sub` | magenta | Subcommand (e.g. `commit` in `git commit`) |
| `sflag` | yellow | Short flag (`-x`, `-czvf`) |
| `lflag` | cyan | Long flag (`--verbose`, `--no-pager`) |
| `val` | white | Argument, path, pattern, or value |
| `pipe` | red | Pipe or operator (`\|`, `&&`, `;`) |
| `redir` | bright red | Redirect (`>`, `2>&1`, `/dev/null`) |

---

## License

MIT
