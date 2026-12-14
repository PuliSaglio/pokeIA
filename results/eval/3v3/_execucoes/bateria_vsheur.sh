#!/usr/bin/env bash
# Bateria 3v3 extra: configuração C (shaped, sem identidade) treinada contra o SimpleHeuristicsPlayer; 3 seeds x 300k.
cd "$(dirname "$0")/../../../.."
export POKEIA_SHOWDOWN_PORT=8001
for s in 1 2 3; do echo "--reward shaped --seed $s --no-identity --opponent heuristic --name 3v3-ppo-shaped-noid-vsheur-300k-s$s"; done \
  | xargs -P 3 -I{} sh -c '.venv/bin/python train_3v3.py --timesteps 300000 {} > results/eval/3v3/_execucoes/$(echo {} | sed "s/.*--name //").log 2>&1; echo "fim {} rc=$?"'
