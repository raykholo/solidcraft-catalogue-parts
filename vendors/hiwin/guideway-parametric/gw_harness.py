#!/usr/bin/env python3
"""Guideway-specific proof plans; execution lives in runtime.parametric.guideway."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
import gw_model as gm
from runtime.parametric.guideway import main

PLANS = {
    "QR": dict(rebuild=[("length 1000 -> 1240", "QRH25HA2R1000ZAH", {"length": "1240 mm"}, "QRH25HA2R1240ZAH"), ("blocks 1 -> 2", "QRL25CA1R640ZAP", {"blocks": "2"}, "QRL25CA2R640ZAP")], insert=("QRH-CA-20", "QRH20CA1R400")),
    "WE": dict(rebuild=[("length", "WEH27CA2R1000ZAH", {"length": "1240 mm"}, "WEH27CA2R1240ZAH"), ("blocks", "WEW27CC1T640ZAP", {"blocks": "2"}, "WEW27CC2T640ZAP")], insert=("WEH-CA-27-R", "WEH27CA1R400")),
    "QW": dict(rebuild=[("length 380 -> 480", "QWH21CA2R380ZAP", {"length":"480 mm"}, "QWH21CA2R480ZAP")], insert=("QWH-CA-21", "QWH21CA1R380")),
    "CG": dict(rebuild=[("blocks 1 -> 2", "CGW25CC1R640", {"blocks": "2"}, "CGW25CC2R640")], insert=("CGH-CA-20-R", "CGH20CA1R400")),
    "EG": dict(rebuild=[("length 1000 -> 1240", "EGH20CA2R1000ZAH", {"length": "1240 mm"}, "EGH20CA2R1240ZAH"),
                        ("blocks 1 -> 2", "EGW25CA1R640ZAP", {"blocks": "2"}, "EGW25CA2R640ZAP")],
               insert=("EGH-CA-20", "EGH20CA1R400")),
    "HG": dict(rebuild=[("length 1000 -> 1240", "HGH20CA2R1000ZAH", {"length": "1240 mm"}, "HGH20CA2R1240ZAH"),
                        ("blocks 1 -> 2", "HGW25CC1R640ZAP", {"blocks": "2"}, "HGW25CC2R640ZAP"),
                        ("length 640 -> 760 (rail mounted from the bottom)", "HGW25CC1T640ZAP", {"length": "760 mm"}, "HGW25CC1T760ZAP")],
               insert=("HGH-CA-20-R", "HGH20CA1R400")),
    "QH": dict(rebuild=[("length 1000 -> 1240", "QHH20CA2R1000ZAH", {"length": "1240 mm"}, "QHH20CA2R1240ZAH"), ("blocks 1 -> 2", "QHW25CC1R640ZAP", {"blocks": "2"}, "QHW25CC2R640ZAP")], insert=("QHH-CA-20", "QHH20CA1R400")),
    "RG": dict(rebuild=[("length 1000 -> 1240", "RGH20HA2R1000ZAH", {"length": "1240 mm"}, "RGH20HA2R1240ZAH"),
                        ("blocks 1 -> 2", "RGW25CC1R640ZAP", {"blocks": "2"}, "RGW25CC2R640ZAP")],
               insert=("RGH-CA-20", "RGH20CA1R400")),
    "CRG": dict(rebuild=[("length 1000 -> 1240", "CRGH20HA2R1000ZAH", {"length": "1240 mm"}, "CRGH20HA2R1240ZAH"),
                        ("blocks 1 -> 2", "CRGW25CC1R640ZAP", {"blocks": "2"}, "CRGW25CC2R640ZAP")],
               insert=("CRGH-CA-20", "CRGH20CA1R400"))
}

PLANS["QE"] = dict(rebuild=[(label, before.replace("EG", "QE"), params, after.replace("EG", "QE")) for label, before, params, after in PLANS["EG"]["rebuild"]], insert=("QEH-CA-20", "QEH20CA1R400"))

if __name__ == "__main__":
    key = sys.argv[1]
    main(gm.SERIES[key], PLANS[key], sys.argv[2], sys.argv[3])
