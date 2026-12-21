#!/bin/bash
# Installs, or moves to this repo, the 4 GitHub Actions self-hosted runners of one Linux machine (4 copies = 4 jobs at
# once). They run as gitlab-runner, so the jobs keep their access to /home/CI_Script, the clip library and
# /dev/shm/bitstreams. A runner copy that is registered to another repo (Mo-Amine93/SVT-AV1-nightly-weekend) is
# stopped, unregistered locally and registered here; its folder and runner version are kept.
#
#   sudo bash setup_runners.sh Ubuntu11   # the machine's runner label (Ubuntu10..Ubuntu14); runners <label>-1..4
#
# It asks for the registration token: repo Settings -> Actions -> Runners -> New self-hosted runner (the token after
# --token on that page; it works for 1 hour and for all the machines).
set -euo pipefail

REPO_URL=https://github.com/svt-team/SVT-Testing_CI
VER=2.338.2
SHA256=baebf204307bac6193480852732f0aba2ae97b6c5597c244f4d5558390147c40   # from the v2.338.2 release notes
RUNNER_USER=gitlab-runner
BASE=/home/gitlab-runner
TGZ=$BASE/actions-runner-linux-x64-$VER.tar.gz

[ "$(id -u)" = 0 ] || { echo "run it with sudo"; exit 1; }
LABEL=${1:?"usage: sudo bash $0 Ubuntu10..Ubuntu14 (the machine's runner label)"}
case "$LABEL" in Ubuntu1[0-4]) ;; *) echo "label $LABEL: want Ubuntu10..Ubuntu14"; exit 1 ;; esac
echo "label $LABEL, repo $REPO_URL"

read -rsp "Registration token: " TOKEN; echo

for i in 1 2 3 4; do
    D=$BASE/actions-runner-$i
    # runner 2.33x keeps a second copy of the registration in .runner_migrated; config.sh refuses while either exists
    CFG=$D/.runner; [ -f "$CFG" ] || CFG=$D/.runner_migrated
    if [ -f "$CFG" ]; then
        if grep -q "\"gitHubUrl\": \"$REPO_URL\"" "$CFG"; then echo "$D is already registered here, skipping"; continue; fi
        echo "$D: moving from $(grep -o '"gitHubUrl": "[^"]*' "$CFG" | cut -d'"' -f4)"
        cd "$D"
        ./svc.sh stop || true
        ./svc.sh uninstall || true
        rm -f .runner .runner_migrated .credentials .credentials_rsaparams .service
    elif [ ! -x "$D/config.sh" ]; then
        if [ ! -f "$TGZ" ]; then
            sudo -u $RUNNER_USER curl -fsSL -o "$TGZ" \
                "https://github.com/actions/runner/releases/download/v$VER/actions-runner-linux-x64-$VER.tar.gz"
            echo "$SHA256  $TGZ" | sha256sum -c -
        fi
        sudo -u $RUNNER_USER mkdir -p "$D"
        sudo -u $RUNNER_USER tar xzf "$TGZ" -C "$D"
        [ "$i" = 1 ] && "$D/bin/installdependencies.sh"
    fi
    cd "$D"
    sudo -u $RUNNER_USER ./config.sh --unattended --url "$REPO_URL" --token "$TOKEN" \
        --name "$LABEL-$i" --labels "$LABEL" --work _work --replace
    ./svc.sh install $RUNNER_USER
    ./svc.sh start
done

echo "Done. Check: repo Settings -> Actions -> Runners should list $LABEL-1..4 as Idle with label $LABEL."
