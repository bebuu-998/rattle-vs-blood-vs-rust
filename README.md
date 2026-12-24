# Rattle vs Blood vs Rust on one million pixels

I shuffled an original AI-generated cat portrait, keeping the original row and column on every RGB value. The task is to sort the records back into place. This is a sorting benchmark. The program already knows each pixel's destination.

<img src="src/date.png" width="280" alt="The original orange cat portrait with sunglasses and a red rose">

[Shared Rust and Rattle code](src/restore.rt) · [Blood code](src/main.blood) · [Benchmark runner](src/bench.py) · [Results](results.json)

## Results

| Compiler | Median per image | Middle 50% | First in round |
| --- | ---: | ---: | ---: |
| Rattle 3237c14 | 9.87 ms | 8.84â€“10.79 ms | 62/108 |
| Blood 0.0.22 | 10.58 ms | 9.58â€“12.02 ms | 25/108 |
| Rust 1.100.1 | 10.67 ms | 9.86â€“11.65 ms | 21/108 |

Rattle had the lowest median in all three sets. Blood and Rust switched places in the second set. Their pooled medians differ by about 0.09 ms, which is small relative to run-to-run variation. This one test on a laptop cannot establish which language is generally faster.

## Check the results without installing the compilers

The [tests](tests/test_results.py) only require Python 3. They read [set 1](set-1.json), [set 2](set-2.json) and [set 3](set-3.json), check the run order and recalculate every median from the 324 recorded timings. To test the compiled programs against the pixels, follow the rebuild instructions below.

```sh
python3 -m unittest discover -s tests -v
```

## How to audit

The three `set-*.json` files are all captured timings, in nanoseconds. Each contains 36 rounds. Each round lists the shuffle seed, execution order and 31 cumulative timestamps for each language. The last timestamp is the duration of a complete sort. From this folder, run `python3 src/summarize.py` with NumPy to recompute results.json, including the quartiles, checkpoint medians and descriptive paired-round bootstrap intervals.

The input is a 1000 by 1000 RGB raster. Run `python3 src/fixtures.py` to generate all seven binary fixtures from the included portrait. The measured hashes are in results.json. The original environment had NumPy 2.3.5, imageio-ffmpeg 0.8.2 and FFmpeg 9.0.2. Resampling can differ slightly with another FFmpeg build. Each executable reads exactly 8,000,000 bytes on stdin. Each record is a little-endian u64 containing (row << 34) | (column << 24) | (R << 16) | (G << 8) | B.

1. The harness generates three random permutations using PCG64 with seeds 42, 314 and 2026. An independent stable NumPy sort by row produces the intermediate reference. The untouched raster provides the final reference.
2. All three use the same two-pass MSD radix algorithm. Count rows and convert counts to offsets. Scatter into 1,000 row buckets. For each row, count the column digits, prefix sum, then scatter into final order. For this particular input a direct scatter would also work. We deliberately benchmarked the same radix sort throughout.
3. Rust and Rattle compile the very same restore.rt. Blood has a direct port in main.blood. Each uses 64-bit records and reusable buffers. The sort is single-threaded. Compilation, allocations before the sort, input, warm-up, output, validation and rendering are outside the recorded times. Both clocks measure elapsed nanoseconds. Checkpoint reads are included for everyone.
4. Each binary runs one warm-up and consumes its output, then times one sort. The harness also discards a preliminary invocation per language in each set. The 108 retained rounds cover each possible order equally, with each seed and order pairing used six times. All programs run sequentially on logical CPU 3 in Ubuntu WSL2 on an AMD Ryzen 5 5625U. Frequency, host scheduling and temperature were not locked.
5. The harness checks the warm-up sum, all 8 MB of intermediate row records and all 8 MB of final pixels against independent references on every invocation. All 324 timed images passed. No samples were filtered.

## Rebuild and run

Use x86-64 Ubuntu with AVX2, Python 3, NumPy, imageio-ffmpeg, Clang 16 or later, bubblewrap and taskset. Enable user namespaces for bubblewrap where supported. Install Rust with its x86_64-unknown-linux-musl target and rust-lld. Download and extract both archives in separate folders. Use a disposable build environment for preview compilers.

- [Blood v0.0.22](https://github.com/anomalyco/blood/releases/tag/v0.0.22) for Linux x86-64. Archive SHA-256 `f2189452575967f00d754e8a9c67dc6a915f9d8e8110b65514dcf52547e20b7b`.
- [Rattle community build 3237c14-1](https://github.com/oh-meh/rattle-unofficial-build/releases/tag/3237c14-1), an unofficial build from [Anthropic's source](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56). Archive SHA-256 `4d1c2af7b9edb14b70ed5a2db8db6e2b75b8c9723425e0686201b0b14277f7ad`.

```sh
python3 -m pip install numpy imageio-ffmpeg
rustup target add x86_64-unknown-linux-musl
export RATTLE_HOME=/absolute/path/to/rattle
export BLOOD_BIN=/absolute/path/to/blood
bash rerun.sh
```

RATTLE_HOME should contain bin/rattle and lib. Set RACE_CPU if logical CPU 3 is unavailable. The script writes fresh timings in a new run directory. Rust used opt-level=3 with musl, Rattle used -O3 --unproved with the prebuilt libraries, and Blood used --release --opt 3 with Clang 21.1.8 available. Rattle proofs were disabled. Native code generation, default target features and runtime libraries can differ among toolchains. The original build script with machine-specific toolchain mounts is included in tools/build.sh for reference.

## What the video shows

The 34-second video is a 2,400x slow-motion animation driven by the 31 median timing checkpoints. I measured the three programs one at a time on the same logical CPU. The animation puts them side by side and interpolates movement between checkpoints.

The timed runs shuffle individual pixels. To make movement visible, the video uses a separate shuffle of 1,600 patches, each containing 25 by 25 original pixels. I ran all three programs on the patch input as an extra correctness check. Their first and second passes matched byte for byte. Those extra checks contributed no times to the ranking. The patch trajectories and order of the reveal are illustrative.

To regenerate the video input, run `python3 src/fixtures.py` followed by `node video/real-data.cjs` from the project root. The latter uses only Node's standard library. Compare the generated inputs and references with the SHA-256 digests in `video/filmcheck.json`. After rebuilding, you can check the outputs on Linux with `python3 tools/filmcheck.py ./run-XXXXXXXX`, using the actual directory printed by rerun.sh. It checks both passes and saves fresh evidence in that run directory.
