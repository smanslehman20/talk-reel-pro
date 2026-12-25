#!/bin/bash
# speech models (1.1 GB) from GitHub into ./mdl
mkdir -p mdl; for m in 1B 300M; do n=sherpa-onnx-omnilingual-asr-1600-languages-$m-ctc-int8-2025-11-12
[ -d mdl/$n ] || { curl -sSL -o $n.tar.bz2 https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/$n.tar.bz2 && tar xjf $n.tar.bz2 -C mdl; }; done; ls mdl
