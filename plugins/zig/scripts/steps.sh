#!/bin/sh
# List the steps of build.zig in the current folder, one per line as
# "name<TAB>text", the form Winc reads for a choice input.
#
# `zig build -l` prints each step as two spaces, the name padded to 28
# columns, and the description. The default step has " (default)" after
# its name.

steps=$(zig build -l) || exit

printf '%s\n' "$steps" | awk '
NF == 0 { next }
{
  name = $1
  rest = $0
  sub(/^[ \t]*[^ \t]+[ \t]*/, "", rest)
  text = name
  if (rest ~ /^\(default\)/) {
    text = text " (default)"
    sub(/^\(default\)[ \t]*/, "", rest)
  }
  if (rest != "") text = text " · " rest
  printf "%s\t%s\n", name, text
}'
