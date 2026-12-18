#!/bin/sh
# Run a step of build.zig and pass arguments to the program it starts:
#
#   step-args.sh <optimize> <step> <arguments>
#
# runs `zig build <step> [-Doptimize=<optimize>] -- <arguments>`.
#
# <arguments> is one string. The shell splits it into words as it would on a
# command line, so quotes, ~ and $VAR work. An <optimize> of "default" passes
# no -Doptimize.

optimize=$1
step=$2
arguments=$3

if [ "$optimize" = default ]; then
  optimize=
else
  optimize=-Doptimize=$optimize
fi

printf '%s\n' "zig build $step${optimize:+ $optimize} -- $arguments"

eval "set -- $arguments" || exit
exec zig build "$step" ${optimize:+"$optimize"} -- "$@"
