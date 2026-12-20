"""Adaptador opcional a una instancia dedicada de llama-server en loopback."""

import json
import sys
import time
from http.client import HTTPConnection
from pathlib import Path

from base import digest, dump, initial, read, save, verify
from fases import Experimento


def solicitar(port, route, body):
    connection = HTTPConnection("127.0.0.1", port, timeout=99)
    try:
        connection.request(
            "POST", route, dump(body), {"Content-Type": "application/json"}
        )
        res = connection.getresponse()
        if res.status != 200:
            raise RuntimeError(f"HTTP {res.status} en {route}")
        for line in res:
            if not line.startswith(b"data: "):
                continue
            if line.strip() == b"data: [DONE]":
                break
            yield json.loads(line[6:])
    finally:
        connection.close()


def inferir(msg, port):
    list(solicitar(port, "/slots/0?action=erase", {}))
    start = time.monotonic()
    body = {
        "model": "qwen4-local",
        "messages": msg,
        "seed": 71231,
        "temperature": 0,
        "max_tokens": 384,
        "stream": True,
        "stream_options": {"include_usage": True},
        "timings_per_token": True,
    }
    usage = {}
    timings = {}
    answer = ""
    first = finish = None
    for event in solicitar(port, "/v1/chat/completions", body):
        if time.monotonic() - start > 100:
            raise TimeoutError("Presupuesto superado")
        usage = event.get("usage") or usage
        timings = event.get("timings") or timings
        for c in event.get("choices", []):
            delta = c.get("delta") or {}
            answer += delta.get("content") or ""
            if first is None and (answer or delta.get("reasoning_content")):
                first = time.monotonic() - start
            finish = c.get("finish_reason") or finish
    tokens = {
        "input": usage["prompt_tokens"],
        "output": usage["completion_tokens"],
        "cached": (usage.get("prompt_tokens_details") or {}).get(
            "cached_tokens", timings.get("cache_n")
        ),
        "reasoning": (usage.get("completion_tokens_details") or {}).get(
            "reasoning_tokens"
        ),
        "prefill": timings.get("prompt_n"),
        "decode": timings.get("predicted_n"),
    }
    if not finish:
        raise RuntimeError("Respuesta incompleta")
    return {
        "prompt": digest(dump(msg)),
        "answer": answer,
        "seconds": time.monotonic() - start,
        "call": {"tokens": tokens, "ttft_s": first, "finish": finish, "error": None},
        "resources": {},
    }


def generar(src, out, port):
    verify(src)
    out.mkdir()

    def lote(stage, plans):
        folder = out / stage
        folder.mkdir()
        for ident, msg in plans.items():
            save(folder / (ident + ".json"), inferir(msg, port))
            print(stage, ident, flush=True)
            time.sleep(5)

    lote("initial", initial(src))
    for stage in ["adquirir", "adaptar", "fin"]:
        exp = Experimento(src, out)
        if exp.adquirir() and exp.destino():
            return
        lote(stage, read(out / (stage + ".json")))
    raise RuntimeError("Etapa no prevista")


if __name__ == "__main__":
    generar(Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3]))
