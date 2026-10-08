FROM public.ecr.aws/d3j8x8q7/olympus-base-python:latest

WORKDIR /app

COPY . .

RUN python3 -c "import packaging.version" \
    && chmod -R a+rwX /app

CMD ["/bin/bash"]
