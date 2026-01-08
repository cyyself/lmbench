#!/usr/bin/env bash
pushd bin/aarch64-linux-gnu
export PATH=./:$PATH
CONFIG=CONFIG.m1
# Disable TSO
echo 0 | sudo tee /sys/kernel/m1tso/kernel
echo 0 | sudo tee /sys/kernel/m1tso/user
lmbench ${CONFIG} > ../../results/m1tso-disabled.txt 2> ../../results/m1tso-disabled.err
# Kernel TSO enabled, user TSO disabled
echo 1 | sudo tee /sys/kernel/m1tso/kernel
echo 0 | sudo tee /sys/kernel/m1tso/user
lmbench ${CONFIG} > ../../results/m1tso-kernel-enabled.txt 2> ../../results/m1tso-kernel-enabled.err
# Kernel TSO disabled, user TSO enabled
echo 0 | sudo tee /sys/kernel/m1tso/kernel
echo 1 | sudo tee /sys/kernel/m1tso/user
lmbench ${CONFIG} > ../../results/m1tso-user-enabled.txt 2> ../../results/m1tso-user-enabled.err
# Enable TSO
echo 1 | sudo tee /sys/kernel/m1tso/kernel
echo 1 | sudo tee /sys/kernel/m1tso/user
lmbench ${CONFIG} > ../../results/m1tso-enabled.txt 2> ../../results/m1tso-enabled.err
popd
