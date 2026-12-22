"""Synthetic local SSE benchmark. Uses only the Python standard library."""
import argparse
import concurrent.futures
import json
import random
import time
import urllib.request

TASKS = [
    "Task 220. Write a complete Python function to merge overlapping intervals with extensive comments and 8 test cases.",
    "Write a helpful 700 word explanation of the difference between GPU prefill and decode, with practical examples.",
    "Return a JSON array of 30 mock electrical bid notices with project ID, school, city, date, scope, and bid number. Use realistic varied names.",
    "Write a Rust module implementing an LRU cache with a thorough suite of tests.",
]


def generate(port, prompt, limit, temperature=0):
    body = dict(model="test", messages=[dict(role="user", content=prompt)],
                stream=True, stream_options=dict(include_usage=True),
                temperature=temperature, seed=1201, max_tokens=limit, reasoning_effort="none")
    req = urllib.request.Request(f"http://127.0.0.1:{port}/v1/chat/completions",
                                 json.dumps(body).encode(), {"Content-Type": "application/json"})
    start = time.perf_counter()
    first, usage, output = None, {}, []
    with urllib.request.urlopen(req, timeout=300) as response:
        for line in response:
            if not line.startswith(b"data:"):
                continue
            data = line[5:].strip()
            if data == b"[DONE]":
                break
            if not data:
                continue
            event = json.loads(data)
            if event.get("error"):
                raise RuntimeError(event["error"])
            usage = event.get("usage") or usage
            for choice in event.get("choices", []):
                delta = choice.get("delta", {})
                if delta.get("content") or delta.get("reasoning_content"):
                    if first is None:
                        first = time.perf_counter()
                    output.append(delta.get("content") or "")
    end = time.perf_counter()
    if first is None or not usage:
        raise RuntimeError("Missing streamed output or usage")
    n = usage["completion_tokens"]
    p = usage["prompt_tokens"]
    c = (usage.get("prompt_tokens_details") or {}).get("cached_tokens", 0)
    print(f"port={port} input={p} cached={c} output={n} first={first-start:.3f}s "
          f"effective_prefill={(p-c)/(first-start):.1f} decode={(n-1)/(end-first):.1f}", flush=True)
    return n, "".join(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["decode", "parallel", "prefill", "all"])
    mode = parser.parse_args().mode
    if mode in ("decode", "all"):
        for i, task in enumerate(TASKS):
            print(["Python", "Prose", "JSON", "Rust"][i])
            generate(8311, task, 320, 0.25 if i == 3 else 0)
    if mode in ("parallel", "all"):
        with concurrent.futures.ThreadPoolExecutor(4) as pool:
            start = time.perf_counter()
            jobs = [pool.submit(generate, 8311+i, f"Assignment {i+1}. " +
                                TASKS[0].split(". ", 1)[1], 256) for i in range(4)]
            total = sum(j.result()[0] for j in jobs)
            print(f"aggregate including prompt={total/(time.perf_counter()-start):.1f} tok/s")
    if mode in ("prefill", "all"):
        rng = random.Random(16000)
        words = "alpha river stone window copper lantern meadow ember quartz harbor violet thunder maple orbit canvas pepper glacier ladder velvet compass".split()
        prompt = " ".join(f"{rng.choice(words)}{rng.randint(0,999)}" for _ in range(7200))
        for port in [8311, 8312]:
            _, answer = generate(port, f"Test {19000+port}. {prompt}\nReply only 3742.", 10)
            if "3742" not in answer:
                raise RuntimeError("Unexpected retrieval response")


if __name__ == "__main__":
    main()
