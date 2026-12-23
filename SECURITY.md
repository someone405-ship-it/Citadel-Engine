# Security

Citadel Engine binds its UI and bridge to **localhost only**.

- Do not expose the UI port or bridge WebSocket to the network.
- Provider API keys stored via OS keychain / local profiles never leave the machine except to the chosen provider.
- Studio MCP and Figma MCP run under the user's own accounts and rate limits.
- Report security issues privately to the repository owner; do not open public issues with exploit details.
