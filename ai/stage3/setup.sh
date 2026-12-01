#!/bin/bash
# GitHub の計算機で、Showdown（2026-11-20 の f1040ec に固定）と対戦エンジンを用意する
set -e
mkdir -p ps && cd ps
git init -q
git remote add origin https://github.com/smogon/pokemon-showdown.git
git fetch -q --depth 1 origin f1040ecb5f5dba252e0e351e392dc409a5089ace
git checkout -q FETCH_HEAD
npm ci --no-audit --no-fund
node build
cd ../pebench && cargo build --release --bin pegame
nproc
