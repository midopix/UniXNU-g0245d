#!/bin/bash
wc -l $HOME/g0245d-clean/build-v1200.log
tr -d '\000' < $HOME/g0245d-clean/build-v1200.log | grep -ni "error" | grep -vi "warnings and" | head -30 | cut -c1-300
