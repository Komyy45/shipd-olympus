FROM public.ecr.aws/d3j8x8q7/olympus-base-python:latest

ENV PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    MPLBACKEND=Agg \
    PYTHONDONTWRITEBYTECODE=1 \
    SETUPTOOLS_SCM_PRETEND_VERSION_FOR_SIMPEG=0.25.2

WORKDIR /app
COPY . .

RUN pip install --no-cache-dir \
        numpy==2.5.3 \
        scipy==1.18.1 \
        pymatsolver==0.4.0 \
        discretize==0.12.0 \
        geoana==0.8.1 \
        libdlf==0.3.0 \
        matplotlib==3.11.1 \
        pandas==3.0.5 \
        scikit-learn==1.9.0 \
        choclo==0.3.2 \
        numba==0.67.0 \
        llvmlite==0.49.0 \
        scooby==0.11.2 \
        typing_extensions==4.16.0 \
        pytest==9.1.1 \
        setuptools==84.0.0 \
        setuptools_scm==10.2.3 \
    && pip install --no-cache-dir --no-deps --no-build-isolation -e . \
    && chmod -R a+rwX /app

CMD ["/bin/bash"]
