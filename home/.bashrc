[[ $- == *i* ]] || return

. ~/.bash_extras

unexport_size() { export -n LINES COLUMNS; }
trap 'unexport_size "$_"' DEBUG

PS1='[\[\e[1;33m\]\u\[\e[0m\]@\h \W]\$ '

alias mg='mg -n'
alias vi='mg -n'
alias vim='mg -n'

alias ls=eza
alias la="eza -la"											
