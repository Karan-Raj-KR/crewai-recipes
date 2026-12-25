# PR Review Assistant

Fetch GitHub pull request diffs via the GitHub REST API and run a sequential 4-agent CrewAI pipeline (Diff Analyst, Code Reviewer, Style Reviewer, PR Summarizer) to generate a structured, professional Markdown PR review comment ready for human copy-paste onto GitHub.

[Watch the sample review](https://karan-raj-kr.github.io/crewai-recipes/?recipe=pr-review-assistant) in the browser before running it on your own PR.

---

## 🔒 Security & Design Principles

- **No Automated Posting**: This recipe **never** posts comments automatically to GitHub. Output is strictly presented to stdout / JSON file for human review before copy-pasting.
- **No Diff Disk Persistence**: Fetched diffs and PR content remain strictly in-memory and are never stored or logged to disk.
- **Path Traversal Protection**: `--repo` parameters are strictly validated as `owner/name` strings (`^[a-zA-Z0-9_.-]+/[a-zA-Z0-9_.-]+$`). Path-like inputs (`..`, `/`, absolute paths) are rejected immediately before making API requests.

---

## Input / Output Schema

### Input Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `--repo` | String | Yes | GitHub repository in `owner/name` format (e.g. `Karan-Raj-KR/crewai-recipes`). |
| `--pr` | String/Int | Yes | Pull Request ID or number (e.g. `185`). |
| `--token` | String | No | Optional GitHub access token to avoid unauthenticated API rate limits. |
| `--pretty` | Flag | No | Output pretty-printed human-readable text instead of JSON. |

### Output JSON Schema (`PRReviewOutput`)

```json
{
  "repo": "Karan-Raj-KR/crewai-recipes",
  "pr_number": "185",
  "pr_title": "Pull Request #185",
  "summary": "Automated PR review for Karan-Raj-KR/crewai-recipes#185.",
  "findings": [],
  "markdown_comment": "## 🔍 Pull Request Review: #185\n\n### 📋 Overview\n..."
}
```

---

## Run on your own PR

Use Python 3.10–3.12 and an [NVIDIA NIM API key](https://build.nvidia.com/).
From the repository root:

```bash
cd recipes/pr-review-assistant
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
# Open .env and set LLM_API_KEY.
python run.py --repo Karan-Raj-KR/crewai-recipes --pr 249 --pretty
```

The sample reviews [the Codespaces setup PR](https://github.com/Karan-Raj-KR/crewai-recipes/pull/249).
Replace `--repo` and `--pr` with a public pull request you want to review.
The CLI reads the `.env` beside `run.py`. Shell environment variables take
precedence. On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`
and copy the template with `Copy-Item .env.example .env`.

Review the generated Markdown and check findings against the diff before
publishing. The CLI sends the diff to the configured model provider and writes
its output locally. Use `--json-out review.json` to save it.

### Use a local model

If you have [Ollama](https://ollama.com/) running, download the sample model with
`ollama pull qwen2.5:3b` and put these settings in the recipe’s `.env`:

```dotenv
LLM_API_KEY=ollama
LLM_BASE_URL=http://127.0.0.1:11434/v1
LLM_MODEL=qwen2.5:3b
```

Run the same command. Ollama generates the review locally, while the recipe
still contacts GitHub to fetch the public PR diff.

## GitHub API Rate Limits

- **Unauthenticated Requests**: Limited by GitHub to 60 requests per hour per IP.
- **Authenticated Requests**: Setting `GITHUB_TOKEN` increases your rate limit to 5,000 requests per hour.
- If rate limited, the CLI fails fast with a clear error:
  `GitHub API rate limit exceeded (60 requests/hr for unauthenticated calls). Fix: Set optional GITHUB_TOKEN in your .env file.`

---

## Testing

Run offline unit tests with stubbed diff fixtures:

```bash
pytest test_pr_review_assistant.py -v
```
