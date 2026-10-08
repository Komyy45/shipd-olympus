FROM public.ecr.aws/d3j8x8q7/olympus-base-rust:latest

ENV CARGO_HOME=/opt/cargo
ENV RUSTUP_HOME=/opt/rustup
ENV PATH=/opt/cargo/bin:${PATH}

WORKDIR /app

COPY . .

# Build only the workspace libraries here, not the test binaries: in the
# base (pre-solution) image the new test file references the not-yet-added
# exported-fold-tags test and would fail to compile at build time. test.sh compiles the
# tests at run time and emits synthetic failures when that compile fails.
RUN cargo build --locked --workspace \
    && cargo fetch \
    && chmod -R a+rX /opt/cargo /opt/rustup \
    && for f in /opt/cargo/bin/*; do ln -sf "$f" /usr/local/bin/; done \
    && chown -R 1000:1000 /app

# trustfall_stubgen tests spawn nested `cargo test --no-run` against generated
# code in temp dirs. Without this, those nested invocations try to update the
# crates.io index over the network, which is unavailable at container runtime.
ENV CARGO_NET_OFFLINE=true

CMD ["/bin/bash"]
