# Dashboard 3D assets

The overview uses locally bundled GLB reference models. It does not claim to be a measured digital twin of Dyneo's production stations.

| Asset | Source | License | Use in scene |
|---|---|---|---|
| Long Stainless Prep Table, LOD 0 | [Tevy model catalogue](https://tevy.dev/models.json), `stainless-prep-table-long` | CC0 1.0 | Four illustrative operator work surfaces |
| Short Stainless Prep Table, LOD 0 | [Tevy model catalogue](https://tevy.dev/models.json), `stainless-prep-table-short` | CC0 1.0 | Two illustrative infeed / outfeed surfaces |

Pinned source files: `https://tevy.dev/models/stainless-prep-table-long/v1/lod0.glb` and `https://tevy.dev/models/stainless-prep-table-short/v1/lod0.glb`.

Both files are stored under `assets/models/` and embedded in the local Node-RED flow by `../tools/embed_dashboard.py`. These catalog GLBs require `EXT_meshopt_compression` and `KHR_texture_basisu`; the viewer now configures Three.js `MeshoptDecoder` and `KTX2Loader`, serving the matching local Basis transcoder assets at `/assets/basis/`. The source catalogue identifies both models as CC0 1.0, in metres, with `+Y` up. The user interface labels the scene as an illustrative reference.
