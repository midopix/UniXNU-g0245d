#!/bin/bash
tr -d '\000' < $HOME/g0245d-clean/build-v1200.log | sed -n '20,50p' | cut -c1-240
