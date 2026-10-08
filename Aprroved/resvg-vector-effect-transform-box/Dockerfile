FROM public.ecr.aws/d3j8x8q7/olympus-base-rust:latest
WORKDIR /app
COPY . .
RUN cargo install cargo2junit \
    && cargo fetch --locked \
    && cargo build --workspace --locked \
    && cargo test --workspace --no-run --locked \
    && chmod -R a+rwX /app /opt/cargo
CMD ["/bin/bash"]
