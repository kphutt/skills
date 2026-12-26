The plan rounded each row separately with ST_ReducePrecision. That cannot keep neighbouring polygons on identical shared vertices, so it could break the gap-free, overlap-free coverage the tool exists to keep. It had been tried on only two layers.

The project's own words later: https://github.com/OCHA-DAP/topo-tools/blob/83f308b52afb6e6728fa8dd587791c85ba2ba7bb/docs/adr/0156-no-output-rounding-joint-clean-after-overlay.md

> A valid
> coverage needs neighbours to share bit-identical vertices, and rounding each
> row separately can't guarantee that

Where it could be seen that day: DuckDB spatial
2.0.1's only grid-rounding function is `ST_ReducePrecision`, which snap-rounds
each geometry on its own.
