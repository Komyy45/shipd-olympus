FROM public.ecr.aws/d3j8x8q7/olympus-base-rust:latest

WORKDIR /app

COPY . /app/

ENV CARGO_INCREMENTAL=0 \
    CARGO_PROFILE_DEV_DEBUG=0 \
    CARGO_PROFILE_TEST_DEBUG=0

ENV RHAI_TEST_FEATURES=grain,internals,metadata,serde,debugging

RUN cargo fetch

RUN mkdir -p /app/.cargo \
 && cargo vendor /app/vendor >> /app/.cargo/config.toml

RUN cargo test --no-run --lib --features "$RHAI_TEST_FEATURES" \
 && cargo test --no-run --test modules --features "$RHAI_TEST_FEATURES" \
 && cargo test --no-run --test grain --features "$RHAI_TEST_FEATURES"

RUN if ! getent passwd 1000 >/dev/null; then \
        useradd --uid 1000 --create-home --shell /bin/bash model; \
    fi

RUN cargo_bin="$(dirname "$(readlink -f "$(command -v cargo)")")" \
 && cargo_home="$(dirname "$cargo_bin")" \
 && for tool in cargo rustc rustup rustdoc rustfmt; do \
        if [ -e "$cargo_bin/$tool" ]; then \
            cp -f "$cargo_bin/$tool" "/usr/local/bin/$tool"; \
            chown 1000:1000 "/usr/local/bin/$tool"; \
        fi; \
    done \
 && chown -R 1000:1000 "$cargo_home" \
 && if [ -d "$(dirname "$cargo_home")/.rustup" ]; then \
        chown -R 1000:1000 "$(dirname "$cargo_home")/.rustup"; \
    fi \
 && case "$cargo_home" in \
        /root*) chmod o+x /root ;; \
    esac

RUN cargo_home="$(dirname "$(dirname "$(readlink -f "$(command -v cargo)")")")" \
 && mkdir -p /usr/local/cargo-runtime \
 && cp -a "$cargo_home/." /usr/local/cargo-runtime/ \
 && chown -R 1000:1000 /usr/local/cargo-runtime \
 && chown -R 1000:1000 /app

ENV PATH="/usr/local/bin:${PATH}" \
    CARGO_HOME="/usr/local/cargo-runtime" \
    CARGO_NET_OFFLINE="true" \
    RUST_BACKTRACE="1"

RUN cargo test --no-run --offline --test grain --features "$RHAI_TEST_FEATURES"

CMD ["/bin/bash"]
