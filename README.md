# local-llm-server

Expose a local [llama.cpp](https://github.com/ggerganov/llama.cpp) server to the internet via an [ngrok](https://ngrok.com) tunnel.

## What It Does

This script creates a secure ngrok tunnel to your locally running llama.cpp server, giving you a public URL you can use from anywhere — your phone, a laptop on the go, or any client that speaks the OpenAI-compatible API.

**It does not run inference.** It only tunnels traffic. You still need llama.cpp running locally to serve the model.

## Prerequisites

- **Python 3.10+** (tested on 3.14)
- **ngrok account** — [sign up for free](https://ngrok.com/signup)
- **llama.cpp** — [install guide](https://github.com/ggerganov/llama.cpp/blob/master/docs/build.md)
- A GGUF model file

## Setup

### 1. Get Your ngrok Auth Token

```bash
ngrok config add-authtoken <YOUR_TOKEN>
```

Find your token at [ngrok.com/dashboard](https://dashboard.ngrok.com/get-started/your-authtoken).

### 2. Install Dependencies

```bash
cd local-llm-server
source .venv/bin/activate
pip install -r requirements.txt
```

Or with [`uv`](https://github.com/astral-sh/uv):

```bash
uv venv
uv pip install -r requirements.txt
```

### 3. Start Your llama.cpp Server

```bash
./llama-server \
  -m /path/to/your/model.gguf \
  --port 8080 \
  --host 127.0.0.1
```

The server should be listening on `localhost:8080` before running the tunnel script.

## Usage

```bash
python main.py
```

Example output:

```
========================================
  llama.cpp server exposed via ngrok
========================================
  Local:    http://localhost:8080
  Public:   https://a1b2c3d4e5f6.ngrok-free.app
  API docs: https://a1b2c3d4e5f6.ngrok-free.app/docs
========================================
  Press Ctrl+C to stop.
========================================
```

Your llama.cpp server is now accessible at the public URL shown.

### CLI Options

| Flag         | Default | Description                              |
|------------- |---------|------------------------------------------|
| `--port`     | `8080`  | Port your llama.cpp server is listening on |
| `--domain`   | —       | Reserved ngrok domain (paid plans only)    |
| `--region`   | `us`    | ngrok region (`us`, `eu`, `ap`, `au`, `sa`, `jp`) |

```bash
# Custom port
python main.py --port 8081

# Reserved domain
python main.py --domain my-llm.ngrok.app

# EU region
python main.py --region eu
```

### Stopping

Press `Ctrl+C` to shut down the tunnel cleanly.

## Usage Examples

### Chat Completions (OpenAI-Compatible API)

```bash
curl https://YOUR_NGROK_URL.ngrok-free.app/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "local",
    "messages": [
      {"role": "user", "content": "Hello!"}
    ],
    "temperature": 0.7
  }'
```

### List Available Models

```bash
curl https://YOUR_NGROK_URL.ngrok-free.app/v1/models
```

### Use With Any OpenAI Client

Point any OpenAI-compatible tool at your ngrok URL:

```python
from openai import OpenAI

client = OpenAI(
    base_url="https://YOUR_NGROK_URL.ngrok-free.app/v1",
    api_key="not-needed"
)

response = client.chat.completions.create(
    model="local",
    messages=[{"role": "user", "content": "Explain quantum computing."}]
)
print(response.choices[0].message.content)
```

## Architecture

```
┌──────────────┐     ┌──────────┐     ┌──────────────────┐
│   Your App   │────▶│  ngrok   │────▶│  llama.cpp Server│
│  (anywhere)  │     │  Tunnel  │     │  localhost:8080  │
└──────────────┘     └──────────┘     └──────────────────┘
```

All traffic is encrypted via ngrok's TLS. Your model and inference never leave your machine.

## Security Notes

- **Your llama.cpp server is only bound to localhost.** ngrok connects locally — there's no direct port exposed on the internet.
- **ngrok free tier** generates a random URL each session. Use a reserved domain (paid) for a consistent endpoint.
- **No authentication is added by this script.** If you need auth, configure it in llama.cpp or add a reverse proxy (e.g., Caddy, Nginx) between ngrok and llama.cpp.

## Troubleshooting

| Problem | Solution |
|---------|----------|
| `Failed to start ngrok tunnel` | Run `ngrok config add-authtoken <TOKEN>` |
| Connection refused | Make sure llama.cpp is running on the correct port |
| `ngrok: command not found` | Install ngrok from [ngrok.com](https://ngrok.com/download) |
| Tunnel drops | ngrok free tier has a 2-hour idle timeout. Restart with `python main.py` |

## License

MIT
