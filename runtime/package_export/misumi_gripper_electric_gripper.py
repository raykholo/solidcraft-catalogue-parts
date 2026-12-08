"""Catalogue gripper package export; the shared exporter owns generated JSON."""
from runtime.package_export._gripper import describe, code_with_options

def sweep(rng,n):
    from runtime.registry import Generator, ROOT
    from runtime.package_export._gripper import sweep as catalogue_sweep
    return catalogue_sweep(Generator(ROOT/'vendors/misumi/gripper/electric-gripper'),rng,n)
