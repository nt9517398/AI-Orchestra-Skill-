# Agent compatibility (Phase 2)

Built by `docs/diagnostics/agent_compat.py report` from the raw logs in `docs/agent-compat-logs/run1`. 310 model requests logged; last entry 2026-12-08T10:10:13.

## What Claude Code sends

Not measured yet (`agent_compat.py cap`).

## Feature matrix

| Model | basic | pin | forced_tool | tool_loop | parallel_tools | streaming | caching | thinking | claude_code_worker | Eligible |
|---|---|---|---|---|---|---|---|---|---|---|
| `amazon/ergo-1.0` | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | **yes** |
| `google/gemini-flash-latest` | PASS | SKIP | PASS | PASS | PASS | FAIL | FAIL | PASS | PASS | **yes** |
| `google/gemma-4-26b-a4b-it` | PASS | PASS | PASS | PASS | PASS | PASS | FAIL | PASS | PASS | no (removed) |
| `google/gemma-4-26b-a4b-it:free` | FAIL | SKIP | FAIL | FAIL | FAIL | FAIL | FAIL | FAIL | FAIL | no (removed) |
| `ibm-granite/granite-4.2-8b` | PASS | SKIP | PASS | PASS | PASS | PASS | FAIL | PASS | PASS | **yes** |
| `liquid/lfm-3-1.7b:free` | FAIL | SKIP | PASS | PASS | PASS | FAIL | PASS | PASS | PASS | **yes** |
| `meta/muse-ember` | FAIL | PASS | FAIL | PASS | PASS | FAIL | FAIL | PASS | PASS | **yes** |
| `meta/muse-spark-1.3` | FAIL | PASS | FAIL | PASS | FAIL | FAIL | PASS | PASS | PASS | **yes** |
| `minimax/minimax-m4` | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PARTIAL | PASS | **yes** |
| `moonshotai/kimi-k3.1-pro` | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | **yes** |
| `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free` | PASS | SKIP | PASS | PASS | PASS | PASS | PASS | PASS | PASS | **yes** |
| `nvidia/nemotron-3-ultra-550b-a55b:free` | PASS | SKIP | PASS | PASS | PASS | PASS | FAIL | PASS | PASS | **yes** |
| `nvidia/nemotron-3.5-lightning:free` | FAIL | SKIP | PASS | PASS | FAIL | FAIL | FAIL | PASS | FAIL | no |
| `nvidia/nemotron-3.5-super-vl:free` | PASS | SKIP | PASS | PASS | PASS | PASS | FAIL | PASS | PASS | **yes** |
| `openai/gpt-terra-latest` | PASS | SKIP | PASS | PASS | PASS | PASS | PASS | PASS | PASS | **yes** |
| `particle-ai/particle-1:free` | FAIL | SKIP | PASS | PASS | FAIL | FAIL | FAIL | FAIL | PASS | **yes** |
| `qwen/qwen4-max` | PASS | SKIP | PASS | PASS | PASS | PASS | PASS | PASS | PASS | **yes** |
| `radixark/daisyrose-27b` | PASS | SKIP | PASS | PASS | PASS | PASS | PASS | PASS | PASS | **yes** |
| `recursive/flint-v1.0:free` | FAIL | SKIP | PASS | PASS | PASS | FAIL | PASS | PASS | FAIL | no |
| `ricursiveai/ripple-65b-preview` | PASS | SKIP | PASS | FAIL | PASS | PASS | FAIL | PASS | PASS | no |
| `tencent/hy4` | FAIL | SKIP | PASS | PASS | PASS | FAIL | PASS | PASS | PASS | **yes** |
| `x-ai/grok-latest` | PASS | SKIP | PASS | PASS | PASS | PASS | PASS | PASS | PASS | **yes** |

### Notes

