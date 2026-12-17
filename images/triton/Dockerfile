# Two-part build. The NVIDIA Triton+vLLM base is ~28 GB unpacked, so build.sh does NOT docker-build
# FROM it: this file only produces the small *layer* (llama.cpp CPU server + Triton model repo),
# which build.sh then appends onto the base image inside the registry with `crane append`.
ARG LLAMA_CPP_TAG=b11459
FROM ubuntu:24.04 AS llama
ARG LLAMA_CPP_TAG
RUN apt-get update && apt-get install -y --no-install-recommends build-essential cmake git ca-certificates && rm -rf /var/lib/apt/lists/*
RUN git clone --depth 1 --branch ${LLAMA_CPP_TAG} https://github.com/ggml-org/llama.cpp /src
WORKDIR /src
# AVX-512 + VNNI build for the i5-1135G7 (no AVX512-BF16); static so it only needs libc from the base image.
RUN cmake -B build -DCMAKE_BUILD_TYPE=Release -DGGML_NATIVE=OFF -DGGML_AVX2=ON -DGGML_FMA=ON -DGGML_F16C=ON \
      -DGGML_AVX512=ON -DGGML_AVX512_VNNI=ON -DGGML_OPENMP=OFF -DBUILD_SHARED_LIBS=OFF -DLLAMA_CURL=OFF \
      -DLLAMA_BUILD_TESTS=OFF -DLLAMA_BUILD_EXAMPLES=OFF -DLLAMA_BUILD_SERVER=ON -DLLAMA_USE_PREBUILT_UI=OFF -DLLAMA_BUILD_UI=OFF \
      -DCMAKE_EXE_LINKER_FLAGS="-static-libstdc++ -static-libgcc" \
 && cmake --build build --target llama-server -j4 \
 && strip build/bin/llama-server

FROM scratch AS layer
COPY --from=llama /src/build/bin/llama-server /opt/bolt/bin/llama-server
COPY model_repo/ /opt/model_repo/
