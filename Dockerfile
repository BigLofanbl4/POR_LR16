FROM cyberbotics/webots:R2025a-ubuntu22.04
USER root
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates python3 python-is-python3 xvfb xauth libgl1-mesa-dri && rm -rf /var/lib/apt/lists/*
ENV LIBGL_ALWAYS_SOFTWARE=1 PATH="/usr/local/webots:$PATH"
RUN command -v webots && command -v python3
WORKDIR /lab
COPY fetch_model.py .
RUN python3 fetch_model.py
COPY worlds worlds
COPY controllers controllers
ENTRYPOINT ["xvfb-run", "-a", "webots", "--batch", "--mode=fast", "--no-rendering", "--stdout", "--stderr", "/lab/worlds/square.wbt"]
