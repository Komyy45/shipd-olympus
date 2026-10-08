FROM public.ecr.aws/d3j8x8q7/olympus-base-rust:latest

WORKDIR /app

COPY . /app/

ENV CARGO_INCREMENTAL=0 \
    CARGO_TERM_COLOR=never \
    CARGO_BUILD_JOBS=1 \
    CARGO_PROFILE_DEV_DEBUG=0 \
    CARGO_PROFILE_TEST_DEBUG=0

RUN set -eu; \
    existing="$(getent passwd 1000 | cut -d: -f1 || true)"; \
    if [ -n "$existing" ] && [ "$existing" != "model" ]; then \
        userdel -f "$existing" 2>/dev/null || true; \
    fi; \
    existing_group="$(getent group 1000 | cut -d: -f1 || true)"; \
    if [ -n "$existing_group" ] && [ "$existing_group" != "model" ]; then \
        groupdel "$existing_group" 2>/dev/null || true; \
    fi; \
    getent group model >/dev/null || groupadd -g 1000 model; \
    getent passwd model >/dev/null || useradd -u 1000 -g model -m -s /bin/bash model

RUN cargo install cargo-nextest --locked --version 0.9.143

RUN if [ -f Cargo.lock ]; then cargo fetch --locked; else cargo fetch; fi \
 && mkdir -p /app/.cargo \
 && cargo vendor --versioned-dirs /app/vendor >> /app/.cargo/config.toml

ENV CARGO_NET_OFFLINE=true

RUN cargo build --workspace --offline
RUN cargo build --offline --all-features -p rune
RUN cargo build --offline --all-features -p rune --lib --tests

RUN set -eu; \
    cargo_bin="$(dirname "$(readlink -f "$(command -v cargo)")")"; \
    cargo_home="$(dirname "$cargo_bin")"; \
    parent="$(dirname "$cargo_home")"; \
    for t in cargo rustc rustup rustdoc rustfmt; do \
        if [ -e "$cargo_bin/$t" ]; then ln -sf "$cargo_bin/$t" "/usr/local/bin/$t"; fi; \
    done; \
    nextest="$(command -v cargo-nextest || true)"; \
    if [ -n "$nextest" ]; then cp -f "$(readlink -f "$nextest")" /usr/local/bin/cargo-nextest; fi; \
    mkdir -p /usr/local/cargo-runtime; \
    case "$cargo_home" in /root*) chmod o+rx /root;; esac; \
    case "$parent" in /root*) chmod o+rx /root;; esac; \
    chown -R 1000:1000 "$cargo_home" /usr/local/cargo-runtime /usr/local/bin /app; \
    if [ -d "$parent/.rustup" ]; then chown -R 1000:1000 "$parent/.rustup"; fi; \
    if [ -d /usr/local/rustup ]; then chown -R 1000:1000 /usr/local/rustup; fi; \
    chmod -R u+rwX,go+rX "$cargo_home"; \
    su -s /bin/sh -c "cargo --version && rustc --version && cargo nextest --version" model

ENV PATH=/usr/local/bin:$PATH \
    CARGO_HOME=/usr/local/cargo-runtime \
    RUST_BACKTRACE=1

CMD ["/bin/bash"]
