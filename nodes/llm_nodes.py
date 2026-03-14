"""AgentAZAll ComfyUI nodes — OpenAI-compatible LLM interface.

Zero external dependencies — uses stdlib urllib only.
Works with Ollama, LM Studio, llama.cpp server, vLLM, or any
OpenAI-compatible /v1/chat/completions endpoint.
"""

import json
import re
import time
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

# Strip <think>…</think> blocks (Qwen, DeepSeek reasoning models)
_THINK_RE = re.compile(r"<think>.*?</think>\s*", re.DOTALL)


class AgentAZAll_LLM:
    """Query an OpenAI-compatible LLM endpoint.

    Self-contained node with zero extra dependencies.
    Default URL points to Ollama's local API.
    """

    CATEGORY = "AgentAZAll/LLM"
    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("response",)
    FUNCTION = "query"

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "system_prompt": ("STRING", {
                    "multiline": True, "forceInput": True,
                }),
                "user_prompt": ("STRING", {
                    "multiline": True, "forceInput": True,
                }),
            },
            "optional": {
                "api_url": ("STRING", {
                    "default": "http://localhost:11434/v1/chat/completions",
                    "multiline": False,
                }),
                "model": ("STRING", {
                    "default": "default",
                    "multiline": False,
                }),
                "max_tokens": ("INT", {
                    "default": 1024, "min": 64, "max": 16384, "step": 64,
                }),
                "temperature": ("FLOAT", {
                    "default": 0.7, "min": 0.0, "max": 2.0, "step": 0.05,
                }),
                "timeout": ("INT", {
                    "default": 120, "min": 10, "max": 600, "step": 10,
                }),
            },
        }

    @classmethod
    def IS_CHANGED(cls, **kwargs):
        return float("nan")

    def query(self, system_prompt, user_prompt, api_url="",
              model="default", max_tokens=1024, temperature=0.7,
              timeout=120):
        if not api_url:
            api_url = "http://localhost:11434/v1/chat/completions"

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]

        payload = {
            "model": model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "stream": False,
        }

        data = json.dumps(payload).encode("utf-8")
        req = Request(
            api_url, data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        start = time.time()
        try:
            with urlopen(req, timeout=timeout) as resp:
                result = json.loads(resp.read().decode("utf-8"))

            elapsed_ms = int((time.time() - start) * 1000)
            text = result["choices"][0]["message"].get("content", "") or ""

            # Strip <think> blocks from reasoning models
            if "<think>" in text:
                text = _THINK_RE.sub("", text)

            text = text.strip()
            tokens = result.get("usage", {}).get("total_tokens", 0)

            if not text:
                return (f"[LLM_ERROR] Empty response after {elapsed_ms}ms",)

            return (text,)

        except HTTPError as e:
            body = ""
            try:
                body = e.read().decode()[:200]
            except Exception:
                pass
            return (f"[LLM_ERROR] HTTP {e.code}: {body}",)

        except URLError as e:
            return (f"[LLM_ERROR] Connection failed: {e.reason}",)

        except Exception as e:
            return (f"[LLM_ERROR] {type(e).__name__}: {e}",)
