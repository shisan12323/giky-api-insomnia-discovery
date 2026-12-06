# Giky API MCP discovery collection for Insomnia

Use this Insomnia collection to inspect the connection sequence and public tool definitions for [Giky API](https://gikyapi.com/). It shows the version negotiation, the initialized notification, and the JSON Schema exposed by `list_models` and `get_model`. Use it to answer questions such as which parameters a media integration can supply before selecting a model.

The requests are ordinary HTTP JSON-RPC messages. They target a local fixture by default and contain no API key, media file or generation call. Request scripts pass a negotiated 2025-series protocol revision and an MCP session ID only when the server supplies one. The fixture can return compact JSON or a completed server-sent events response. Open-ended event subscriptions and the 2026 stateless protocol are outside this collection.

## Reproduce the local test

Install [Inso CLI](https://developer.konghq.com/inso-cli/) and use Python 3. Start the synthetic fixture, then run the collection in a separate terminal:

    python3 fixture.py --mode stateful
    inso run collection 'Giky API MCP discovery' --workingDir giky-mcp.insomnia.yaml --ci

The collection should pass three assertions. The optional `--mode stateless` fixture keeps the legacy initialization sequence but sends no session ID and responds with JSON. The data and tool definitions are synthetic. Neither path connects to Giky API or calls a model.

## Explore the documented live service

For a separate live check, use a new local collection copy, review the environment, and point it at the documented `https://gikyapi.com/mcp` endpoint only if your network permits it. You can also use [Run in Insomnia](https://app.insomnia.rest/run?mcp=https%3A%2F%2Fgikyapi.com%2Fmcp), which requires the desktop app and sign-in. That shortcut is a documented installer link, while verification here covered Inso CLI and the isolated fixture.

Giky documents anonymous model catalog discovery. Account tasks require your own authorized OAuth session or API key. A generation request can spend prepaid credits. No such requests are included. If an access error appears, stop and check your permission and the [Giky API MCP setup](https://gikyapi.com/docs/mcp/).
