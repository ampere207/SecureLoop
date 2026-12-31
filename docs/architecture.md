# Runtime architecture

WSL2 uses Docker Desktop's Linux engine. Separate Compose projects prevent collisions with existing lab containers and database volumes.

- secureloop-juice uses a dedicated bridge with one loopback port.
- secureloop-crapi uses an internal backend network. Only the web and mail interfaces also join a bridge with host port forwarding. Identity reads upstream demo keys through a read-only mount.

Loopback binding limits inbound access. Bridge-connected services can still reach external networks. Do not use real credentials.

The Juice Shop image revision label matches the pinned commit prefix (266448a). The crAPI checkout matches the original archive's application files. Its web image lacks a revision label, so exact source-to-image correspondence remains unverified. Build from pinned source before attributing a runtime change to a crAPI patch.
