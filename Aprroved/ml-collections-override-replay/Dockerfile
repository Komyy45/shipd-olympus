FROM public.ecr.aws/d3j8x8q7/olympus-base-python:latest

WORKDIR /app

COPY . .

RUN pip install --no-cache-dir -e . "absl-py==2.3.1" "PyYAML==6.0.2" "pytest==8.4.2"

CMD ["/bin/bash"]
