FROM python:3.12-alpine AS builder
RUN pip install --no-cache-dir pyinstaller
RUN apk add --no-cache binutils
COPY app.py .
RUN pyinstaller --onefile --noconsole --strip --clean \
    --exclude-module _hashlib \
    --exclude-module _ssl \
    --exclude-module _md5 \
    --exclude-module _sha1 \
    --exclude-module _sha2 \
    --exclude-module _sha3 \
    --exclude-module _blake2 \
    --exclude-module ssl \
    --exclude-module hashlib \
    --exclude-module hmac \
    app.py

FROM scratch
COPY --from=builder /dist/app /app
COPY --from=builder /lib/ld-musl-x86_64.so.1 /lib/
COPY --from=builder /usr/lib/libz.so.1 /usr/lib/
ENV TMPDIR=/
EXPOSE 8080
ENTRYPOINT ["/app"]
