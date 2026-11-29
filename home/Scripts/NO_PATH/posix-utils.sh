#!/usr/bin/env bash

set -u
DRY=0
[[ ${1-} == -n ]] && DRY=1
PATH="$PATH:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"

declare -A P
add() { local pkgs=$1 u; shift; for u; do P[$u]=$pkgs; done; }

add app-shells/bash  alias bg cd command fc fg getopts hash jobs kill read type \
                     ulimit umask unalias wait time sh
add sys-apps/coreutils basename cat chgrp chmod chown cksum comm cp csplit cut date dd \
                     df dirname du echo env expand expr false fold head id join link ln \
                     logname ls mkdir mkfifo mv nice nl nohup od paste pathchk pr printf \
                     pwd readlink realpath rm rmdir sleep sort split stty tail tee test \
                     timeout touch tr true tsort tty uname unexpand uniq unlink wc who
add sys-apps/util-linux               cal ipcrm ipcs logger more renice
add 'sys-apps/util-linux[tty-helpers]' mesg write
add sys-apps/findutils   find xargs
add sys-apps/diffutils   cmp diff
add sys-apps/grep        grep
add sys-apps/sed         sed
add sys-apps/gawk        awk
add sys-apps/file        file
add sys-apps/shadow      newgrp
add sys-apps/ed          ed
add sys-apps/man-db      man
add sys-process/procps   ps
add sys-process/psmisc   fuser
add sys-process/at       at batch
add sys-process/cronie   crontab
add sys-libs/ncurses     tabs tput
add sys-libs/glibc       gencat getconf iconv locale localedef
add sys-devel/binutils   ar nm strings strip
add sys-devel/gettext    gettext ngettext msgfmt xgettext
add sys-devel/m4         m4
add sys-devel/bc         bc
add sys-devel/patch      patch
add sys-devel/flex       lex
add 'dev-util/byacc sys-devel/bison'  yacc
add 'dev-build/make sys-devel/make'   make
add dev-util/ctags       ctags
add dev-util/cflow       cflow
add dev-util/cxref       cxref
add dev-vcs/cssc         admin delta get prs rmdel sact sccs unget val what
add app-arch/gzip        zcat
add app-arch/ncompress   compress uncompress
add app-arch/sharutils   uuencode uudecode
add app-arch/pax         pax
add 'app-editors/vim app-editors/nvi'        ex vi
add 'mail-client/mailx mail-client/s-nail'   mailx
add net-print/cups       lp
add net-misc/netkit-talk talk
add net-misc/uucp        uucp uustat uux
add @manual              asa c17

have() { command -v -- "$1" >/dev/null 2>&1; }
command -v portageq >/dev/null || { echo "portageq not found — is this Gentoo?" >&2; exit 1; }

missing=()
for u in "${!P[@]}"; do have "$u" || missing+=("$u"); done
if (( ${#missing[@]} == 0 )); then
  echo "All ${#P[@]} POSIX.1-2024 utilities are present."; exit 0
fi
mapfile -t missing < <(printf '%s\n' "${missing[@]}" | sort)
echo "Missing ${#missing[@]} of ${#P[@]}: ${missing[*]}"
echo

read -ra REPO_PATHS <<< "$(portageq get_repo_path / $(portageq get_repos /) 2>/dev/null | tr '\n' ' ')"
visible() { [[ -n $(portageq best_visible / "$1" 2>/dev/null) ]]; }
in_tree() { local r; for r in "${REPO_PATHS[@]}"; do [[ -d $r/$1 ]] && return 0; done; return 1; }

declare -A atoms=()
manual=() masked=()
for u in "${missing[@]}"; do
  cands=${P[$u]}
  [[ $cands == @manual ]] && { manual+=("$u"); continue; }
  pick= hidden=
  for a in $cands; do
    base=${a%%\[*}
    if visible "$base"; then pick=$a; break; fi
    in_tree "$base" && hidden+="$base "
  done
  if   [[ -n $pick   ]]; then atoms[$pick]+="$u "
  elif [[ -n $hidden ]]; then masked+=("$u  -> ${hidden% } is masked/keyworded")
  else                        manual+=("$u  (none of: $cands in your repos)")
  fi
done

if (( ${#atoms[@]} )); then
  echo "Will install:"
  for a in $(printf '%s\n' "${!atoms[@]}" | sort); do printf '  %-36s %s\n' "$a" "${atoms[$a]}"; done
  echo
fi
(( ${#masked[@]} )) && { echo "Masked (add to package.accept_keywords yourself if you want them):"; printf '  %s\n' "${masked[@]}"; echo; }
(( ${#manual[@]} )) && { echo "No package — handle by hand:"; printf '  %s\n' "${manual[@]}"; echo; }

(( DRY )) && exit 0
(( ${#atoms[@]} )) || exit 0
(( EUID == 0 )) || { echo "Re-run with sudo to install (or -n for a dry run)." >&2; exit 1; }

pu=/etc/portage/package.use
[[ -e $pu ]] || mkdir -p "$pu"
[[ -d $pu ]] && pufile=$pu/posix-utils || pufile=$pu

targets=()
for a in "${!atoms[@]}"; do
  base=${a%%\[*}
  if [[ $a == *\[*\] ]]; then
    flags=${a#*\[}; flags=${flags%\]}; line="$base ${flags//,/ }"
    if ! grep -qxF "$line" "$pufile" 2>/dev/null; then
      [[ -s $pufile && $(tail -c1 "$pufile") != '' ]] && echo >> "$pufile"
      echo "$line" >> "$pufile"; echo "added '$line' to $pufile"
    fi
  fi
  targets+=("$base")
done
mapfile -t targets < <(printf '%s\n' "${targets[@]}" | sort -u)

emerge --ask --verbose --update --newuse "${targets[@]}" || exit $?

if have eselect; then
  eselect vi update --if-unset >/dev/null 2>&1
  eselect ctags update        >/dev/null 2>&1
fi
hash -r

still=()
for u in "${missing[@]}"; do have "$u" || still+=("$u"); done
echo
if (( ${#still[@]} )); then echo "Still missing: ${still[*]}"
else echo "Everything that was missing is now present."; fi
