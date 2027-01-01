FROM bkimminich/juice-shop@sha256:9bbaecc41791f00b002bc65931cc5ff355fbdb941fa72b06558c18dace43197b
COPY --chown=65532:0 build/routes/login.js /juice-shop/build/routes/login.js
COPY --chown=65532:0 build/routes/search.js /juice-shop/build/routes/search.js
COPY --chown=65532:0 build/lib/insecurity.js /juice-shop/build/lib/insecurity.js
LABEL secureloop.source-revision="8dfeaf9f921a5c72a56669a77cadfa534c8b68c6"
