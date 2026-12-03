# CRG parametric form

The shared guideway pipeline builds the CRG model from this generator's catalogue tables. It covers all H, L and W block rows and rail/set/block products. Dust codes override L from the cited dust table. Length and block count are free parameters, subject to the same resolver checks as Python.

From the repository root, with SC_CLI and RHAI_RUN set on a worker:

```sh
bash vendors/hiwin/crg/guideway/parametric/ci.sh .lane/crg-parametric
python3 tools/parametric-verdict .lane/crg-parametric/faithfulness.json
```

`ci.sh` generates package tables and the model, runs the Python/parametric geometry and spec comparisons, and writes the faithfulness report. No inherited RG binary or verdict is supplied. The dimensioned comparison excludes appearance cover strips and end jigs. The resolver source and package head are checked in; package metadata comes from gw_package.py, and the model comes from gw_build.py.
