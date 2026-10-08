FROM public.ecr.aws/d3j8x8q7/olympus-base-rust:latest
WORKDIR /app
COPY . .

ENV CARGO_PROFILE_DEV_DEBUG=0 \
    CARGO_INCREMENTAL=0

RUN set -eu; \
    if ! id model >/dev/null 2>&1; then \
        useradd -m -u 1000 -s /bin/bash model 2>/dev/null \
        || usermod -l model "$(getent passwd 1000 | cut -d: -f1)"; \
    fi; \
    id model

RUN cargo fetch --locked
RUN cargo build --locked -p gleam-core

RUN cargo test --locked -p gleam-core --lib --no-run

RUN set +e; \
    cargo_path="$(command -v cargo)"; \
    if [ -n "$cargo_path" ]; then \
        cargo_bin="$(dirname "$(readlink -f "$cargo_path")")"; \
        cargo_home="$(dirname "$cargo_bin")"; \
        case "$cargo_home" in /root*) chmod o+x /root;; esac; \
        for b in cargo rustc rustup rustdoc rustfmt cargo-clippy clippy-driver; do \
            [ -e "$cargo_bin/$b" ] && ln -sf "$cargo_bin/$b" "/usr/local/bin/$b"; \
        done; \
        chown -R model:model "$cargo_home" 2>/dev/null; \
        rustup_home="$(dirname "$cargo_home")/.rustup"; \
        [ -d "$rustup_home" ] && chown -R model:model "$rustup_home" 2>/dev/null; \
        [ -d /usr/local/rustup ] && chown -R model:model /usr/local/rustup 2>/dev/null; \
        [ -d /usr/local/cargo ] && chown -R model:model /usr/local/cargo 2>/dev/null; \
    fi; \
    chown -R model:model /app 2>/dev/null; \
    :

ENV PATH="/usr/local/bin:${PATH}" \
    CARGO_NET_OFFLINE="true"
CMD ["/bin/bash"]
