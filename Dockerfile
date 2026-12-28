FROM gcc:14

RUN apt-get update && apt-get install -y --no-install-recommends cmake python3 python-is-python3 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY . .

RUN cmake -S . -B build -DCMAKE_BUILD_TYPE=Release \
    && cmake --build build --config Release -j2
