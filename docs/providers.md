# Using Different LLM Providers

`crewai-recipes` defaults to **NVIDIA NIM** (Qwen4 35B A3B), but you can easily swap to any OpenAI-compatible provider by setting three environment variables:

1. `LLM_BASE_URL`: The OpenAI-compatible API endpoint.
2. `LLM_MODEL`: The model name as expected by the provider.
3. `LLM_API_KEY`: Your authentication key for the provider.

No code changes are required. For a scheduled run with a repository secret, see
the [nightly GitHub Actions example](./integrations/github-action.md).

---

## Secondary & Fallback LLM Provider Configuration (#75)

You can also configure an optional **secondary / fallback provider** to switch providers seamlessly without changing code or editing primary credentials.

### Secondary Provider Environment Variables:
- `LLM_FALLBACK_API_KEY`: Authentication key for the secondary provider.
- `LLM_FALLBACK_MODEL`: Model name as expected by the secondary provider.
- `LLM_FALLBACK_BASE_URL`: OpenAI-compatible API endpoint for the secondary provider.
- `LLM_PROVIDER`: Optional provider selection (`primary` or `fallback`, default: `primary`).

### Worked Example: Primary (NVIDIA NIM) + Fallback (OpenRouter)

```env
# Primary Provider (NVIDIA NIM)
LLM_BASE_URL=https://integrate.api.nvidia.com/v1
LLM_MODEL=qwen/qwen4-35b-a3b
LLM_API_KEY=nvapi-...

# Secondary / Fallback Provider (OpenRouter)
LLM_FALLBACK_BASE_URL=https://openrouter.ai/api/v1
LLM_FALLBACK_MODEL=openrouter/free
LLM_FALLBACK_API_KEY=sk-or-v1-your-key-here
```

### Behavior:
1. **Default Mode (`LLM_PROVIDER=primary` or unset)**:
   - Uses `LLM_API_KEY` with `LLM_BASE_URL` and `LLM_MODEL`.
   - If both `LLM_API_KEY` and the legacy `NVIDIA_API_KEY` are unset or empty, the [shared `get_llm()` helper](../recipes/lead-qualification/llm.py#L67-L91) selects the fallback configuration when `LLM_FALLBACK_API_KEY` is set. This happens when the LLM is constructed. A rate-limit error during a request does not switch providers.
2. **Explicit Fallback Mode (`LLM_PROVIDER=fallback`)**:
   - Explicitly instructs `get_llm()` to construct the LLM object using the secondary provider configuration (`LLM_FALLBACK_*`).
3. **Programmatic Selection**:
   - Recipe scripts can pass `get_llm(provider="fallback")` directly.

---

## NVIDIA NIM (Default)
NVIDIA provides a generous free tier for top open-source models.
- **Get a key**: [build.nvidia.com](https://build.nvidia.com)
- **Environment**:
  ```env
  LLM_BASE_URL=https://integrate.api.nvidia.com/v1
  LLM_MODEL=qwen/qwen4-35b-a3b
  LLM_API_KEY=nvapi-...
  ```

## Cerebras
Cerebras offers insanely fast inference for Llama models.
- **Get a key**: [cloud.cerebras.ai](https://cloud.cerebras.ai)
- **Environment**:
  ```env
  LLM_BASE_URL=https://api.cerebras.ai/v1
  LLM_MODEL=llama3.1-8b
  LLM_API_KEY=csk-...
  ```

## OpenRouter quickstart

Create an [OpenRouter API key](https://openrouter.ai/settings/keys). From the
repository root, activate a Python 3.10–3.12 virtual environment and install the
FAQ bot's dependencies.

```bash
cd recipes/faq-bot
python -m pip install -r requirements.txt
```

Create `recipes/faq-bot/.env` (or replace its provider settings) and substitute
your key for the placeholder. The same settings work in other recipes that use
the shared LLM helper.

```env
LLM_API_KEY=sk-or-v1-your-key-here
LLM_MODEL=openrouter/free
LLM_BASE_URL=https://openrouter.ai/api/v1
```

`openrouter/free` is OpenRouter's model ID for its [Free Models Router](https://openrouter.ai/openrouter/free).
Use the model ID as shown. The helper adds the prefix CrewAI needs to use its
OpenAI-compatible client.

From `recipes/faq-bot`, ask the bot about the sample Orbitly knowledge base.

```bash
python run.py --question "Can I import from Jira?" --name "Priya"
```

Example reply (wording varies by model):

```text
────────────────────────────── 💬  SUPPORT REPLY ───────────────────────────────
Yes. Go to Settings → Import and select Jira (Cloud or Server).
────────────────────────────────────────────────────────────────────────────────
```

To keep NVIDIA NIM as your primary provider, put the OpenRouter settings in
the [fallback variables](#secondary--fallback-llm-provider-configuration-75).
If NIM rate-limits a run, set `LLM_PROVIDER=fallback` and rerun the command.

## GitHub Models
GitHub provides a free tier for developers to test models via their marketplace.
- **Get a key**: [github.com/marketplace/models](https://github.com/marketplace/models) (Use a classic Personal Access Token or fine-grained token)
- **Environment**:
  ```env
  LLM_BASE_URL=https://models.inference.ai.azure.com
  LLM_MODEL=Llama-3.3-70B-Instruct
  LLM_API_KEY=ghp_...
  ```

## Google Gemini (OpenAI Compatible)
Google's Gemini API now supports OpenAI-compatible endpoints natively.
- **Get a key**: [aistudio.google.com](https://aistudio.google.com)
- **Environment**:
  ```env
  LLM_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/
  LLM_MODEL=gemini-2.5-flash
  LLM_API_KEY=AIza...
  ```

> **Note**: For backward compatibility, `NVIDIA_API_KEY` is still supported but will trigger a deprecation warning in the console. Please migrate to `LLM_API_KEY`.
