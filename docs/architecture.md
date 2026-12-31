# Runtime architecture

WSL2 uses Docker Desktop's Linux engine. Separate Compose projects prevent collisions with existing lab containers and database volumes.

- secureloop-juice uses a dedicated bridge with one loopback port.
- secureloop-crapi uses an internal backend network. Only the web and mail interfaces also join a bridge with host port forwarding. Identity reads upstream demo keys through a read-only mount.

Loopback binding limits inbound access. Bridge-connected services can still reach external networks. Do not use real credentials.

Source revisions and image digests are independent pins. Verify source-to-image correspondence before attributing runtime results to source changes. The crAPI revision comes from the Git archive header. The archive lacks Git history.
