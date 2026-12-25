#!/bin/bash
# 在 Docker 里跑脚本：./run.sh cad check.py zero   /   ./run.sh sim t_body.py 0 1
# 先建镜像：docker build -t xiake-cad . && docker build -t xiake-sim -f Dockerfile.sim .
cd "$(dirname "$0")"; mkdir -p out/clips out/video dl; i=$1; shift
exec docker run --rm --network none -v "$PWD":/w -v "$PWD/out":/out -v "$PWD/dl":/dl:ro -v "$(git rev-parse --show-toplevel)":/r:ro -w /w -e OPENBLAS_NUM_THREADS=1 -e PYTHONDONTWRITEBYTECODE=1 xiake-$i python3 "$@"
