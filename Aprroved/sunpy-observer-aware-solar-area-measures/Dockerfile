FROM public.ecr.aws/d3j8x8q7/olympus-base-python:latest

WORKDIR /app

COPY . .

ENV SETUPTOOLS_SCM_PRETEND_VERSION=8.1.0
ENV MPLBACKEND=Agg

RUN pip install --no-cache-dir \
        "numpy==2.5.3" \
        "scipy==1.18.1" \
        "astropy==8.0.1" \
        "pyerfa==2.0.1.5" \
        "matplotlib==3.11.2" \
        "contourpy==1.4.0" \
        "reproject==0.21.0" \
    && pip install --no-cache-dir -e ".[map,tests]"

CMD ["/bin/bash"]
