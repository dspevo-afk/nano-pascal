# nano-pascal

Run Mistral 5 Nano (NemoChonk 95B A7B Preview) on four 16 GB Tesla P100 PCIe cards. This independent Strata build serves a main agent and three workers from one copy of the weights. It targets Linux x86-64 and CUDA compute capability 6.0.

On a Dell C4130, a 15,858-token cold prompt took **13.86 seconds to first token**. Four concurrent Python requests generated **203.7 tokens/s combined** including prompt time. These are synthetic measurements on one machine. See [results and method](#measurements) before comparing hardware.

## What you need

- Four free 16 GB P100s with working CUDA peer access between neighboring cards. Check topology with `nvidia-smi topo -m`. Leave the GPUs free of other models. The middle cards had under 100 MiB spare on the reference system.
- Ubuntu 24.04, NVIDIA driver 580.196.11, CUDA toolkit 12.9, CMake 3.24+, a C++20 compiler, Python 3 and Bash were used here. Use a toolkit with offline sm_60 support. The host had 251 GiB usable RAM and unlimited locked memory for the engine. Check `ulimit -l`.
- From [Unsloth’s GGUF distribution](https://huggingface.co/unsloth/NemoChonk-Nano-95B-A7B-Preview-GGUF), download the two UD-Q4_K_XL shards and the Q8_0 MTP file into one directory. Check the model terms separately.

```text
NemoChonk-Nano-95B-A7B-Preview-UD-Q4_K_XL-00001-of-00002.gguf
NemoChonk-Nano-95B-A7B-Preview-UD-Q4_K_XL-00002-of-00002.gguf
mtp-NemoChonk-Nano-95B-A7B-Preview-Q8_0.gguf
```

## Build and run

The standalone source already includes the changes. No upstream checkout or extra patch step is necessary. Run as an ordinary user. The scripts build in this directory and leave other services alone.

```bash
git clone https://github.com/dspevo-afk/nano-pascal.git
cd nano-pascal
export CUDA_HOME=/usr/local/cuda
JOBS=6 ./build.sh
./serve.sh --unit
MODEL_DIR=/absolute/path/to/gguf ./serve.sh
```

The default model folder is `./models`. To lower the 80 GiB shared host cache budget, set `CACHE_MIB=16384` for a 16 GiB budget. This does not free GPU memory. The cache holds up to 256 prefix snapshots and disappears on restart.

Use a second shell after loading. The endpoints speak OpenAI-style chat completions on loopback with **no authentication**. Use only with trusted local clients. Do not expose the ports publicly. The launcher is for text inference. Vision helpers, agent orchestration and an authenticated gateway are outside this release.

| Port | Role | Configured context per request |
| --- | --- | ---: |
| 8311 | Main | 1,048,576 |
| 8312–8314 | Dedicated workers | 262,144 |
| 8310 | Shared queue for those same three workers | 262,144 |

```bash
curl -fsS http://127.0.0.1:8311/health
curl -fsS http://127.0.0.1:8311/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{"model":"nano","messages":[{"role":"user","content":"What is 6 times 7?"}],"max_tokens":64,"reasoning_effort":"none","temperature":0}'
python3 benchmark.py all
```

Set the client base URL to `http://127.0.0.1:8311/v1` for the main agent and `http://127.0.0.1:8310/v1` for pooled workers. The limits above are configured capacities. Simultaneous full-window quality and speed have not been established.

## Measurements

Two Intel Xeon E5-2680 v3 CPUs and four P100 PCIe GPUs. The bundled client ran against the tuned local engine with the same source and settings. [Raw run](results.txt). Times vary with prompt, temperature, prior cache use and concurrency.

| Test | Result |
| --- | ---: |
| Python, 320 output tokens | 68.3 tok/s |
| Explanatory prose | 61.9 tok/s |
| Synthetic bid JSON | 69.3 tok/s |
| Rust | 71.5 tok/s |
| Four simultaneous Python responses | 58.9–61.1 tok/s each |
| Main cold prefill, 15,858 tokens | 1,144 tok/s |

Decode excludes the first token. Aggregate rate includes prefill and uses wall time. Effective prefill divides uncached input tokens by time to first token. Use only cold runs with cached=0 for the long-input comparison. Ignore the decode field for two-token replies. Restart between cold trials. Use `python3 benchmark.py decode`, `parallel` or `prefill` to isolate tests.

## Tuning notes

- Block boundaries 0/11/21/31/40 keep experts resident. Adjacent GPU stages hand off tiles independently. Short prompts use smaller tiles. Attention index mirrors reduce peer reads over the first 131,072 main or 24,576 worker tokens.
- The Pascal implementation uses additional trunk quantization, FP16 operations and selected Q8 weights. The output can differ from other runtimes. Routing stays on the GPU for eligible small decode batches.
- Native MTP proposes one token using 65,536 ranked token IDs. The main model verifies with all 262,144 logits. To compare, restart with `DEPTH=2 ./serve.sh` using the same MODEL_DIR. On paired 320-token tests, changing depth from two to one took prose from 52.4 to 61.9 tok/s and Python from 63.7 to 68.2 tok/s. Generated text can vary.
- For a startup comparison of serial and pipelined logits, run `NC_VALIDATE=5377 NC_DIRECT_CHECK=1 ./serve.sh`. Inspect the validation and direct-check lines in stderr. Use the default settings for timing.

## Troubleshooting and provenance

If startup fails, check free VRAM, peer access, locked-memory limits and port conflicts on 8310–8314. A CUDA architecture error usually warrants checking which nvcc CMake found and rebuilding in a fresh build directory. This setup has only been exercised on the listed hardware.

[Combined patch](strata-a4ef6f0.patch) against the Strata a4ef6f0 archive, verified with git apply --check. Apply only to that clean base. The included source subset is sufficient to build by itself.

Credit to the Strata contributors and zzzprojectpage for the upstream engine and Pascal kernels. Read [NOTICE](NOTICE.md), [Strata MIT terms](LICENSE-Strata) and the [custom MITNC-1.0 license](LICENSE), including its Section 2 restrictions, before use or redistribution.
