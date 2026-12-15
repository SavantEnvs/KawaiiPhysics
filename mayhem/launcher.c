/* launcher.c: a tiny ELF that execs a Python script with the system python3, forwarding argv.
 *
 * Mayhem needs an ELF as a target cmd, and the fuzz target here is an Atheris (libFuzzer) harness
 * written in Python. The launcher execs `python3 <PY_SCRIPT> <args...>`, so libFuzzer flags pass
 * straight through and the Python process is the libFuzzer target. Built with DWARF-3 debug info and
 * dynamically linked so verify-repo's sabotage check (an LD_PRELOAD constructor) can neuter it.
 */
#include <stdlib.h>
#include <unistd.h>

#ifndef PY_SCRIPT
#error "build with -DPY_SCRIPT=\"/path/to/script.py\""
#endif

int main(int argc, char **argv) {
    char **nv = (char **)malloc((size_t)(argc + 2) * sizeof(char *));
    if (!nv) return 1;
    nv[0] = (char *)"python3";
    nv[1] = (char *)PY_SCRIPT;
    for (int i = 1; i < argc; i++) nv[i + 1] = argv[i];
    nv[argc + 1] = NULL;
    execvp("python3", nv);
    return 127;
}
