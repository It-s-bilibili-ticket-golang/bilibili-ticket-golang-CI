"""Use Lyra's setup with a fixed LLVM release rather than rolling apt packages."""

from pathlib import Path
import platform
import sys

sys.path.insert(0, str(Path.cwd() / "scripts"))  # Run from the Lyra checkout.
import setup_ci


RELEASES = {
    "23.1.6": {
        "x86_64": ("X64", "59e14234f145927f982b50627e8bafaf2fca50151b7d973d6a0b40796ddcfe9a"),
        "aarch64": ("ARM64", "be9ce7840a8f5273cb22305cc6227f737f05735d84df889dad0e123660902698"),
    },
}

SDK_TOOLS = (
    "clang", "clang++", "clang-{major}", "llc", "opt", "ld.lld", "lld",
    "llvm-config", "llvm-ar", "llvm-as", "llvm-dis", "llvm-nm", "llvm-strip",
    "llvm-objcopy", "llvm-objdump", "llvm-readobj",
)


def install_linux(temp: Path) -> Path:
    version = setup_ci.LLVM_VERSION
    machine = platform.machine()
    try:
        architecture, checksum = RELEASES[version][machine]
    except KeyError as error:
        raise RuntimeError(f"No pinned LLVM {version} release for Linux {machine}") from error

    setup_ci.run("sudo", "apt-get", "update")
    setup_ci.run(
        "sudo", "apt-get", "install", "-y", "--no-install-recommends",
        "build-essential", "libedit-dev", "libffi-dev", "libncurses-dev",
        "libxml2-dev", "libzstd-dev", "zlib1g-dev", "zstd",
    )
    name = f"LLVM-{version}-Linux-{architecture}.tar.zst"
    archive = temp / name
    setup_ci.download(
        f"https://github.com/llvm/llvm-project/releases/download/llvmorg-{version}/{name}",
        archive, checksum,
    )
    stock = temp / "stock"
    stock.mkdir()
    root = name.removesuffix(".tar.zst")
    # The full distribution is over 11 GiB unpacked; skip unrelated executables.
    setup_ci.run(
        # LLVM's release archives use a 1 GiB Zstandard window.
        "bash", "-o", "pipefail", "-c",
        'zstd --long=30 -dc "$1" | tar --extract --file=- "${@:2}"',
        "extract-llvm", str(archive),
        "--directory", str(stock), "--strip-components=1", "--no-same-owner",
        f"{root}/include", f"{root}/lib", f"{root}/share",
        *(f"{root}/bin/{tool.format(major=setup_ci.LLVM_MAJOR)}" for tool in SDK_TOOLS),
    )
    archive.unlink()
    return stock


if __name__ == "__main__":
    setup_ci.TARGETS[("Linux", "aarch64")] = "aarch64-unknown-linux-gnu"
    setup_ci.install_linux = install_linux
    setup_ci.main()
