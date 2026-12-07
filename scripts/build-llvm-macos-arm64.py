"""Build Lyra's pinned LLVM on ARM64 macOS without using a rolling formula."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path.cwd() / "scripts"))  # Run from the Lyra checkout.
import build_llvm


if __name__ == "__main__":
    targets = "-DLLVM_TARGETS_TO_BUILD="
    if sum(option.startswith(targets) for option in build_llvm.OPTIONS) != 1:
        raise SystemExit("Unexpected Lyra LLVM source builder options")
    # The package uses AArch64; Lyra's SDK regression check uses X86.
    build_llvm.OPTIONS = [
        targets + "AArch64;X86" if option.startswith(targets) else option
        for option in build_llvm.OPTIONS
    ]
    build_llvm.main()
