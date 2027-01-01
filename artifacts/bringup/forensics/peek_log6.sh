#!/bin/bash
tr -d '\000' < $HOME/g0245d-clean/build-v1200.log | sed -n '35,46p' | grep -v "^ *|" | grep -v "note:" | cut -c1-400
