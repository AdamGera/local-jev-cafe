"""Replay the demo's recorded orders through the running café's voice model."""

import argparse
import asyncio
import json
from pathlib import Path
import subprocess

from websockets.asyncio.client import connect


AUDIO_DIR = Path(__file__).resolve().parent / "public" / "audio"
CHUNK_BYTES = 2560 * 4  # 160 ms of 16 kHz mono Float32 PCM, as sent by the browser.
ORDER = (("latte", "drink", "Latte"), ("iced", "temp", "Iced"), ("oat", "milk", "Oat milk"))


def read_clip(path: Path) -> bytes:
    result = subprocess.run(
        ["ffmpeg", "-nostdin", "-v", "error", "-i", str(path), "-ar", "16000", "-ac", "1", "-f", "f32le", "-"],
        check=True,
        stdout=subprocess.PIPE,
    )
    # Leave a pause at either end for the same voice activity detection used in the café.
    return bytes(CHUNK_BYTES) + result.stdout + bytes(CHUNK_BYTES * 6)


async def receive(socket) -> dict:
    return json.loads(await asyncio.wait_for(socket.recv(), timeout=15))


async def replay(port: int, language: str) -> None:
    async with connect(f"ws://127.0.0.1:{port}/ws?lang={language}") as socket:
        state = await receive(socket)
        if state.get("active_step") != "drink" or state.get("language") != language:
            raise RuntimeError(f"The café did not open a new {language} order.")

        for clip, step, value in ORDER:
            audio = read_clip(AUDIO_DIR / language / f"{clip}.mp3")
            for offset in range(0, len(audio), CHUNK_BYTES):
                await socket.send(audio[offset:offset + CHUNK_BYTES])
            state = await receive(socket)
            selection = state.get("selection")
            if selection != {"step": step, "value": value}:
                raise RuntimeError(f"{language}/{clip}: expected {value!r}; café returned {selection or state['type']}.")
            print(f"{language}: {value}")

        if not state.get("complete"):
            raise RuntimeError(f"The {language} order is incomplete.")


async def main(port: int) -> None:
    for language in ("en", "ar", "ja"):
        await replay(port, language)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765, help="Port of the running local café (default: 8765)")
    try:
        asyncio.run(main(parser.parse_args().port))
    except (OSError, subprocess.CalledProcessError, RuntimeError, TimeoutError) as error:
        parser.exit(1, f"Demo replay failed. Make sure the local café and ffmpeg are available. {error}\n")
