"""Factor finite catalogue command values without expanding the model's row table."""
from runtime.parametric import kit as pk


def factor_options(pkg, parts, expanded, parameters, features, dimensions):
    axes = ('stroke', 'lead', 'motor', 'sensors', 'direction')
    coordinates = {code: tuple(str(getattr(part, axis)) for axis in axes)
                   for code, part in parts.items()}
    values = {}
    for code, row in expanded:
        values[code] = {key.removeprefix('param:'): value for key, value in row.items()
                        if key.startswith('param:')}
        for i, feature in enumerate(features):
            values[code]['off_' + str(i)] = '1' if row['suppress:' + feature] else '0'
    for i, feature in enumerate(features):
        parameters.append(dict(command='parameters.add', params=dict(
            name='off_' + str(i), expression='0', unit='')))
    # A column depends on an axis iff changing only that axis can change it.
    # This exact finite-product test also retains coupled stroke/fold effects.
    cells = []
    selectors = []
    for parameter in parameters:
        key = parameter['params']['name']
        dependencies = []
        for axis in range(len(axes)):
            groups = {}
            for code, coord in coordinates.items():
                projection = coord[:axis] + coord[axis + 1:]
                groups.setdefault(projection, set()).add(values[code][key])
            if any(len(group) > 1 for group in groups.values()):
                dependencies.append(axis)
        unique = {}
        for code, coord in coordinates.items():
            lookup = '|'.join([key] + [coord[i] for i in dependencies])
            value = values[code][key]
            if lookup in unique:
                assert unique[lookup] == value
            unique[lookup] = value
        cells.extend([lookup, value, 'S2', dimensions['page'], 'needs_review']
                     for lookup, value in unique.items())
        selectors.append([str(len(selectors)), key,
                          '|'.join(axes[i] for i in dependencies),
                          'S2', dimensions['page'], 'needs_review'])
    pk.write_csv(pkg / 'tables/selectors.csv',
                 ['key', 'parameter', 'axes', 'source', 'page', 'status'], selectors)
    pk.write_csv(pkg / 'tables/values.csv', ['key', 'value', 'source', 'page', 'status'], cells)
    representatives = {}
    for code, part in parts.items():
        representatives.setdefault(part.stroke, code)
    # Keep configuration suppression cells aligned with the option rules below.
    rows = [(code, {**{'param:' + key: value for key, value in values[code].items()},
                    **{'suppress:' + feature: values[code]['off_' + str(i)] == '1'
                       for i, feature in enumerate(features)}})
            for code in representatives.values()]
    pk.write_csv(pkg / 'tables/codes.csv', ['key', 'stroke', 'source', 'page', 'status'],
                 [[code, stroke, 'S2', dimensions['page'], 'needs_review']
                  for stroke, code in representatives.items()])
    # The order catalogue is metadata only, never a SolidCraft configuration table.
    import csv
    orders_path = pkg / 'tables/orders.csv'
    with orders_path.open() as source:
        reader = csv.DictReader(source)
        header = reader.fieldnames
        orders = list(reader)
    for row in orders:
        row['configuration'] = representatives[parts[row['key']].stroke]
    pk.write_csv(orders_path, header, [[row[key] for key in header] for row in orders])
    script = '''// Catalogue orders select stroke configurations and factored option parameters.
fn resolve(fields) {
    let code = fields.raw;
    code.trim();
    code = code.to_upper();
    let row = table("orders", code);
    if row == () { return refuse("unsupported", "Unsupported code: use a listed stroke, catalogue motor direction, body mounting, no reducer and C0 through C3; custom motors require installation dimensions"); }
    let params = #{};
'''
    script += f"    for i in 0..{len(selectors)} {{\n"
    script += '''        let selector = table("selectors", i.to_string());
        let key = selector.parameter.to_string();
        let lookup = key;
        let axes = selector.axes.to_string();
        if axes != "" {
            for axis in axes.split("|") {
                lookup += "|" + row[axis].to_string();
            }
        }
        // Constant values are supplied by the selected configuration.
        if axes == "" { continue; }
        params[key] = table("values", lookup, "value").to_string();
    }
'''
    script += '''
    let properties = #{ part_number: code, stroke: row.stroke, lead: row.lead, motor: row.motor, sensors: row.sensors, direction: row.direction, description: row.description, material: "Aluminum alloy; chrome plated S45C rod" };
    #{ configuration: row.configuration.to_string(), parameters: params, properties: properties }
}
fn fields(configuration, parameters) {
    let row = table("codes", configuration);
    // Find the exact order through the selector parameters retained by resolve.
    #{ raw: parameters.order_code }
}
'''
    if 'ECRL' in dimensions['model']:
        script = 'fn invalid_order(code) {\n        let bits = code.split("-");\n        if bits.len() != 7 { return (); }\n            let model = bits[0] + "-" + bits[1];\n            let dims = table("dimensions", "0");\n            if dims == () { return (); }\n                if !(bits[2] in dims.leads.to_string().split("|")) { return refuse("invalid", "Lead is not offered for this model"); }\n                let stroke = bits[3].sub_string(1);\n                if table("strokes", stroke) == () { return refuse("invalid", "Stroke must be a listed 50 mm increment"); }\n                if !(bits[4] in ["BC", "BL", "BR", "BM"]) { return refuse("invalid", "Motor direction is not offered by this family"); }\n                if bits[5] == "Z" { return refuse("invalid", "Customized motor requires unpublished installation dimensions"); }\n                return refuse("invalid", "Motor power/brand combination is not offered");\n    ()\n}\n' + script.replace('    if row == ()', '    if row == () { let error = invalid_order(code); if error != () { return error; } }\n    if row == ()', 1)
    # Model parameters are numeric expressions: a quoted E-ECRL code is parsed
    # as a reference to E, not as text. Keep a dimensionless catalogue index
    # in the saved model and recover the order through the inverse table.
    order_ids = {code: str(i) for i, code in enumerate(parts)}
    pk.write_csv(pkg / 'tables/order_ids.csv', ['key', 'code', 'source', 'page', 'status'],
                 [[index, code, 'S2', dimensions['page'], 'needs_review']
                  for code, index in order_ids.items()])
    parameters.append(dict(command='parameters.add', params=dict(
        name='order_code', expression=order_ids[rows[0][0]], unit='')))
    script = script.replace('let params = #{};',
                            'let params = #{ order_code: table("orders", code, "order_id").to_string() };')
    script = script.replace('parameters.order_code }',
                            'table("order_ids", parameters.order_code.to_string(), "code") }')
    pk.write_csv(orders_path, header + ['order_id'],
                 [[row[key] for key in header] + [order_ids[row['key']]] for row in orders])
    for code, row in rows:
        row['param:order_code'] = order_ids[code]
    # Workshop limits each table to 256 KiB and 5000 rows.
    # Keep exact catalogue membership while partitioning large lookup tables.
    import io
    helpers = []
    for name in ('orders', 'values', 'order_ids'):
        path = pkg / 'tables' / (name + '.csv')
        with path.open() as source:
            records = list(csv.reader(source))
        header, records = records[0], records[1:]
        chunks, chunk, size = [], [], 0
        for record in records:
            buffer = io.StringIO()
            csv.writer(buffer).writerow(record)
            length = len(buffer.getvalue().encode())
            if chunk and (size + length > 200000 or len(chunk) >= 4000):
                chunks.append(chunk)
                chunk, size = [], 0
            chunk.append(record)
            size += length
        if chunk:
            chunks.append(chunk)
        for old in (pkg / 'tables').glob(name + '_*.csv'):
            # order_ids is a separate table, not an orders shard.
            if old.stem.removeprefix(name + '_').isdigit():
                old.unlink()
        if len(chunks) <= 1:
            continue
        path.unlink()
        function = 'lookup_' + name
        helpers.append('fn ' + function + '(key) {')
        for i, chunk in enumerate(chunks):
            shard = name + '_' + str(i)
            pk.write_csv(pkg / 'tables' / (shard + '.csv'), header, chunk)
            helpers.append('    let row = table("' + shard + '", key);')
            helpers.append('    if row != () { return row; }')
        helpers.append('    ()\n}')
        script = script.replace('table("' + name + '", code, "order_id")',
                                function + '(code).order_id')
        script = script.replace('table("' + name + '", lookup, "value")',
                                function + '(lookup).value')
        script = script.replace('table("' + name + '", code)', function + '(code)')
        script = script.replace('table("' + name + '", parameters.order_code.to_string(), "code")',
                                function + '(parameters.order_code.to_string()).code')
    (pkg / 'generator.rhai').write_text('\n'.join(helpers) + '\n' + script)

    def rules(ids):
        result = []
        for i, feature in enumerate(features):
            for off in (False, True):
                result.append(dict(id=f'option-{i}-{int(off)}', name=feature,
                    condition=dict(type='parameter', parameter='off_' + str(i),
                                   operator='eq', expression=str(int(off))),
                    effect=dict(type='drive_suppression', feature=ids[feature], value=off)))
        return result
    return parameters, rows, rules
