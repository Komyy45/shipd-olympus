FROM public.ecr.aws/d3j8x8q7/olympus-base-rust:latest

WORKDIR /app

COPY . .

ENV CARGO_PROFILE_DEV_DEBUG=0

RUN cargo install cargo-nextest --version 0.9.132 --locked

RUN cargo fetch --locked
RUN cargo build --locked -p datafusion

RUN cargo test --locked -p datafusion --no-run --test config_from_env

RUN set +e; \
    cargo_path="$(command -v cargo)"; \
    if [ -n "$cargo_path" ]; then \
        cargo_bin="$(dirname "$(readlink -f "$cargo_path")")"; \
        cargo_home="$(dirname "$cargo_bin")"; \
        case "$cargo_home" in /root*) chmod o+x /root;; esac; \
        for b in cargo rustc rustup rustdoc rustfmt cargo-clippy clippy-driver cargo-nextest; do \
            [ -e "$cargo_bin/$b" ] && ln -sf "$cargo_bin/$b" "/usr/local/bin/$b"; \
        done; \
        chown -R 1000:1000 "$cargo_home" 2>/dev/null; \
        rustup_home="$(dirname "$cargo_home")/.rustup"; \
        [ -d "$rustup_home" ] && chown -R 1000:1000 "$rustup_home" 2>/dev/null; \
        [ -d /usr/local/rustup ] && chown -R 1000:1000 /usr/local/rustup 2>/dev/null; \
    fi; \
    chown -R 1000:1000 /app 2>/dev/null; \
    :

ENV PATH="/usr/local/bin:${PATH}" \
    CARGO_NET_OFFLINE="true"

CMD ["/bin/bash"]
