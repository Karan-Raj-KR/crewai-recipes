# CrewAI Recipes Playground

A local web interface for testing recipes. The server reads your model credentials from its environment and sends requests, including recipe inputs, to the configured model provider. Keep the playground on a local interface.

![Playground UI](./static/screenshots/playground-home.png)
## Quickstart

1. Navigate to the playground directory:
   ```bash
   cd playground
   ```
2. Create a virtual environment and install dependencies:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
3. Set your LLM API Key:
   ```bash
   cp .env.example .env
   # Edit .env and add: LLM_API_KEY=nvapi-...
   ```
4. Start the server:
   ```bash
   uvicorn main:app --reload
   ```
5. Open [http://127.0.0.1:8000](http://127.0.0.1:8000) in your browser.

## API

### `GET /health`

Liveness probe endpoint. Returns service health status and discovered recipes:

```json
{
  "status": "ok",
  "recipes": 12,
  "recipe_names": [
    "_template",
    "appointment-booking",
    "..."
  ]
}
```
