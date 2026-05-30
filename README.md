---
title: Duck.ai 2API + Chatbot
emoji: 🦆
colorFrom: blue
colorTo: indigo
sdk: docker
app_port: 7860
pinned: false
---

Check out the configuration reference at https://huggingface.co/docs/hub/spaces-config-reference

## Quick Start

This space includes both the Duck.ai API proxy server and a Gradio chatbot UI.

### Running the API Server (default)
```bash
python server.py
```

### Running the Chatbot UI
```bash
python chatbot_app.py
```

Or configure via environment variables:
```bash
export API_BASE_URL="http://localhost:7860"
python chatbot_app.py
```
