# CrewAI Recipes

Ready-to-run CrewAI workflows for learning how agents hand off work, use tools, and produce structured results. Start with the [public gallery](https://karan-raj-kr.github.io/crewai-recipes/) to replay recorded runs in your browser. Use the CLI or local playground to run a recipe with your own inputs.

[![CI](https://github.com/Karan-Raj-KR/crewai-recipes/actions/workflows/ci.yml/badge.svg)](https://github.com/Karan-Raj-KR/crewai-recipes/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)
[![Python 3.10–3.12](https://img.shields.io/badge/Python-3.10%E2%80%933.12-blue.svg)](https://www.python.org/downloads/)

## Watch a PR review

[Replay the PR Review Assistant](https://karan-raj-kr.github.io/crewai-recipes/?recipe=pr-review-assistant) on a real Codespaces pull request. Follow the diff analysis, correctness check, style review, and final comment in your browser. The replay needs no account or API key.

[Run it on your own public PR](./recipes/pr-review-assistant/#run-on-your-own-pr) to generate a Markdown review you can check against the diff before posting.

## Run your first recipe

Use Python 3.10–3.12 and an [NVIDIA NIM API key](https://build.nvidia.com/) for the default setup. The lead qualification recipe researches a company and returns an ideal customer profile (ICP) score.

```bash
git clone https://github.com/Karan-Raj-KR/crewai-recipes.git
cd crewai-recipes
python -m venv .venv
source .venv/bin/activate
cd recipes/lead-qualification
python -m pip install -r requirements.txt
cp .env.example .env
# Open .env and set LLM_API_KEY to your NVIDIA NIM key.
python run.py --company "Acme Corp" --description "A 40-person B2B SaaS company selling workflow automation tools."
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1` and copy the template with `Copy-Item .env.example .env`. The default model is `qwen/qwen4-35b-a3b`. See the [provider guide](./docs/providers.md) to configure another OpenAI-compatible endpoint with `LLM_BASE_URL` and `LLM_MODEL`.

## Local playground

From the repository root, activate your virtual environment, then run:

```bash
cd playground
python -m pip install -r requirements.txt
cp .env.example .env
# Open .env and set LLM_API_KEY.
python -m uvicorn main:app --reload
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000). The local server reads credentials from its environment and sends requests, including recipe inputs, to the configured model provider.

With Docker Compose, set the same `playground/.env` file and run `docker compose up playground` from the repository root. See the [Docker guide](./docs/docker.md) for single-recipe containers and troubleshooting.

## Recipes

All 14 recipes can run locally. The gallery currently contains [nine recorded runs](./site/runs/index.json) and needs neither an API key nor a local installation.

| Recipe | What it does | Gallery replay |
| --- | --- | --- |
| [Lead qualification](./recipes/lead-qualification/) | Research a company and score its fit against an ideal customer profile. | Yes |
| [FAQ bot](./recipes/faq-bot/) | Answer questions using a built-in knowledge base. | Yes |
| [Appointment booking](./recipes/appointment-booking/) | Match preferences against a simulated calendar and draft a confirmation. | Yes |
| [WhatsApp action simulator](./recipes/whatsapp-action-sim/) | Classify message intent, simulate routing, and compose a response. | Yes |
| [Customer onboarding](./recipes/customer-onboarding/) | Structure signup data, check completeness, and draft a welcome email. | Yes |
| [Email drafting](./recipes/email-drafting/) | Draft, review, and format an email from a brief. | Yes |
| [Support escalation](./recipes/support-escalation/) | Triage a support ticket and prepare a human handoff when needed. | Yes |
| [Content pipeline](./recipes/content-pipeline/) | Take a topic through ideation, outlining, drafting, and SEO review. | Yes |
| [Invoice extractor](./recipes/invoice-extractor/) | Extract structured invoice data from PDF text or images. | — |
| [PR review assistant](./recipes/pr-review-assistant/) | Turn a GitHub pull request diff into a structured Markdown review. | Yes |
| [RAG over a repository](./recipes/rag-over-repo/) | Answer questions about repository docs and cite retrieved passages. | — |
| [Customer feedback summariser](./recipes/customer-feedback-summariser/) | Extract themes, sentiment, and action items from feedback. | — |
| [Meeting notes summariser](./recipes/meeting-notes-summariser/) | Extract decisions and action items from a meeting transcript. | — |
| [Incident postmortem](./recipes/automated-incident-postmortem/) | Draft an incident timeline and postmortem from sanitized logs and deployment notes. | — |

## How recipes fit together

A recipe exposes `build_crew(**inputs)` in `crew.py` and describes its inputs in `inputs.json`. The local playground uses those files to discover recipes and build forms. Each recipe also has a CLI entry point in `run.py`, its own dependencies and setup guide, and a shared `llm.py` maintained with `tools/sync_llm.py`.

- [Architecture](./docs/architecture.md) and [CrewAI glossary](./docs/glossary.md)
- [Write a recipe](./docs/writing-a-recipe.md) and [replay recordings in the gallery](./site/README.md)
- [GitHub Actions integration example](./docs/github-actions-integration.md)
- [Nightly recipe with GitHub Actions](./docs/integrations/github-action.md) — fixed input, Secrets and an output artifact
- [Changelog](./CHANGELOG.md)

## Contributing

Start with the [contributor guide](./CONTRIBUTING.md) or choose an [unassigned good first issue](https://github.com/Karan-Raj-KR/crewai-recipes/issues?q=is%3Aopen+is%3Aissue+label%3A%22good+first+issue%22+no%3Aassignee).

Prefer not to install anything locally? Open the repository and click **Code → Codespaces → Create codespace on main**. The dev container prepares Ruff, pytest, the playground, and the lead-qualification recipe in your browser.

The recipe contract and gallery replay checks run offline. Run these commands from the repository root:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest tests/test_recipe_contract.py
python tools/sync_llm.py --check
ruff check recipes/ playground/ tools/ tests/
ruff format --check recipes/ playground/ tools/ tests/
node --test site/test_static_shim.mjs
```

Use [GitHub Discussions](https://github.com/Karan-Raj-KR/crewai-recipes/discussions) for questions and the [security policy](./SECURITY.md) for private vulnerability reports.

## License

[MIT](./LICENSE)
