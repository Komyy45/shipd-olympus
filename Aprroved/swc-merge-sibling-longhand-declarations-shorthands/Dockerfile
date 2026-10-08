FROM public.ecr.aws/d3j8x8q7/olympus-base-rust:latest

WORKDIR /app

COPY --chown=1000:1000 . .

ENV CARGO_INCREMENTAL=0 \
    CARGO_PROFILE_DEV_DEBUG=0 \
    CARGO_PROFILE_TEST_DEBUG=0

RUN rm -rf /app/target && \
    cargo build --locked -p swc_css_minifier -p swc_html_minifier --all-targets && \
    chown -R 1000:1000 /app/target

RUN set +e; \
    cargo_path="$(command -v cargo)"; \
    if [ -n "$cargo_path" ]; then \
        cargo_bin="$(dirname "$(readlink -f "$cargo_path")")"; \
        cargo_home="$(dirname "$cargo_bin")"; \
        case "$cargo_home" in /root*) chmod o+x /root;; esac; \
        for b in cargo rustc rustup rustdoc rustfmt cargo-clippy clippy-driver cargo-nextest; do \
            [ -e "$cargo_bin/$b" ] && ln -sf "$cargo_bin/$b" "/usr/local/bin/$b"; \
        done; \
        chmod a+rx "$cargo_home" 2>/dev/null; \
        touch "$cargo_home/.package-cache" 2>/dev/null; \
        chmod a+rw "$cargo_home/.package-cache" 2>/dev/null; \
        for d in registry registry/cache registry/src git git/db git/checkouts; do \
            [ -d "$cargo_home/$d" ] && chmod a+rwx "$cargo_home/$d" 2>/dev/null; \
        done; \
        [ -d "$cargo_home/registry/index" ] && chmod -R a+rwX "$cargo_home/registry/index" 2>/dev/null; \
    fi; \
    :

ENV PATH="/usr/local/bin:${PATH}" \
    CARGO_NET_OFFLINE="true"

CMD ["/bin/bash"]
