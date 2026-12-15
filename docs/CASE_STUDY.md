# When is a second model call safe?

A customer sends two questions in quick succession while another chat is waiting for a reply. Running every update serially makes the second customer wait behind unrelated work. Starting every generation immediately can reverse the order of answers and overload the model.

## Preserve order at the worker

The worker counts pending AI messages before waiting for a per-chat lock. The lock covers the answer path, including delivery. Other chats can proceed as shared capacity permits. Once the last pending message leaves, the worker releases the chat bookkeeping. This keeps coordination local to one worker. A distributed deployment would need routing or coordination across workers.

## Decide from the failure signal

Consider two synthetic failure sequences.

| First attempt | What the worker knows | Decision |
| --- | --- | --- |
| HTTP 503 with Retry-After | The service contract indicates capacity was refused before generation | Bound the delay and allow up to two retries |
| Deadline exceeded | Inference may already have started | Report the failure and stop |

A 503 without the delay header also stops the sequence. The distinction depends on preserving the meaning of that header across the service boundary. A generic retry policy on every server error could duplicate work.

## Evidence and limits

The reviewed private test cases cover same-chat ordering, cross-chat parallelism, bounded busy retries, malformed retry delays and reply splitting. These cases describe intended behavior and were inspected alongside the implementation. The private suite and live integrations were not run for this showcase.

The [public tests](../examples/test_demo.py) cover only the synthetic handler. Measuring latency, throughput or answer quality would require a separate evaluation with a specified model, workload and hardware.
