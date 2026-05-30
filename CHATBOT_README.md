# Duck.ai Chatbot Application

A Gradio-based AI chatbot application that works with the Duck.ai API proxy server.

## Features

- 🦆 Modern chat interface powered by Gradio
- 🔌 Connects to the Duck.ai 2API proxy server
- 💬 Streaming responses for real-time interaction
- 🌐 Web search integration (optional)
- ⚙️ Customizable system prompts
- 🎯 Multiple model support

## Requirements

- Python 3.8+
- Gradio
- httpx

## Installation

```bash
pip install gradio httpx
```

## Usage

### Option 1: Run standalone (requires API server running)

First, make sure the API server is running:

```bash
python server.py
```

Then run the chatbot app:

```bash
python chatbot_app.py
```

The chatbot will be available at `http://localhost:7860`

### Option 2: Configure API endpoint

You can configure the API endpoint using environment variables:

```bash
export API_BASE_URL="http://your-api-server:8787"
export API_KEY="sk-duck-ai"
export DEFAULT_MODEL="claude-haiku-4-5"
python chatbot_app.py
```

### Option 3: Run on Hugging Face Spaces

This app is designed to work on Hugging Face Spaces. Add this to your `requirements.txt`:

```
gradio>=4.0.0
httpx>=0.25.0
```

## Configuration

| Environment Variable | Default | Description |
|---------------------|---------|-------------|
| `API_BASE_URL` | `http://localhost:8787` | URL of the Duck.ai API proxy |
| `API_KEY` | `sk-duck-ai` | API key for authentication |
| `DEFAULT_MODEL` | `claude-haiku-4-5` | Default AI model to use |

## Available Models

The app automatically fetches available models from the API server. Common models include:

- `claude-haiku-4-5` - Fast and efficient
- `gpt-4o-mini` - OpenAI's lightweight model
- `o3-mini` - Advanced reasoning
- `meta-llama/Llama-3.3-70B-Instruct-Turbo` - Meta's large model
- `mistralai/Mixtral-8x7B-Instruct-v0.1` - Mistral's mixture of experts

## Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│   Gradio UI     │────▶│  chatbot_app.py  │────▶│  server.py      │
│  (Port 7860)    │     │  (HTTP Client)   │     │  (API Proxy)    │
└─────────────────┘     └──────────────────┘     └─────────────────┘
                                                        │
                                                        ▼
                                               ┌─────────────────┐
                                               │  Duck.ai API    │
                                               │  (via Playwright)│
                                               └─────────────────┘
```

## License

MIT License
