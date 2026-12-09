FROM public.ecr.aws/docker/library/python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    HOME=/tmp \
    HELM_PUBLIC_MODE=1 \
    HELM_UI_ALLOW_TOOLS=0 \
    HELM_UI_M1_LIVE=0 \
    HELM_UI_SESSION_DIR=/tmp/helm_sessions \
    HELM_UI_CODEX_DAY=/nonexistent_codex \
    HELM_KOKORO_ONNX_PATH=/app/models/kokoro/kokoro-v1.0.int8.onnx \
    HELM_KOKORO_VOICES_PATH=/app/models/kokoro/voices-v1.0.bin \
    PHONEMIZER_ESPEAK_LIBRARY=/usr/local/lib/libespeak-ng.so \
    PORT=8080

RUN apt-get update -qq \
    && apt-get upgrade -y --no-install-recommends \
    && apt-get install -y --no-install-recommends ca-certificates curl espeak-ng libespeak-ng1 \
    && ln -sf "$(find /usr/lib -name 'libespeak-ng.so.1' | head -n 1)" /usr/local/lib/libespeak-ng.so \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd -g 10001 helm \
    && useradd -u 10001 -g 10001 -m -s /usr/sbin/nologin helm \
    && mkdir -p /app/models/kokoro /tmp/helm_sessions \
    && chown 10001:10001 /tmp/helm_sessions

WORKDIR /app
COPY requirements-docker.lock /tmp/requirements-docker.lock

RUN pip install --no-cache-dir --require-hashes -r /tmp/requirements-docker.lock \
    && rm -f /tmp/requirements-docker.lock \
    && curl -fsSL --max-filesize 20000000 "https://github.com/LittleHenderson/Lantern/archive/c90752ee3b30c7651da5cf587b27ed3f64449d10.tar.gz" -o /tmp/lantern.tar.gz \
    && printf '%s  %s\n' '2396542074ec13962959f098b5848e0c0b6f5ecec3e38e62a02a5bea581d056e' '/tmp/lantern.tar.gz' | sha256sum -c - \
    && pip install --no-cache-dir --no-deps --no-build-isolation /tmp/lantern.tar.gz \
    && rm -f /tmp/lantern.tar.gz

RUN curl -fsSL --max-filesize 110000000 https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.int8.onnx -o /tmp/kokoro-v1.0.int8.onnx \
    && curl -fsSL --max-filesize 40000000 https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin -o /tmp/voices-v1.0.bin \
    && printf '%s  %s\n%s  %s\n' \
        '6e742170d309016e5891a994e1ce1559c702a2ccd0075e67ef7157974f6406cb' '/tmp/kokoro-v1.0.int8.onnx' \
        'bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d' '/tmp/voices-v1.0.bin' | sha256sum -c - \
    && mv /tmp/kokoro-v1.0.int8.onnx /app/models/kokoro/kokoro-v1.0.int8.onnx \
    && mv /tmp/voices-v1.0.bin /app/models/kokoro/voices-v1.0.bin

COPY --chown=root:root . /app/

RUN python3 -c "from pathlib import Path; import helm_fwsp_self_inventory_builder as B; print(B.compile_self_inventory_to_fwsp(Path('/app/docs/working/helm_fwsp_self_inventory')))" \
    && python3 -c "from pathlib import Path; import helm_voicestudio_masters_fwsp as V; print(V.compile_voicestudio_masters_to_fwsp(Path('/app'), Path('/app/docs/working/helm_voicestudio_masters_fwsp'), delete_source_wavs=True))" \
    && chmod -R a-w /app

USER 10001:10001
EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
  CMD python3 -c "import http.client; c=http.client.HTTPConnection('127.0.0.1', 8080, timeout=4); c.request('GET', '/health'); r=c.getresponse(); raise SystemExit(0 if r.status==200 else 1)"

CMD ["uvicorn", "helm_public_cloud_app:app", "--host", "0.0.0.0", "--port", "8080", "--workers", "1", "--limit-concurrency", "64", "--timeout-keep-alive", "15", "--proxy-headers", "--forwarded-allow-ips=127.0.0.1,10.0.0.0/8,172.16.0.0/12,192.168.0.0/16", "--no-server-header"]
