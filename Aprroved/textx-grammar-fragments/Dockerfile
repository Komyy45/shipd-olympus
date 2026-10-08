FROM public.ecr.aws/d3j8x8q7/olympus-base-python:latest

WORKDIR /app
COPY . .

RUN pip install --no-cache-dir \
        "Arpeggio==2.0.3" \
        "click==8.5.0" \
        "Jinja2==3.1.6" \
        "html5lib==1.1" \
        "pytest==9.1.1" \
        "flit_core>=3.8.0,<4" \
    && pip install --no-cache-dir --no-build-isolation --no-deps -e . \
    && pip install --no-cache-dir --no-build-isolation --no-deps \
        -e tests/functional/subcommands/example_project \
        -e tests/functional/registration/projects/types_dsl \
        -e tests/functional/registration/projects/flow_dsl \
        -e tests/functional/registration/projects/flow_codegen \
        -e tests/functional/registration/projects/data_dsl \
    && chmod -R a+rwX /app

CMD ["/bin/bash"]
