#!/bin/bash
# Driver: remaining Phase A sweeps, two waves, 3 schemes concurrent.
cd ~/crypto-deep-research
PY=./micromamba\ run\ -p\ ./sage-env\ python

wave1() {
  ./micromamba run -p ./sage-env python -m trust.run_sweep --schemes Kyber768 --profile fast --workers 2 > /tmp/sweep_Kyber768.log 2>&1 &
  ./micromamba run -p ./sage-env python -m trust.run_sweep --schemes ML-DSA-65 --profile fast --workers 2 > /tmp/sweep_ML-DSA-65.log 2>&1 &
  ./micromamba run -p ./sage-env python -m trust.run_sweep --schemes Frodo640 --profile fast --workers 2 > /tmp/sweep_Frodo640.log 2>&1 &
  wait
}
wave2() {
  ./micromamba run -p ./sage-env python -m trust.run_sweep --schemes Kyber1024 --profile lite --workers 2 > /tmp/sweep_Kyber1024.log 2>&1 &
  ./micromamba run -p ./sage-env python -m trust.run_sweep --schemes ML-DSA-87 --profile lite --workers 2 > /tmp/sweep_ML-DSA-87.log 2>&1 &
  ./micromamba run -p ./sage-env python -m trust.run_sweep --schemes NTRU-HRSS-701 --profile fast --workers 2 > /tmp/sweep_NTRU-HRSS-701.log 2>&1 &
  wait
}
wave3() {
  ./micromamba run -p ./sage-env python -m trust.run_sweep --schemes Hawk-512 --profile fast --workers 2 > /tmp/sweep_Hawk-512.log 2>&1 &
  ./micromamba run -p ./sage-env python -m trust.run_sweep --schemes Frodo976 --profile lite --workers 2 > /tmp/sweep_Frodo976.log 2>&1 &
  wait
}
wave4() {
  ./micromamba run -p ./sage-env python -m trust.run_sweep --schemes Hawk-1024 --profile lite --workers 2 > /tmp/sweep_Hawk-1024.log 2>&1 &
  ./micromamba run -p ./sage-env python -m trust.run_sweep --schemes Frodo1344 --profile lite --workers 2 > /tmp/sweep_Frodo1344.log 2>&1 &
  wait
}
wave1; wave2; wave3; wave4
./micromamba run -p ./sage-env python -m trust.summarize
echo ALL_SWEEPS_DONE
