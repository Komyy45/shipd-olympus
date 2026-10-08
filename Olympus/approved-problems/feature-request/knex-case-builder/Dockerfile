FROM public.ecr.aws/x8v8d7g8/mars-base:latest
WORKDIR /app
COPY . .
ENV NODE_ENV=development
ENV DB="sqlite3 postgres pgnative mysql mysql2 mssql oracledb cockroachdb"
RUN npm install --include=dev --ignore-scripts && \
    npm rebuild sqlite3 && \
    npm install --no-save mocha-junit-reporter --ignore-scripts
CMD ["/bin/bash"]
