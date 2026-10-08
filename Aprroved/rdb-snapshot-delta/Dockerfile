FROM public.ecr.aws/d3j8x8q7/olympus-base-go:latest

ENV GOFLAGS=-buildvcs=false
ENV GOCACHE=/tmp/gocache
ENV GOMODCACHE=/tmp/gomod

WORKDIR /app
COPY . .

RUN GOBIN=/usr/local/bin go install github.com/jstemmer/go-junit-report/v2@v2.1.0 \
    && go mod download all \
    && go build ./... \
    && chmod -R a+rwX /tmp/gocache /tmp/gomod /app

CMD ["/bin/bash"]
