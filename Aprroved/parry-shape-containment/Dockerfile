FROM public.ecr.aws/d3j8x8q7/olympus-base-rust:latest

ENV CARGO_HOME=/opt/cargo
ENV PATH=/opt/cargo/bin:${PATH}

WORKDIR /app
COPY . .


RUN sed -i '/^kiss3d = /d' crates/parry2d/Cargo.toml crates/parry3d/Cargo.toml \
    && cargo generate-lockfile \
    && cargo fetch \
    && cargo build --workspace \
    && chmod -R a+rwX /app /opt/cargo

ENV CARGO_NET_OFFLINE=true

CMD ["/bin/bash"]
