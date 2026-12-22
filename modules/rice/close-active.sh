# Called only by the isolated toggle binding. Exit 1 before dispatch to
# delegate startup, stale caches and busy lifecycle operations to rice-shell.
[[ ${BRIANOS_SESSION:-} == 1 && -n ${XDG_RUNTIME_DIR:-} ]] || exit 1
cache=$XDG_RUNTIME_DIR/brianos-ipc-path.json
[[ -r $cache ]] || exit 1
exec 9>>"$HOME/.local/state/brianos-arch/rice/shell.lock"
flock -n 9 || exit 1
read -r pid config < <(jq -er '[.pid,.path] | @tsv' "$cache") || exit 1
[[ $pid =~ ^[1-9][0-9]*$ && -O /proc/$pid && $config == /nix/store/*-brianos-source-* ]] || exit 1
[[ $config == */shell.qml || -f $config/shell.qml ]] || exit 1
mapfile -d '' -t argv < "/proc/$pid/cmdline"
[[ ${argv[0]:-} == */bin/quickshell && ${argv[1]:-} == -p && ${argv[2]:-} == "$config" ]] || exit 1
[[ ${#argv[@]} == 3 || ( ${#argv[@]} == 4 && ${argv[3]} == --no-duplicate ) ]] || exit 1

# The IPC acknowledgement precedes Qt teardown, which can deadlock with
# Wayland surfaces still mapped. Race graceful exit against a pidfd watchdog.
# util-linux kill pins the process before the first timeout, so neither
# follow-up signal can hit a reused PID. Keep the lifecycle lock until exit.
timeout -k 0.1 0.4 qs kill --pid "$pid" 9>&- &
client=$!
env kill --signal 0 --timeout 150 TERM --timeout 350 KILL "$pid" || {
    # An exit between validation and pidfd_open also satisfies the request.
    [[ ! -e /proc/$pid ]] || exit 2
}
wait "$client" || true
