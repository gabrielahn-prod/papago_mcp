import os
from typing import Any

import httpx
from fastmcp import FastMCP
from dotenv import load_dotenv
from starlette.requests import Request
from starlette.responses import JSONResponse


PAPAGO_URL = "https://openapi.naver.com/v1/papago/n2mt"


load_dotenv()


def _get_env(*keys: str) -> str:
    for key in keys:
        value = os.getenv(key)
        if value:
            return value
    raise RuntimeError(f"Missing required environment variable. Tried: {', '.join(keys)}")


def _papago_headers() -> dict[str, str]:
    client_id = _get_env("clinetID", "clientID", "PAPAGO_CLIENT_ID")
    client_secret = _get_env("clientSecret", "CLIENT_SECRET", "PAPAGO_CLIENT_SECRET")
    return {
        "X-Naver-Client-Id": client_id,
        "X-Naver-Client-Secret": client_secret,
    }


async def _papago_translate(source: str, target: str, text: str, honorific: bool = False) -> dict[str, Any]:
    payload = {
        "source": source,
        "target": target,
        "text": text,
        "honorific": "true" if honorific else "false",
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(PAPAGO_URL, headers=_papago_headers(), data=payload)
        response.raise_for_status()
        return response.json()


mcp = FastMCP("papago-translator")


@mcp.custom_route("/health", methods=["GET"], include_in_schema=False)
async def health_check(_: Request) -> JSONResponse:
    return JSONResponse({"status": "ok", "server": "papago-translator"})


@mcp.tool
async def translate_text(source: str, target: str, text: str, honorific: bool = False) -> dict[str, Any]:
    """
    Translate text with Naver Papago.

    Args:
        source: Source language code, for example `ko`, `en`, `ja`.
        target: Target language code, for example `en`, `ko`, `ja`.
        text: Input text to translate.
        honorific: Use honorific translation style when supported.
    """
    if not text.strip():
        raise ValueError("text must not be empty")

    data = await _papago_translate(source=source, target=target, text=text, honorific=honorific)
    result = data.get("message", {}).get("result", {})

    return {
        "source": source,
        "target": target,
        "input_text": text,
        "translated_text": result.get("translatedText"),
        "engine_type": result.get("engineType"),
        "tar_lang_type": result.get("tarLangType"),
    }


@mcp.tool
async def detect_and_translate(target: str, text: str, honorific: bool = False) -> dict[str, Any]:
    """
    Translate text when the caller already knows the target language but not the exact source.

    Papago N2MT requires a source language. This helper uses `auto` as a practical default so the caller
    can provide only the target language in MCP workflows.
    """
    return await translate_text(source="auto", target=target, text=text, honorific=honorific)


if __name__ == "__main__":
    transport = os.getenv("FASTMCP_TRANSPORT", "streamable-http")
    host = os.getenv("FASTMCP_HOST", "0.0.0.0")
    port = int(os.getenv("FASTMCP_PORT", "8001"))
    mcp.run(transport=transport, host=host, port=port)
