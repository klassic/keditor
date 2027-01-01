#!/bin/sh
# Install a verified, prebuilt keditor release for the current user.
set -eu

install_keditor() (
    version=v0.2.1
    base="https://github.com/klassic/keditor/releases/download/$version"
    prefix="${KEDITOR_PREFIX:-$HOME/.local}"
    case "$prefix" in /*) ;; *) echo "KEDITOR_PREFIX must be absolute" >&2; exit 1 ;; esac
    case "$(uname -s)/$(uname -m)" in
        Linux/x86_64) target=linux-x86_64 ;;
        Linux/aarch64|Linux/arm64) target=linux-aarch64 ;;
        Darwin/arm64) target=macos-aarch64 ;;
        *) echo "Supported systems: Linux x64 or ARM64, macOS Apple Silicon" >&2; exit 1 ;;
    esac
    archive="ke-$target.tar.gz"
    bin="$prefix/bin"
    store="$prefix/share/keditor"
    dest="$store/$version"
    mkdir -p "$bin" "$store"
    for exe in ke gke; do
        if [ -L "$bin/$exe" ] || { [ -e "$bin/$exe" ] && ! grep -qx '# keditor launcher' "$bin/$exe"; }; then
            echo "Refusing to replace $bin/$exe. Choose another KEDITOR_PREFIX." >&2
            exit 1
        fi
    done

    tmp=$(mktemp -d "$store/.install.XXXXXXXX")
    trap 'rm -rf "$tmp"' EXIT
    trap 'exit 1' INT TERM HUP
    fetch() {
        if [ -n "${KEDITOR_DIST_DIR:-}" ]; then
            cp "$KEDITOR_DIST_DIR/$1" "$tmp/$1"
        else
            curl -fLsS --proto '=https' --proto-redir '=https' --retry 3 "$base/$1" -o "$tmp/$1"
        fi
    }
    fetch SHA256SUMS
    want=$(awk -v name="$archive" '$2 == name {print $1}' "$tmp/SHA256SUMS")
    [ "${#want}" = 64 ] || { echo "No checksum for $archive" >&2; exit 1; }
    if [ -d "$dest" ] && [ -f "$dest/.sha256" ] && [ "$(cat "$dest/.sha256")" = "$want" ]; then
        [ -x "$dest/ke" ] && [ -x "$dest/gke" ] || { echo "Incomplete installation in $dest" >&2; exit 1; }
    else
        if [ -e "$dest" ] || [ -L "$dest" ]; then
            echo "Already exists with different contents: $dest" >&2
            exit 1
        fi
        fetch "$archive"
        if command -v sha256sum >/dev/null 2>&1; then
            result=$(sha256sum < "$tmp/$archive")
        else
            result=$(shasum -a 256 < "$tmp/$archive")
        fi
        [ "${result%% *}" = "$want" ] || { echo "SHA-256 mismatch for $archive" >&2; exit 1; }
        tar -xzf "$tmp/$archive" -C "$tmp"
        [ -x "$tmp/ke/ke" ] && [ -x "$tmp/ke/gke" ] && [ -x "$tmp/ke/plugins/json/run" ] || exit 1
        printf '%s\n' "$want" > "$tmp/ke/.sha256"
        mv "$tmp/ke" "$dest"
    fi
    for exe in ke gke; do
        cat > "$tmp/$exe.sh" <<EOF
#!/bin/sh
# keditor launcher
set -eu
KEDITOR_HOME=\$(CDPATH= cd -P "\$(dirname "\$0")/../share/keditor/$version" && pwd)
export KEDITOR_HOME
exec "\$KEDITOR_HOME/$exe" "\$@"
EOF
        chmod 755 "$tmp/$exe.sh"
        mv -f "$tmp/$exe.sh" "$bin/$exe"
    done
    printf 'Installed keditor %s in %s\n' "$version" "$bin"
    case ":$PATH:" in
        *":$bin:"*) ;;
        *)
            if [ "$prefix" = "$HOME/.local" ] && [ "${KEDITOR_NO_PATH:-0}" != 1 ]; then
                case "${SHELL:-}" in
                    */zsh) rc="$HOME/.zshrc" ;;
                    */bash) rc="$HOME/.bashrc" ;;
                    */sh|*/dash) rc="$HOME/.profile" ;;
                    *) rc="" ;;
                esac
                if [ -n "$rc" ] && ! grep -qF '# keditor PATH' "$rc" 2>/dev/null; then
                    printf '\n# keditor PATH\nexport PATH="$HOME/.local/bin:$PATH"\n' >> "$rc"
                    echo "Added $bin to $rc. Open a new shell or use the full path below."
                fi
            fi
            printf 'For this shell: export PATH="%s:$PATH"\n' "$bin"
            ;;
    esac
    printf 'Try "%s/ke" notes.txt or "%s/gke" notes.txt\n' "$bin" "$bin"
    if [ "$(uname -s)" = Linux ]; then echo "gke needs GTK 3 and a display."; fi
)
install_keditor
