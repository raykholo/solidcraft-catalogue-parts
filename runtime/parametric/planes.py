"""Expand finite catalogue orientations into sketches with literal basis vectors."""
from copy import deepcopy
import math


def catalogue_planes(commands, features, parts, parameters):
    """Keep translations parametric; select a literal basis with configuration suppression."""
    variants = {}
    output = []
    def basis(plane, values):
        scope = dict(values, cos=lambda a: math.cos(a), sin=lambda a: math.sin(a))
        def number(x):
            if not isinstance(x, str):
                return x
            # The stage expressions use only catalogue scalars and quarter turns.
            return round(eval(x.replace('90 deg', '(math.pi/2)'),
                              {'__builtins__': {}, 'math': math}, scope), 12)
        return tuple(number(x) for k in ('x_dir', 'y_dir') for x in plane[k])
    i = 0
    while i < len(commands):
        cmd = commands[i]
        plane = cmd.get('params', {}).get('plane')
        if cmd['command'] != 'sketch.create' or not isinstance(plane, dict) or not any(
                isinstance(x, str) for k in ('x_dir', 'y_dir') for x in plane[k]):
            output.append(cmd); i += 1; continue
        end = i
        while commands[end]['command'] != 'timeline.suppress':
            end += 1
        group = commands[i:end+1]
        feature = group[-1]['params']['feature']
        bases = list(dict.fromkeys(basis(plane, parameters(p)) for p in parts))
        variants[feature] = (plane, bases)
        for index, vector in enumerate(bases):
            suffix = f' orientation {index+1}'
            cloned = deepcopy(group)
            cloned[0]['params']['plane'].update(x_dir=list(vector[:3]), y_dir=list(vector[3:]))
            for c in cloned:
                p = c['params']
                if 'name' in p: p['name'] += suffix
                if 'feature' in p: p['feature'] += suffix
            output.extend(cloned)
        # The following profile visibility command refers to the cloned sketches.
        if end+1 < len(commands) and commands[end+1]['command'] == 'browser.visibility':
            visibility = deepcopy(commands[end+1])
            visibility['params']['items'] = [
                name+f' orientation {j+1}'
                for name in visibility['params']['items'] for j in range(len(bases))]
            output.append(visibility)
            end += 1
        i = end+1
    columns = []
    for feature in features:
        if feature in variants:
            columns.extend(feature+f' orientation {i+1}' for i in range(len(variants[feature][1])))
        else: columns.append(feature)
    def active(names, part):
        result = set(names)
        for feature, (plane, bases) in variants.items():
            if feature in result:
                result.remove(feature)
                result.add(feature+f' orientation {bases.index(basis(plane, parameters(part)))+1}')
        return result
    return output, columns, active
