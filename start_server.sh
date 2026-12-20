#!/bin/bash
pkill -f "api_server.py.*3012" || true
nohup python3 /root/shaadi_replica/api_server.py > /root/shaadi_replica/server.log 2>&1 &
echo "Shaadi Matrimony Replica started in background on port 3012."
