"""Rendered views; no vendor artwork."""
from . import ext

def scene(code):
    return ext.parse_build(code)

def views(part):
    length=part.length_in*ext.pr.INCH
    d=ext.pr.section(part.profile)
    # Frame whichever is larger, the bar's length or its section, so a short cut is not shot from inside the profile.
    size=max(length,3*max(d['w'],d['h'])*ext.pr.INCH)
    return [('',{'target':[length/2,0,0],'yaw':-.7,'pitch':.5,'distance':size*1.2}),
            ('end',{'target':[0,0,0],'yaw':-1.5708,'pitch':0,'distance':3*max(d['w'],d['h'])*ext.pr.INCH})]
