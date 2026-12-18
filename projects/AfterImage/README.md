# AfterImage project page

Serve this directory over HTTP. All assets and scripts use relative URLs
so the page works through a preview proxy or under `/projects/AfterImage/`.

## Measurements

Data in `assets/results.json` follow the AfterImage manuscript and the
accompanying experiment records.

- `libero` stores success counts from the frozen π₀.₅ RoPE ablation. The order is
  all suites, LIBERO-10, Goal, Object, Spatial. Each suite has 1,500 episodes.
- `dex` contains percentages from the DexJoCo positional ablation. Each row
  gives Stock, Full-128 and Low-24 for Rand Obj and then Rand Full. These
  experiments remove rotations on frozen policies and do not evaluate CORA.
- `plus` stores Stock successes, CORA successes, total trials, CORA-only
  successes and Stock-only successes from the matched 20K LIBERO-Plus runs.
  `pro` stores the first three fields from the LIBERO-PRO manuscript table.
- `tar` contains the five category means for the 400 shared initial observations,
  in the row and column order of the target attention ratio table.

## Attention Explorer

Each file in `assets/maps/` is a paired export from
`target_attention_maps_topgain_20260925/maps`. Names preserve the backbone and
sample ID. Each file has the following arrays in C order, with no header.

| Array | Shape | Type |
| --- | --- | --- |
| Front and wrist RGB | 2 × 224 × 224 × 3 | uint8 |
| Fractional target occupancy | 2 × 16 × 16 | little-endian float32 |
| Stock attention | 10 × 2 × 16 × 16 | little-endian float32 |
| CORA attention | 10 × 2 × 16 × 16 | little-endian float32 |

TAR is computed on both native grids before interpolation. Stock and CORA
share the joint 99th-percentile display limit. The signed difference uses
the 99th percentile of absolute differences. The ten steps denoise one
action chunk. These examples were selected for TAR gains. A single initial
observation does not establish the outcome of a closed-loop rollout.

## Illustrations

The opening Panda point cloud and the adjustable attention budget are
illustrations. The mesh and font license notices are in `assets/`.

The arXiv and GitHub symbols are embedded from [Simple Icons v13.21.0](https://github.com/simple-icons/simple-icons/tree/13.21.0).
