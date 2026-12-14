set +e
mkdir -p /tmp/b && cd /tmp/b
python3 "$GITHUB_WORKSPACE/scripts/_probe.py" 2>&1
