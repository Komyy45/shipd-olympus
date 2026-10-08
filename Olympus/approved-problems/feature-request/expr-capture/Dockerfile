FROM public.ecr.aws/x8v8d7g8/mars-base:latest
WORKDIR /app
COPY . .
RUN go mod download
RUN go install github.com/jstemmer/go-junit-report/v2@latest
ENV PATH="/root/go/bin:${PATH}"
CMD ["/bin/bash"]
