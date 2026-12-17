# Building Mirror’s Edge: Backrooms

For play, download the Windows ZIP from **Releases** and follow the [play instructions](README.md). This page covers compiling and testing your own copy.

## Requirements

Use a clean checkout in a short writable path on 64-bit Windows. The build and tests work offline once the dependencies are in place. They do not require a Steam installation.

* Use Python 3.12 or newer for the build scripts. The release was built with Python 3.12.14.
* Put LLVM-MinGW’s `clang++` on PATH. The release used Clang 22.1.8 with target `x86_64-w64-windows-gnu`. Check the target with `clang++ --version`.
* Install .NET Framework 4.x with its C# compiler. The scripts look in `%WINDIR%\Microsoft.NET\Framework64\v4.0.30319`.
* Download the [official CPython 3.14.11 embeddable package for Windows x64](https://www.python.org/ftp/python/3.14.11/python-3.14.11-embed-amd64.zip) into the repository root. Leave it zipped. The build verifies its SHA-256 against `52b9775fe08eb7344068fb2ea161482cd78fdccbbe921603271cd60aaaec5964`.

## Build the ZIP

Open PowerShell in the repository root.

```powershell
python -B tools/build.py .\python-3.14.11-embed-amd64.zip
```

The script builds the launcher and lighting tool, creates an isolated runtime, generates the featured map and 28 example floor plans, then writes a portable folder, the player ZIP and `SHA256SUMS.txt` to `dist`. For a second build, use `--out` with a new or empty directory. Use `--cxx` and `--csc` to supply alternate compiler paths.

The generator uses the checked-in `Backrooms data/Finishes.dat` texture set. The optional artwork scripts use Pillow and NumPy. Neither library is needed to build the release or play the level. See [Build notes](Backrooms%20data/Build%20notes.txt) for a guide to the source files and examples of generating individual maps.

## Verify the package

Keep the ZIP beside its `SHA256SUMS.txt`. Run the following command on a trusted local build with the game closed.

```powershell
python -B tools/verify.py .\dist\Mirrors-Edge-Backrooms-v14.0.0-Windows-x64.zip --smoke
```

The verifier extracts into a temporary folder beside the ZIP. It checks the archive, individual file hashes, the offline guide and plan links, generator sources and featured map. Omit `--smoke` to skip running the packaged programs.

The smoke test uses a synthetic game directory and settings file. It covers the 26 starting areas, 10,000 seed comparisons, interrupted launch recovery, preservation of unrelated settings and maps, custom map generation, replay and restoration. It also regenerates a sample plan. It does not start the game or write to the live game configuration.

The reference SHA-256 for the **map** generated from seed `417017` in this version is `f1d780cc7d7f30d0a3a8717bddf71b0251678ad02a37e95090600264f1280090`. Compiler and toolchain changes can affect the output. The ZIP checksum can also vary between builds because the compiled programs carry build metadata.
