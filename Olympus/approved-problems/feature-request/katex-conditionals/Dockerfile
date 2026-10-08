FROM public.ecr.aws/x8v8d7g8/mars-base:latest
WORKDIR /app
COPY package.json yarn.lock ./
RUN npm install --legacy-peer-deps --include=dev
RUN rm -f package-lock.json
COPY . .
CMD ["/bin/bash"]
