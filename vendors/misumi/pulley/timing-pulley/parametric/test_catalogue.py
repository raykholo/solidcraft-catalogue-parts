"""Meaningful offline contracts for availability, derived tables and declarations."""
import importlib.util
import json
import os
import sys
import unittest
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT))
from runtime import registry, fieldtemplate
from runtime.package import Package, Refusal
from runtime.schema import validate
G = registry.Generator(HERE.parent)
p, catalog = G.module('pulley'), G.module('catalog')


class CatalogueTests(unittest.TestCase):
    @unittest.skipUnless(os.environ.get('RHAI_RUN'), 'RHAI_RUN not set')
    def test_real_rhai_independent_resolution_and_roundtrip(self):
        from runtime.parametric import rhai
        templates = fieldtemplate.load(HERE/'timing-pulley')
        samples = {}
        for line in G.codes():
            if not line.valid:
                samples[line.code] = False
                continue
            part = p.parse(line.code)
            samples.setdefault((part.profile, part.family, part.shape, part.spec), line.code)
        codes = [(code, False) if value is False else (value, True) for code,value in samples.items()]
        codes += [(c, False) for c in ('E-TTPB12T10150-A-H12.7', 'E-HHAA26S5M100-F-8',
                  'E-HHAA26S5M150-E-8', 'E-HHTA24S5M100-F-8')]
        for code, valid in codes:
            fields = templates.match(code)[1]
            reply = rhai(HERE/'timing-pulley', 'resolve', fields)
            if not valid:
                self.assertEqual((reply.get('ok'), reply.get('message')), (False,p.ERROR), code)
                continue
            self.assertTrue(reply.get('ok'), (code,reply))
            result = reply['value']
            expected = p.parse(code)
            for name, value in G.module('model').values(expected).items():
                raw = result['parameters'][name]
                actual = expected.bore if raw == 'bore' else float(raw.split()[0])
                self.assertAlmostEqual(actual, value, msg=(code,name))
            self.assertEqual(result['properties']['description'], expected.description)
            fields = rhai(HERE/'timing-pulley', 'fields', result['configuration'], result['parameters'])
            self.assertTrue(fields.get('ok'), fields)
            self.assertEqual(templates.print(fields['value']), code)

    def test_examples_and_rejections(self):
        for line in G.codes():
            with self.subTest(code=line.code):
                if line.valid:
                    self.assertEqual(p.parse(line.code).code, line.code)
                else:
                    with self.assertRaisesRegex(ValueError, 'Unsupported timing pulley'):
                        p.parse(line.code)
        for row in p.table('ordering_examples'):
            self.assertEqual(p.parse(row['code']).code, row['code'])

    def test_bushing_intersection_and_shape_exclusions(self):
        for code in ['E-HTLA24S5M150-E-9', 'E-HTPA14S3M060-A-P4',
                     'E-HTPA72S5M250-A-N52', 'E-HTPA32S2M040-K-H4',
                     'E-HHTA44S5M150-F-12', 'E-HHAA20S5M100-F-6',
                     'E-HHAA26S5M100-F-8', 'E-HHAA26S5M150-E-8', 'E-HHTA24S5M100-F-8']:
            with self.assertRaises(ValueError):
                p.parse(code)
        self.assertEqual(p.parse('E-HTLA30S8M250-F-32').dims['bush_d'], 58)
        self.assertEqual(p.parse('E-HTLA30S8M250-F-30').dims['bush_d'], 57)
        self.assertEqual(p.parse('E-HTPA34S2M060-A-NK10').dims['key_b'], 4)
        self.assertEqual(p.parse('E-HTPA34S2M060-A-N10').dims['key_b'], 3)
        self.assertEqual(p.parse('E-HTPA14S2M040-K-H3').dims['flange_right'], 0)

    def test_generator_schema_and_row_coverage(self):
        self.assertEqual(validate(G.manifest, json.loads((ROOT/'schema/generator.schema.json').read_text())), [])
        parts = [p.parse(c) for c in p.candidates()]
        self.assertEqual({x.profile for x in parts}, set(p.DETAILS))
        self.assertEqual({x.family for x in parts}, {'standard','HTL','HHAA','HHTA'})
        self.assertEqual({x.shape for x in parts}, set('ABKEF'))
        for key in p.DIAMETERS:
            self.assertTrue(any((x.profile,x.teeth) == key for x in parts), key)
        for key in p.WIDTHS:
            self.assertTrue(any((x.profile,x.width) == key for x in parts), key)
        for key in p.TYPES:
            self.assertTrue(any((x.profile,x.type) == key for x in parts), key)
        for (profile,shape,n), row in p.BORES.items():
            self.assertTrue(any((x.profile,x.shape,x.teeth) == (profile,shape,n) for x in parts), row)

    def test_derived_tables_and_declarative_package(self):
        from runtime.package_export.misumi_pulley_timing_pulley import describe
        body = describe(G)
        package = Package(dict(format='solidcraft-generator/1', id='timing-pulley', **body['package']))
        self.assertEqual(package.validate(), [])
        # Leave room for provenance and the generated per-code expectations.
        estimated = dict(package.d, checks=[{'code':line.code, 'dimensions':
                         {name: G.module('model').values(p.parse(line.code))[name] for name in body['dimension_vars']}}
                         for line in G.codes() if line.valid])
        self.assertLess(len(json.dumps(estimated, indent=1).encode()), (1 << 20)-10000)
        for line in G.codes():
            if not line.valid:
                with self.assertRaises(Refusal): package.run(line.code)
                continue
            expected = p.parse(line.code)
            env, commands = package.run(line.code)
            for name in body['dimension_vars']:
                self.assertAlmostEqual(env[name], G.module('model').values(expected)[name])
            self.assertEqual(env['description'], expected.description)
            self.assertTrue(commands)

    def test_templates_preserve_required_separators(self):
        templates = fieldtemplate.load(HERE/'timing-pulley')
        structured = fieldtemplate.TemplateSet([t for t in templates.templates if t.pattern != '{raw}'])
        for code in ['E-HTPA14S2M040-A-H3', 'E-HHAA20S5M100-E-6']:
            self.assertIsNotNone(structured.match(code))
            self.assertIsNone(structured.match(code+'-'))
            self.assertIsNone(structured.match(code.replace('-A-', '--A-') if '-A-' in code else code.replace('-E-', '--E-')))


if __name__ == '__main__':
    unittest.main()
