FROM public.ecr.aws/d3j8x8q7/olympus-base-rust:latest

WORKDIR /app

COPY . /app/

ENV CARGO_INCREMENTAL=0 \
    CARGO_PROFILE_DEV_DEBUG=0 \
    CARGO_PROFILE_TEST_DEBUG=0


RUN cargo install cargo-nextest --locked --version 0.9.114

RUN cargo fetch --locked
RUN cargo test --locked --no-run --lib \
      -p turso_core -p turso_parser -p core_tester
RUN cargo test --locked --no-run --tests \
      -p turso_core -p turso_parser -p core_tester

RUN if ! getent passwd 1000 >/dev/null; then \
        useradd --uid 1000 --create-home --shell /bin/bash model; \
    fi


RUN cargo_bin="$(dirname "$(readlink -f "$(command -v cargo)")")" \
 && cargo_home="$(dirname "$cargo_bin")" \
 && for b in cargo rustc rustup rustdoc rustfmt cargo-nextest; do \
        if [ -e "$cargo_bin/$b" ]; then \
            cp -f "$cargo_bin/$b" "/usr/local/bin/$b"; \
            chown 1000:1000 "/usr/local/bin/$b"; \
        fi; \
    done \
 && chown -R 1000:1000 "$cargo_home" \
 && if [ -d "$(dirname "$cargo_home")/.rustup" ]; then \
        chown -R 1000:1000 "$(dirname "$cargo_home")/.rustup"; \
    fi \
 && case "$cargo_home" in \
        /root*) chmod o+x /root ;; \
    esac \
 && chown -R 1000:1000 /app

RUN cargo_home="$(dirname "$(dirname "$(readlink -f "$(command -v cargo)")")")" \
 && mkdir -p /usr/local/cargo-runtime \
 && cp -a "$cargo_home/." /usr/local/cargo-runtime/ \
 && chown -R 1000:1000 /usr/local/cargo-runtime

ENV PATH="/usr/local/bin:${PATH}" \
    CARGO_HOME="/usr/local/cargo-runtime" \
    CARGO_NET_OFFLINE="true" \
    RUST_BACKTRACE="1"

CMD ["/bin/bash"]
