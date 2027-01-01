#!/bin/bash
tr -d '\000' < $HOME/g0245d-clean/build-v1200.log | grep -nE "error|Error|FAILED|fatal" | head -30
