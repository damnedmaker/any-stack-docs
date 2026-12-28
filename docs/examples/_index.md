# Examples

Complete manifests for one use each, simplest first. CI checks every one against the CRDs of the [session operator](../projects/session-operator.md) 0.20.0 and the [Matrix connector](../projects/matrix-connector.md) 0.7.1: an unknown field or kind fails. That check does not run a manifest, does not check the CEL rules of the CRDs and does not check that a named object or Secret exists.

| Example | What you get | Needs |
|---|---|---|
| [A chat agent in a Matrix room](chat-agent.md) | You write in a room and an agent answers there | Session operator, Matrix connector, a bot account |
