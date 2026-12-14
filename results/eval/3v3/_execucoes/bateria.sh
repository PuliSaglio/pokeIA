#!/usr/bin/env bash
# Bateria 3v3: A shaped+identidade, B sparse+identidade, C shaped sem identidade; 3 seeds x 300k.
cd "$(dirname "$0")/../../../.."
export POKEIA_SHOWDOWN_PORT=8001
jobs=()
for s in 1 2 3; do
  jobs+=("--reward shaped --seed $s --name 3v3-ppo-shaped-id-300k-s$s")
  jobs+=("--reward sparse --seed $s --name 3v3-ppo-sparse-id-300k-s$s")
  jobs+=("--reward shaped --seed $s --no-identity --name 3v3-ppo-shaped-noid-300k-s$s")
done
printf '%s\n' "${jobs[@]}" | xargs -P 4 -I{} sh -c '.venv/bin/python train_3v3.py --timesteps 300000 {} > results/eval/3v3/_execucoes/$(echo {} | sed "s/.*--name //").log 2>&1; echo "fim {} rc=$?"'
