PODMAN_ARGS="--root $HOME/.local/share/containers/storage --runroot /run/user/1000/containers"

pc() { podman-compose --podman-args="$PODMAN_ARGS" "$@"; }
p()  { podman $PODMAN_ARGS "$@"; }
