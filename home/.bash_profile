export TERMINAL=footclient
export EDITOR=mg
export VISUAL=mg

export XDG_CURRENT_DESKTOP=sway
export XDG_RUNTIME_DIR=/run/user/$UID

export XDG_DATA_HOME="${XDG_DATA_HOME:-$HOME/.local/share}"
export XCURSOR_PATH="$XDG_DATA_HOME/icons:/usr/share/icons"

export GOPATH="$XDG_DATA_HOME/go"
export CARGO_HOME="$XDG_DATA_HOME/cargo"
export NPM_CONFIG_CACHE="${XDG_CACHE_HOME:-$HOME/.cache}/npm"
export PYTHON_HISTORY="$XDG_DATA_HOME/python/history"
export NO_AT_BRIDGE=1
export GTK_A11Y=none
export STEAM_RUNTIME_LOGGER=0

export ELECTRON_OZONE_PLATFORM_HINT=wayland
export SDL_VIDEODRIVER=wayland
export SDL_VIDEO_DRIVER=wayland
export QT_QPA_PLATFORM="wayland;xcb"
export GDK_BACKEND=wayland
export PROTON_ENABLE_WAYLAND=1

rest=$HOME/Scripts:$HOME/.local/bin:$CARGO_HOME/bin:$GOPATH/bin:$PATH
new=
while [[ -n $rest ]]; do
	dir=${rest%%:*}
	rest=${rest:${#dir}+1}
	[[ :$new: == *":$dir:"* ]] || new=${new:+$new:}$dir
done
PATH=$new
unset rest new dir

[[ -f ~/.bashrc ]] && . ~/.bashrc
