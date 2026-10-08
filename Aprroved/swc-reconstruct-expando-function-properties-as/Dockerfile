FROM public.ecr.aws/d3j8x8q7/olympus-base-rust:latest
WORKDIR /app

COPY --chown=1000:1000 . .
ENV CARGO_PROFILE_DEV_DEBUG=0
ENV CARGO_INCREMENTAL=0

RUN set +e; \
    chown 1000:1000 /app; \
    cargo_path="$(command -v cargo)"; \
    if [ -n "$cargo_path" ]; then \
        cargo_bin="$(dirname "$(readlink -f "$cargo_path")")"; \
        cargo_home="$(dirname "$cargo_bin")"; \
        case "$cargo_home" in /root*) chmod o+rx /root;; esac; \
        for b in cargo rustc rustup rustdoc rustfmt cargo-clippy clippy-driver cargo-nextest; do \
            [ -e "$cargo_bin/$b" ] && ln -sf "$cargo_bin/$b" "/usr/local/bin/$b"; \
        done; \
        chown -R 1000:1000 "$cargo_home" 2>/dev/null; \
        rustup_home="$(dirname "$cargo_home")/.rustup"; \
        [ -d "$rustup_home" ] && chown -R 1000:1000 "$rustup_home" 2>/dev/null; \
        [ -d /usr/local/rustup ] && chown -R 1000:1000 /usr/local/rustup 2>/dev/null; \
    fi; \
    :
USER 1000
RUN cargo install cargo-nextest --version 0.9.132 --locked
RUN cargo fetch --locked

RUN cargo build --locked -p swc_typescript --tests
RUN cargo nextest run --no-run -p swc_typescript
ENV CARGO_NET_OFFLINE=true
CMD ["/bin/bash"]