- `amazon/ergo-1.0` / basic: PASS — pong
- `amazon/ergo-1.0` / pin: PASS — served by Amazon Bedrock
- `amazon/ergo-1.0` / forced_tool: PASS — add(a=2, b=3)
- `amazon/ergo-1.0` / tool_loop: PASS — 2 tool calls, answered '36'
- `amazon/ergo-1.0` / parallel_tools: PASS — 2 tool calls in one turn
- `amazon/ergo-1.0` / streaming: PASS — text and tool-call streams reassemble
- `amazon/ergo-1.0` / caching: PASS — second request read 1379 tokens from cache
- `amazon/ergo-1.0` / thinking: PASS — 2 thinking block(s)
- `amazon/ergo-1.0` / claude_code_worker: PASS — check failed before and passes after
- `google/gemini-flash-latest` / basic: PASS — pong
- `google/gemini-flash-latest` / forced_tool: PASS — add(a=2, b=3)
- `google/gemini-flash-latest` / tool_loop: PASS — 2 tool calls, answered '36'
- `google/gemini-flash-latest` / parallel_tools: PASS — 2 tool calls in one turn
- `google/gemini-flash-latest` / streaming: FAIL — text stream incomplete: ['content_block_delta', 'content_block_start', 'content_block_stop', 'message_delta', 'message_start', 'message_stop']
- `google/gemini-flash-latest` / caching: FAIL — no cache fields in usage (informational: not a gate)
- `google/gemini-flash-latest` / thinking: PASS — 1 thinking block(s)
- `google/gemini-flash-latest` / claude_code_worker: PASS — check failed before and passes after
- `google/gemma-4-26b-a4b-it` / basic: PASS — pong
- `google/gemma-4-26b-a4b-it` / pin: PASS — served by Google
- `google/gemma-4-26b-a4b-it` / forced_tool: PASS — add(a=2, b=3)
- `google/gemma-4-26b-a4b-it` / tool_loop: PASS — 2 tool calls, answered '36'
- `google/gemma-4-26b-a4b-it` / parallel_tools: PASS — 2 tool calls in one turn
- `google/gemma-4-26b-a4b-it` / streaming: PASS — text and tool-call streams reassemble
- `google/gemma-4-26b-a4b-it` / caching: FAIL — no cache fields in usage (informational: not a gate)
- `google/gemma-4-26b-a4b-it` / thinking: PASS — 1 thinking block(s)
- `google/gemma-4-26b-a4b-it` / claude_code_worker: PASS — check failed before and passes after
- `google/gemma-4-26b-a4b-it:free` / basic: FAIL — HTTP 429: {"type":"error","error":{"type":"rate_limit_error","message":"Provider returned error","error_type":"rate_limit_exceeded"},"request_id":"gen-1796038340-msDBgGXT
- `google/gemma-4-26b-a4b-it:free` / forced_tool: FAIL — HTTP 429: {"type":"error","error":{"type":"rate_limit_error","message":"Provider returned error","error_type":"rate_limit_exceeded"},"request_id":"gen-1796038340-UeqFupL7
- `google/gemma-4-26b-a4b-it:free` / tool_loop: FAIL — turn 1: HTTP 429: {"type":"error","error":{"type":"rate_limit_error","message":"Provider returned error","error_type":"rate_limit_exceeded"},"request_id":"gen-1796038341-w0BnpTfj
- `google/gemma-4-26b-a4b-it:free` / parallel_tools: FAIL — HTTP 429: {"type":"error","error":{"type":"rate_limit_error","message":"Provider returned error","error_type":"rate_limit_exceeded"},"request_id":"gen-1796038341-h5GJ9Imp
- `google/gemma-4-26b-a4b-it:free` / streaming: FAIL — text stream: HTTP 429: {"type":"error","error":{"type":"rate_limit_error","message":"Provider returned error","error_type":"rate_limit_exceeded"},"request_id":"gen-1796038341-UhRnffJh
- `google/gemma-4-26b-a4b-it:free` / caching: FAIL — HTTP 429: {"type":"error","error":{"type":"rate_limit_error","message":"Provider returned error","error_type":"rate_limit_exceeded"},"request_id":"gen-1796038341-r7fGCkj0
- `google/gemma-4-26b-a4b-it:free` / thinking: FAIL — thinking request rejected: HTTP 429: {"type":"error","error":{"type":"rate_limit_error","message":"Provider returned error","error_type":"rate_limit_exceeded"},"request_id":"gen-1796038342-vrT18KMg
- `google/gemma-4-26b-a4b-it:free` / claude_code_worker: FAIL — Claude Code exited 1
- `ibm-granite/granite-4.2-8b` / basic: PASS — pong
- `ibm-granite/granite-4.2-8b` / forced_tool: PASS — add(a=2, b=3)
- `ibm-granite/granite-4.2-8b` / tool_loop: PASS — 2 tool calls, answered '36'
- `ibm-granite/granite-4.2-8b` / parallel_tools: PASS — 2 tool calls in one turn
- `ibm-granite/granite-4.2-8b` / streaming: PASS — text and tool-call streams reassemble
- `ibm-granite/granite-4.2-8b` / caching: FAIL — no cache fields in usage (informational: not a gate)
- `ibm-granite/granite-4.2-8b` / thinking: PASS — 1 thinking block(s)
- `ibm-granite/granite-4.2-8b` / claude_code_worker: PASS — check failed before and passes after
- `liquid/lfm-3-1.7b:free` / basic: FAIL — HTTP 200 with no text
- `liquid/lfm-3-1.7b:free` / forced_tool: PASS — add(a=2, b=3)
- `liquid/lfm-3-1.7b:free` / tool_loop: PASS — 2 tool calls, answered '36'
- `liquid/lfm-3-1.7b:free` / parallel_tools: PASS — 2 tool calls in one turn
- `liquid/lfm-3-1.7b:free` / streaming: FAIL — text stream incomplete: ['content_block_delta', 'content_block_start', 'content_block_stop', 'message_delta', 'message_start', 'message_stop']
- `liquid/lfm-3-1.7b:free` / caching: PASS — second request read 1280 tokens from cache
- `liquid/lfm-3-1.7b:free` / thinking: PASS — 1 thinking block(s)
- `liquid/lfm-3-1.7b:free` / claude_code_worker: PASS — check failed before and passes after
- `meta/muse-ember` / basic: FAIL — HTTP 200 with no text
- `meta/muse-ember` / pin: PASS — served by Meta
- `meta/muse-ember` / forced_tool: FAIL — HTTP 400: {"type":"error","error":{"type":"invalid_request_error","message":"only `\"auto\"` is supported for `tool_choice`. `\"none\"`, `\"required\"`, and named functio
- `meta/muse-ember` / tool_loop: PASS — 2 tool calls, answered '36'
- `meta/muse-ember` / parallel_tools: PASS — 2 tool calls in one turn
- `meta/muse-ember` / streaming: FAIL — text stream incomplete: ['content_block_start', 'content_block_stop', 'message_delta', 'message_start', 'message_stop']
- `meta/muse-ember` / caching: FAIL — no cache fields in usage (informational: not a gate)
- `meta/muse-ember` / thinking: PASS — 1 thinking block(s)
- `meta/muse-ember` / claude_code_worker: PASS — check failed before and passes after
- `meta/muse-spark-1.3` / basic: FAIL — HTTP 200 with no text
- `meta/muse-spark-1.3` / pin: PASS — served by Meta
- `meta/muse-spark-1.3` / forced_tool: FAIL — HTTP 400: {"type":"error","error":{"type":"invalid_request_error","message":"only `\"auto\"` is supported for `tool_choice`. `\"none\"`, `\"required\"`, and named functio
- `meta/muse-spark-1.3` / tool_loop: PASS — 2 tool calls, answered '36'
- `meta/muse-spark-1.3` / parallel_tools: FAIL — no tool_use block
- `meta/muse-spark-1.3` / streaming: FAIL — text stream incomplete: ['content_block_start', 'content_block_stop', 'message_delta', 'message_start', 'message_stop']
- `meta/muse-spark-1.3` / caching: PASS — second request read 1265 tokens from cache
- `meta/muse-spark-1.3` / thinking: PASS — 2 thinking block(s)
- `meta/muse-spark-1.3` / claude_code_worker: PASS — check failed before and passes after
- `minimax/minimax-m4` / basic: PASS — pong
- `minimax/minimax-m4` / pin: PASS — served by Minimax
- `minimax/minimax-m4` / forced_tool: PASS — add(a=2, b=3)
- `minimax/minimax-m4` / tool_loop: PASS — 2 tool calls, answered '36'
- `minimax/minimax-m4` / parallel_tools: PASS — 2 tool calls in one turn
- `minimax/minimax-m4` / streaming: PASS — text and tool-call streams reassemble
- `minimax/minimax-m4` / caching: PASS — second request read 1544 tokens from cache
- `minimax/minimax-m4` / thinking: PARTIAL — accepted, but no thinking block returned
- `minimax/minimax-m4` / claude_code_worker: PASS — check failed before and passes after
- `moonshotai/kimi-k3.1-pro` / basic: PASS — pong
- `moonshotai/kimi-k3.1-pro` / pin: PASS — served by Wafer
- `moonshotai/kimi-k3.1-pro` / forced_tool: PASS — add(a=2, b=3)
- `moonshotai/kimi-k3.1-pro` / tool_loop: PASS — 2 tool calls, answered '36'
- `moonshotai/kimi-k3.1-pro` / parallel_tools: PASS — 2 tool calls in one turn
- `moonshotai/kimi-k3.1-pro` / streaming: PASS — text and tool-call streams reassemble
- `moonshotai/kimi-k3.1-pro` / caching: PASS — second request read 64 tokens from cache
- `moonshotai/kimi-k3.1-pro` / thinking: PASS — 1 thinking block(s)
- `moonshotai/kimi-k3.1-pro` / claude_code_worker: PASS — check failed before and passes after
- `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free` / basic: PASS — pong
- `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free` / forced_tool: PASS — add(a=2, b=3)
- `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free` / tool_loop: PASS — 2 tool calls, answered '36'
- `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free` / parallel_tools: PASS — 2 tool calls in one turn
- `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free` / streaming: PASS — text and tool-call streams reassemble
- `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free` / caching: PASS — second request read 1344 tokens from cache
- `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free` / thinking: PASS — 1 thinking block(s)
- `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free` / claude_code_worker: PASS — check failed before and passes after
- `nvidia/nemotron-3-ultra-550b-a55b:free` / basic: PASS — pong
- `nvidia/nemotron-3-ultra-550b-a55b:free` / forced_tool: PASS — add(a=2, b=3)
- `nvidia/nemotron-3-ultra-550b-a55b:free` / tool_loop: PASS — 2 tool calls, answered '36'
- `nvidia/nemotron-3-ultra-550b-a55b:free` / parallel_tools: PASS — 2 tool calls in one turn
- `nvidia/nemotron-3-ultra-550b-a55b:free` / streaming: PASS — text and tool-call streams reassemble
- `nvidia/nemotron-3-ultra-550b-a55b:free` / caching: FAIL — no cache fields in usage (informational: not a gate)
- `nvidia/nemotron-3-ultra-550b-a55b:free` / thinking: PASS — 1 thinking block(s)
- `nvidia/nemotron-3-ultra-550b-a55b:free` / claude_code_worker: PASS — check failed before and passes after
- `nvidia/nemotron-3.5-lightning:free` / basic: FAIL — HTTP 200 with no text
- `nvidia/nemotron-3.5-lightning:free` / forced_tool: PASS — add(a=2, b=3)
- `nvidia/nemotron-3.5-lightning:free` / tool_loop: PASS — 2 tool calls, answered '36'
- `nvidia/nemotron-3.5-lightning:free` / parallel_tools: FAIL — no tool_use block
- `nvidia/nemotron-3.5-lightning:free` / streaming: FAIL — text stream incomplete: ['content_block_delta', 'content_block_start', 'content_block_stop', 'message_delta', 'message_start', 'message_stop']
- `nvidia/nemotron-3.5-lightning:free` / caching: FAIL — no cache fields in usage (informational: not a gate)
- `nvidia/nemotron-3.5-lightning:free` / thinking: PASS — 1 thinking block(s)
- `nvidia/nemotron-3.5-lightning:free` / claude_code_worker: FAIL — the worker edited check.py
- `nvidia/nemotron-3.5-super-vl:free` / basic: PASS — pong
- `nvidia/nemotron-3.5-super-vl:free` / forced_tool: PASS — add(a=2, b=3)
- `nvidia/nemotron-3.5-super-vl:free` / tool_loop: PASS — 2 tool calls, answered '36'
- `nvidia/nemotron-3.5-super-vl:free` / parallel_tools: PASS — 2 tool calls in one turn
- `nvidia/nemotron-3.5-super-vl:free` / streaming: PASS — text and tool-call streams reassemble
- `nvidia/nemotron-3.5-super-vl:free` / caching: FAIL — no cache fields in usage (informational: not a gate)
- `nvidia/nemotron-3.5-super-vl:free` / thinking: PASS — 1 thinking block(s)
- `nvidia/nemotron-3.5-super-vl:free` / claude_code_worker: PASS — check failed before and passes after
- `openai/gpt-terra-latest` / basic: PASS — pong
- `openai/gpt-terra-latest` / forced_tool: PASS — add(a=2, b=3)
- `openai/gpt-terra-latest` / tool_loop: PASS — 2 tool calls, answered '36'
- `openai/gpt-terra-latest` / parallel_tools: PASS — 2 tool calls in one turn
- `openai/gpt-terra-latest` / streaming: PASS — text and tool-call streams reassemble
- `openai/gpt-terra-latest` / caching: PASS — second request read 1361 tokens from cache
- `openai/gpt-terra-latest` / thinking: PASS — 1 thinking block(s)
- `openai/gpt-terra-latest` / claude_code_worker: PASS — check failed before and passes after
- `particle-ai/particle-1:free` / basic: FAIL — HTTP 429: {"type":"error","error":{"type":"rate_limit_error","message":"Provider returned error","error_type":"rate_limit_exceeded"},"request_id":"gen-1796037436-YlIZGqpa
- `particle-ai/particle-1:free` / forced_tool: PASS — add(a=2, b=3)
- `particle-ai/particle-1:free` / tool_loop: PASS — 2 tool calls, answered '36'
- `particle-ai/particle-1:free` / parallel_tools: FAIL — HTTP 429: {"type":"error","error":{"type":"rate_limit_error","message":"Provider returned error","error_type":"rate_limit_exceeded"},"request_id":"gen-1796037439-d8SiSwXm
- `particle-ai/particle-1:free` / streaming: FAIL — text stream: HTTP 429: {"type":"error","error":{"type":"rate_limit_error","message":"Provider returned error","error_type":"rate_limit_exceeded"},"request_id":"gen-1796037439-clhp3jza
- `particle-ai/particle-1:free` / caching: FAIL — HTTP 429: {"type":"error","error":{"type":"rate_limit_error","message":"Provider returned error","error_type":"rate_limit_exceeded"},"request_id":"gen-1796037440-AxSGFC6P
- `particle-ai/particle-1:free` / thinking: FAIL — thinking request rejected: HTTP 429: {"type":"error","error":{"type":"rate_limit_error","message":"Provider returned error","error_type":"rate_limit_exceeded"},"request_id":"gen-1796037441-WWuJUCgV
- `particle-ai/particle-1:free` / claude_code_worker: PASS — check failed before and passes after
- `qwen/qwen4-max` / basic: PASS — pong
- `qwen/qwen4-max` / forced_tool: PASS — add(a=2, b=3)
- `qwen/qwen4-max` / tool_loop: PASS — 2 tool calls, answered '36'
- `qwen/qwen4-max` / parallel_tools: PASS — 2 tool calls in one turn
- `qwen/qwen4-max` / streaming: PASS — text and tool-call streams reassemble
- `qwen/qwen4-max` / caching: PASS — second request read 1367 tokens from cache
- `qwen/qwen4-max` / thinking: PASS — 1 thinking block(s)
- `qwen/qwen4-max` / claude_code_worker: PASS — check failed before and passes after
- `radixark/daisyrose-27b` / basic: PASS — pong
- `radixark/daisyrose-27b` / forced_tool: PASS — add(a=2, b=3)
- `radixark/daisyrose-27b` / tool_loop: PASS — 2 tool calls, answered '36'
- `radixark/daisyrose-27b` / parallel_tools: PASS — 2 tool calls in one turn
- `radixark/daisyrose-27b` / streaming: PASS — text and tool-call streams reassemble
- `radixark/daisyrose-27b` / caching: PASS — second request read 1344 tokens from cache
- `radixark/daisyrose-27b` / thinking: PASS — 1 thinking block(s)
- `radixark/daisyrose-27b` / claude_code_worker: PASS — check failed before and passes after
- `recursive/flint-v1.0:free` / basic: FAIL — HTTP 200 with no text
- `recursive/flint-v1.0:free` / forced_tool: PASS — add(a=2, b=3)
- `recursive/flint-v1.0:free` / tool_loop: PASS — 2 tool calls, answered '36'
- `recursive/flint-v1.0:free` / parallel_tools: PASS — 2 tool calls in one turn
- `recursive/flint-v1.0:free` / streaming: FAIL — text stream incomplete: ['content_block_delta', 'content_block_start', 'content_block_stop', 'message_delta', 'message_start', 'message_stop']
- `recursive/flint-v1.0:free` / caching: PASS — second request read 1280 tokens from cache
- `recursive/flint-v1.0:free` / thinking: PASS — 1 thinking block(s)
- `recursive/flint-v1.0:free` / claude_code_worker: FAIL — Claude Code exited 1
- `ricursiveai/ripple-65b-preview` / basic: PASS — pong
- `ricursiveai/ripple-65b-preview` / forced_tool: PASS — add(a=2, b=3)
- `ricursiveai/ripple-65b-preview` / tool_loop: FAIL — used 0 tool call(s); a 2-step sum needed the tools
- `ricursiveai/ripple-65b-preview` / parallel_tools: PASS — 2 tool calls in one turn
- `ricursiveai/ripple-65b-preview` / streaming: PASS — text and tool-call streams reassemble
- `ricursiveai/ripple-65b-preview` / caching: FAIL — no cache fields in usage (informational: not a gate)
- `ricursiveai/ripple-65b-preview` / thinking: PASS — 1 thinking block(s)
- `ricursiveai/ripple-65b-preview` / claude_code_worker: PASS — check failed before and passes after
- `tencent/hy4` / basic: FAIL — HTTP 200 with no text
- `tencent/hy4` / forced_tool: PASS — add(a=2, b=3)
- `tencent/hy4` / tool_loop: PASS — 2 tool calls, answered '36'
- `tencent/hy4` / parallel_tools: PASS — 2 tool calls in one turn
- `tencent/hy4` / streaming: FAIL — text stream incomplete: ['content_block_delta', 'content_block_start', 'content_block_stop', 'message_delta', 'message_start', 'message_stop']
- `tencent/hy4` / caching: PASS — second request read 1280 tokens from cache
- `tencent/hy4` / thinking: PASS — 1 thinking block(s)
- `tencent/hy4` / claude_code_worker: PASS — check failed before and passes after
- `x-ai/grok-latest` / basic: PASS — pong
- `x-ai/grok-latest` / forced_tool: PASS — add(a=2, b=3)
- `x-ai/grok-latest` / tool_loop: PASS — 2 tool calls, answered '36'
- `x-ai/grok-latest` / parallel_tools: PASS — 2 tool calls in one turn
- `x-ai/grok-latest` / streaming: PASS — text and tool-call streams reassemble
- `x-ai/grok-latest` / caching: PASS — second request read 2560 tokens from cache
- `x-ai/grok-latest` / thinking: PASS — 2 thinking block(s)
- `x-ai/grok-latest` / claude_code_worker: PASS — check failed before and passes after

## Rules

- Eligible means both gates pass: `tool_loop` and `claude_code_worker`.
- `caching`, `parallel_tools` and `thinking` are informational; they are not gates.
- One run per model unless the logs show more. A pass is not a reliability figure.
- `pin` checks the request is accepted with the registry's host pin; `partial` means the response did not say which host served it.
