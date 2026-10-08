FROM public.ecr.aws/d3j8x8q7/olympus-base:latest
WORKDIR /app
COPY . .
RUN go mod download
RUN go install github.com/jstemmer/go-junit-report/v2@latest
ENV GOPATH="/root/go"
ENV PATH="/root/go/bin:${PATH}"
CMD ["/bin/bash"]
